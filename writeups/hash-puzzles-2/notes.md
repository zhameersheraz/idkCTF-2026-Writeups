# Hash Puzzles 2 - hash puzzles, 300 - working ledger

## 2026-12-27 - intake

- Event: idktheCTF 2026.
- Challenge: **Hash Puzzles 2**, category hash puzzles, 300 points, 101 solves, author Zemi.
- No handout files: the whole challenge is the dialog text, one 332x842 screenshot
  (`art/dialog.png`, card at x 8..319, y 9..835).
- **Correction (player):** the accepted flag is `left_1803188` with `right_53580`, shared
  prefix `727398a83`. The first local solve misread the bound as 999999; the bound line
  is `9999999` (seven nines), confirmed at 6x/8x zoom (`assets/02-bound.png`).

## Dialog text

- "Two different messages. One matching fingerprint."
- "SHA-256 is supposed to make collisions practically impossible. Fortunately, we're
  only interested in part of the hash."
- Task: construct two different ASCII strings whose SHA-256 digests have identical
  first 9 hexadecimal characters (36 bits).
- Formats: first string `left_<nonce>`, second string `right_<nonce>`.
- `<nonce>` is a decimal integer between 0 and 9999999, inclusive, without leading zeroes.
- Submission format: the two complete strings joined by a pipe:

```
left_<nonce1>|right_<nonce2>
```

- Requirements: matching first 9 hex chars; both complete strings follow their formats;
  no leading zeroes in either nonce; hash only the individual strings, not the separator
  or the combined submission.
- Example submission (nonces 12345 and 67890) is explicitly not a valid collision.

## Math

- 9 hex chars = 36 bits: 16^9 = 2^36 = 68,719,476,736 possible fingerprints.
- Nonce range 0..9999999: 10,000,000 values per side.
- Full pair space: 10^7 x 10^7 = 10^14 pairs -> 10^14 / 2^36 = 1455.19 expected collisions.
- 2M-left table x 10M right: 2e6 x 10^7 / 2^36 = 291.04 expected pairs.
- Per right hash hit probability with the 2M table: 2e6/2^36 = 2.9104e-05.
- Expected first hit right nonce: 2^36/2e6 = 34,359.7.
- Actual first hit: right nonce 53,580 (53,581 right hashes; P(no earlier hit) = 0.2103).
- One-sided preimage (one string fixed): 2^36 = 68.7 billion hashes expected, about
  64 hours at ~300,000 hashes/s in Python; the nonce range cannot cover it.
- Birthday balance point: sqrt(2^36) = 2^18 = 262,144 per list.
- Misread (six nines) 1M x 1M: 10^12 / 2^36 = 14.55 expected pairs; found 12.

## Attempts

1. First read: bound taken as 999999 (six nines). Built left table 0..999999 and scanned
   right 0..999999 (`--left-max 999999 --right-max 999999 --all`): 2,000,000 hashes,
   7.1 s, 12 pairs, first left_199687 with right_60438 (prefix `eb655fd58`)
   (`out/misread_run.txt`, `out/misread.log`). Hashes correctly on the first 36 bits but
   is not the accepted flag.
2. Player correction + zoom: the bound line reads `9999999` (seven nines); the accepted
   pair is left_1803188 with right_53580, prefix `727398a83` (`assets/02-bound.png`).
3. Accepted search (default): left table 0..1999999 (2,000,000 strings, 1,999,977 distinct
   prefixes, 23 left-left duplicate pairs); scan right from 0, stop at first hit ->
   right_53580 meets left_1803188 (2,053,581 hashes, 9.7 s)
   (`out/solve_run.txt`, `out/run.log`).
4. `--verify` on the pair -> `valid collision pair` (`out/verify.log`).
5. `openssl dgst -sha256` on each string separately: both start `727398a83`; 10th hex
   char is `b` on the left, `0` on the right (`out/verify.log`).
6. Full 2M x 10M scan (`--all`): 12,000,000 hashes, 59.25 s, 282 pairs (expected 291.04).
   The accepted pair is #1 by right nonce; the misread pair is #2 (`out/all_pairs_run.txt`).
7. Independent check `scr/independent_check.py` (sorted 36-bit ints + bisect, scan right
   from 0): first hit right_53580 -> left_1803188, same pair, submitted pair valid
   (`out/independent_check.txt`, `out/independent.log`).

## Numbers

- Left table 2M: 2,000,000 hashes, 1,999,977 distinct prefixes, 23 duplicate pairs.
- Right scan: 53,581 hashes (0..53580).
- Full 2M x 10M scan: 282 pairs.
- Accepted pair digests:
  - `left_1803188` -> `727398a83bc7dbe2ebc80a8945270f4e9fd0c805433b161bb0269c5188618185`
  - `right_53580`  -> `727398a830971755a11378b599cbc87339380042f3003e4b42d2c801d27179a0`
- Shared prefix: `727398a83` (9 hex = 36 bits); 10th hex char `b` vs `0`.

## Chosen pair

- Submission line:

```
left_1803188|right_53580
```

## Artifacts

- `solve/hash-puzzles-2/solve.py`: 2M table + right scan (default stops at first hit),
  `--all`, `--left-max`/`--right-max`, `--verify`.
- `work/hash-puzzles-2/scr/independent_check.py`: sorted fingerprints + binary search.
- `work/hash-puzzles-2/scr/make_dialog.py`: crops/upscales the dialog, yellow box, title bar.
- `work/hash-puzzles-2/scr/make_bound.py`: 6x zoom of the bound line (seven nines).
- `work/hash-puzzles-2/scr/make_figs.py`: draws `03-birthday.png` and `06-collision.png`.
- `work/hash-puzzles-2/scr/annotate_terminals.py`: yellow boxes + labels on
  `04-first-attempt.png`, `05-solver.png`, `07-verify.png`, `08-independent-check.png`.
- `work/hash-puzzles-2/out/`: `misread_run.txt`, `misread.log`, `misread_raw.png`,
  `solve_run.txt`, `run.log`, `solver_raw.png`, `verify.log`, `verify_raw.png`,
  `independent.log`, `independent_raw.png`, `independent_check.txt`, `all_pairs_run.txt`.
- `writeups/hash-puzzles-2/assets/`: `01-challenge.png` .. `08-independent-check.png`, `raw/`.

## CyberChef spot check

CyberChef (work/cc_shot_wait.mjs, Fork + From Hex + SHA2-256 on hex lines of left_1803188 and right_53580) -> both digests start 727398a83. Captured in `out/cc_verify_raw.png`, annotated in `assets/09-cyberchef.png` (the search itself stays in Python).

## Status

- [x] bound re-read at 6x/8x zoom: 9999999 (seven nines)
- [x] misread 1M x 1M search recorded (12 pairs, left_199687 with right_60438, not accepted)
- [x] accepted search: 2M left table + right scan from 0 -> left_1803188 with right_53580
- [x] full 2M x 10M scan: 282 pairs, accepted pair #1, misread pair #2
- [x] openssl + `--verify` + independent sorted-fingerprint binary-search check
- [x] write-up, notes, solver, figures updated to the accepted pair
