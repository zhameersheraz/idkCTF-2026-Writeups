# Relic Duel 1

**Category:** Web
**Author or team:** zham (0xZen)
**Tools:** wasmtime, wabt, Python 3

## Challenge

> Ten relics, ten cards, and an opponent who never seems to lose: the Warden copies every move you make, so the best you can do is tie. Beat him. The server checks your match before it believes you.
>
> Attachments: This is a 3 part challenge, and the same attachment covers all 3.
>
> `python3 relic_duel.py wss://idkthectf-relic-duel.chals.io/ws` or `websocat wss://idkthectf-relic-duel.chals.io/ws`

Web / gamehacking, 100 points, 156 solves, by `__jason__`. This is part 1 of the Relic Duel series, and the handout (`relic-duel.zip`) covers all three parts.

![the Relic Duel 1 challenge dialog](assets/01-challenge.png)  
*The dialog: the Warden copies every move, and "the server checks your match before it believes you".*

The handout contains `relic.wasm` (the game server as deployed), the Cloudflare Worker that runs it (`worker/`), a terminal client `relic_duel.py`, and a README with the rules and limits.

## What I tried

Played the easy game in the browser and got a tie every time. The wasm check accepts a second multiset, so bidding 10 twice beats the copy-cat Warden.

## Solution

### The game and its protocol

The site at `https://idkthectf-relic-duel.chals.io/` has two parts: an **Easy** section where you play the Warden in the browser, and a **Terminal** section that talks to the same WebSocket (`wss://idkthectf-relic-duel.chals.io/ws`).

![the Relic Duel site](assets/04-site-home.png)  
*The live page: the Easy game "Duel the Warden" on top, and the Terminal panel for the same server over `/ws` below.*

`worker/src/index.js` forwards every WebSocket on `/ws` to one Durable Object; `warden.js` just moves bytes between the sockets and `relic.wasm`. All game logic is in the wasm.

The terminal client shows the commands:

```
MODE easy|medium|hard   start playing (once per connection)
BID card                play a card from your hand this round
PLAY r:b r:b ...        easy: report your ten rounds (relic:bid)
HELP                    this text
QUIT                    leave
```

Easy mode is the browser game: the page in `worker/public/index.html` plays ten rounds locally against the Warden, then sends `MODE easy` and `PLAY relic:bid relic:bid ...` (ten pairs) to the server, which either answers `FLAG <flag>` or `the Warden is pleased (x-y)`.

The browser's Warden (`wardenBid`) is three lines: if it holds your card, copy it; else play the smallest card above yours; else play its lowest card. With both hands starting at 1..10 and the Warden copying every card it holds, every round is a tie, so the browser can only ever report 0-0.

![an honest browser match ends 0-0](assets/05-site-tie.png)  
*Playing the Easy game honestly: every round is a tie, the page reports "You did not win (0-0)", and the server answers "the Warden is pleased (0-0)".*

### Disassembling relic.wasm

`wabt`'s `wasm_to_wat` turns the 38 KB module into a 487 KB `relic.wat` (`work/relic-duel-1/out/relic.wat`). The exports `a` to `m` are thin wrappers (scratch buffer, set flag, timers, connection open/line/close); the game logic sits in functions 39 to 53, and the `PLAY` handler is function 46.

Function 46 parses ten `relic:bid` tokens (numbers of one or two digits), then calls function 53 on the relics array and on the bids array. Function 53 is the "is this a legal match" check: for all ten values it requires

```
1 <= v <= 10      (v - 11 <u -10 is the exact test in the wasm)
sum(v)     == 55
xor(v)     == 11
product(v) == 3628800        (= 10!)
```

The Warden's move is function 23 (copy if the mask holds the card, else the smallest card above, else the lowest card), and functions 12, 13 and 14 do the scoring: each round the winner of the round adds the relic's value to their total, and you win the match only if your total is strictly greater than the Warden's.

### The check has a second solution

`sum == 55`, `xor == 11` and `product == 10!` looks like a cheap way to say "the ten values are a permutation of 1..10", but a product, a sum and an xor do not determine a set. Enumerating all ten-element multisets over 1..10 that pass the three tests gives exactly two:

```
1, 2, 3, 4, 5, 6, 7, 8, 9, 10
1, 3, 3, 4, 4, 4, 7, 9, 10, 10
```

The second one has duplicates, and duplicates beat the Warden. With a real permutation the Warden's hand stays equal to yours and every round ties. With `10` twice:

- first `10`: the Warden still holds 10, copies it, tie, both lose the 10;
- second `10`: the Warden has no card left at or above 10, so it must throw its lowest remaining card (2), and the round is won.

The same multiset works for the relics, so the ten relics can also repeat values. Searching the 151,200 orderings of the duplicate bid multiset against the Warden (with the relics as a permutation) gives a best line of one win and three losses: bids `10, 9, 7, 4, 4, 4, 3, 3, 1, 10` win round 10 and lose rounds 5, 6 and 8.

Because the relics are positional, the scores can be loaded: put relic 10 on the won round 10, relics 1, 2 and 3 on the lost rounds 5, 6 and 8, and 4 to 9 on the ties.

```
PLAY 4:10 5:9 6:7 7:4 1:4 2:4 8:3 3:3 9:1 10:10
```

That is 10 points won against 1 + 2 + 3 = 6 lost, so the server should see a 10-6 win.

### Checking it on a local oracle

The handout ships the real `relic.wasm`, so the check can be replayed offline. `work/relic-duel-1/scr/local_sim.py` instantiates the module with wasmtime and the five WASI shims the Worker provides (`clock_time_get`, `random_get`, `fd_write`, `fd_close`, `fd_seek`), sets fake flags through export `b`, feeds lines through export `f`, and decodes the module's send/close events. `oracle_demo.py` wraps that into a readable session.

![the local wasm oracle accepting the duplicate-bid match](assets/02-oracle.png)  
*The local wasm oracle with the duplicate-bid `PLAY` line: it answers `FLAG FLAG_EASY`, the placeholder flag set through export `b`.*

A true permutation with the same Warden gives `the Warden is pleased (0-0)`, and the duplicate line gives the win, so the hole is in the wasm check and not in the live server.

### The live run

`solve/relic-duel-1/solve.py` opens `wss://idkthectf-relic-duel.chals.io/ws`, waits for the banner and the `> ` prompt, sends `MODE easy`, then the `PLAY` line, and prints what comes back.

![the live solver run returning the flag](assets/03-solver.png)  
*The live run: `MODE easy` then the duplicate-bid `PLAY` line, and the server answers with the flag.*

The same line works in the site's own Terminal panel: Connect, `HELP` to see the commands, `MODE easy`, then the `PLAY` line.

![the browser terminal returning the flag](assets/06-site-terminal-flag.png)  
*The Terminal panel on the live site: `MODE easy` and the duplicate-bid `PLAY` line typed into the page, and the server answers with the flag.*

### Solver and verification

The server's reply is the flag:

I wrote `solve/relic-duel-1/solve.py` to repeat the solve (attached): it connects to the WebSocket, sends `MODE easy` and `PLAY 4:10 5:9 6:7 7:4 1:4 2:4 8:3 3:3 9:1 10:10`, and prints the server's answer. My working notes are in `notes.md`.

## Why it worked

- `sum`, `xor` and `product` do not make a set check: the multiset `1,3,3,4,4,4,7,9,10,10` has the same sum (55), xor (11) and product (10!) as `1..10`. The flag name says it outright.
- The duplicate multiset is what beats the copy-cat Warden: the first `10` is copied and removed from its hand, the second `10` finds nothing at or above it and it has to sacrifice its lowest card.
- Ordering the relics matters as much as the bids: the won round carries 10, the three lost rounds carry 1, 2 and 3, the ties carry the rest.
- A wasm module with WASI imports is easy to run locally with wasmtime; a handful of shims turns the deployed server into a fast offline oracle.

## Flag

```
idk{sum_pr0duct_x0r_1s_n0t_4_s3t_892e83b6}
```
