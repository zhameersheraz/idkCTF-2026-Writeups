# Relic Duel 1 - working notes (idktheCTF 2026, web, 100, 156 solves, author __jason__)

## 1. What we got

- Challenge dialog: "Relic Duel 1", 100 points, 156 solves, tags web + gamehacking, by __jason__.
- "Ten relics, ten cards, and an opponent who never seems to lose: the Warden copies every move
  you make, so the best you can do is tie. Beat him. The server checks your match before it
  believes you." Three-part challenge, same attachment for all 3.
- Endpoints: https://idkthectf-relic-duel.chals.io/ and wss://idkthectf-relic-duel.chals.io/ws
- Handout: `work/relic-duel-1/art/relic-duel.zip` -> `art/extracted/`:
  - `relic.wasm` (38,663 bytes): the game server logic (C compiled to wasm)
  - `worker/`: Cloudflare Worker (index.js, warden.js, classic.js, ipkey.js, public/index.html)
  - `relic_duel.py`: terminal WebSocket client
  - `README.txt`: rules and limits (line <= 127 bytes, message <= 8 KiB, daily line budget 5000/IP)

## 2. Protocol and tiers

- `MODE easy|medium|hard` once per connection; `HELP`, `QUIT`.
- Easy: the browser plays locally against the Warden and then reports the match:
  `PLAY relic:bid relic:bid ...` (10 pairs). Server replies `FLAG <flag>` on a verified win,
  else `the Warden is pleased (x-y)` and closes.
- Medium/hard: `BID card` rounds with REVEAL/ACK, tokens/resume (out of scope for part 1).
- Warden AI (same in browser and wasm): if it holds your card -> copy it; else play the smallest
  card above yours; else play its lowest card.

## 3. Reversing relic.wasm (offline)

- Tools: system Python 3.13 (`C:/Users/ASUS/AppData/Local/Programs/Python/Python313/python.exe`)
  has `wabt` + `wasmtime`. `wasm_to_wat` -> `out/relic.wat` (487 KB).
- Exports: a..m (scratch ptr, set-flag, reveal-ms, limits, conn open/line/defer/close/...).
  Game logic: functions 39-53. PLAY handler: func 46.
- func 46 parses 10 `relic:bid` pairs (1-2 digit numbers), then checks both arrays with func 53:
  every value in 1..10, **sum == 55, xor == 11, product == 3628800 (10!)**.
- func 23 = Warden move (copy / smallest above / lowest). func 12/13/14 = scoring and win test
  (you win iff your score > Warden score).
- Local oracle: `scr/local_sim.py` instantiates relic.wasm with wasmtime + wasi shims and feeds
  lines; `MODE easy` + `PLAY ...` prints the server reply (fake flags set via export b).

## 4. The bypass

- func 53's sum/xor/product test accepts TWO multisets of ten values in 1..10:
  (1..10) and **{1,3,3,4,4,4,7,9,10,10}** (sum 55, xor 11, product 10!).
- The duplicate multiset lets you bid 10 twice. First 10: Warden copies it (tie, loses 10).
  Second 10: Warden has no card >= 10, so it plays its lowest remaining card (2) -> you win.
- Brute force over bid orderings (151200) showed the best line: bids
  `10, 9, 7, 4, 4, 4, 3, 3, 1, 10` gives 1 win (round 10) and 3 losses (rounds 5, 6, 8).
- Relics are positional, so order them: won round (10) gets relic 10; lost rounds (5, 6, 8) get
  relics 1, 2, 3; ties get 4..9:
  `PLAY 4:10 5:9 6:7 7:4 1:4 2:4 8:3 3:3 9:1 10:10` -> score 10-6.
- Verified locally: `python scr/local_sim.py "MODE easy" "PLAY 4:10 5:9 6:7 7:4 1:4 2:4 8:3 3:3 9:1 10:10"`
  -> `FLAG FLAG_EASY` (placeholder flag set in the local test setup).

## 5. Next step

Player runs `solve/relic-duel-1/solve.py` against the live WebSocket to collect the real flag.

## 6. SOLVED (2026-12-27 06:49 local)

- Live run `python3 solve/relic-duel-1/solve.py`:
  `RELIC DUEL :: the Warden awaits` / `commands: MODE easy|medium|hard, HELP` /
  `> EASY: send your match as PLAY relic:bid, ten rounds` /
  `> FLAG idk{sum_pr0duct_x0r_1s_n0t_4_s3t_892e83b6}`
- Writeup: `writeups/relic-duel-1/Relic_Duel_1.md` (assets 01-challenge, 02-oracle, 03-solver);
  solver: `solve/relic-duel-1/solve.py`.

## 7. Writeup evidence pass (2026-12-27 06:53-06:58 local)

- Live-site screenshots captured with Playwright (`scr/site_shots.mjs`, run locally): raw/site-01-home.png (hero, Easy game, Terminal panel), raw/site-02-easy-tie.png
  (honest game 0-0 + "the Warden is pleased (0-0)"), raw/site-03-terminal-flag.png (Terminal panel:
  HELP, MODE easy, PLAY line, FLAG).
- Annotated (`scr/annotate_site.py`): assets/04-site-home.png, 05-site-tie.png,
  06-site-terminal-flag.png; terminal renders 02/03 annotated with `scr/annotate_term.py`.
- Writeup embeds 6 images (01 challenge, 02 oracle, 03 solver, 04-06 site).
