# Hash Puzzles 3 - hash puzzles, 400 - working ledger

## 2026-12-27 - intake

- Event: idktheCTF 2026.
- Challenge: **Hash Puzzles 3**, category hash puzzles, 400 points, 107 solves, author Zemi.
- No handout files: one dialog screenshot (327x707).
- Accepted flag supplied by the player and verified locally:

```
red_1138934|blue_32742|green_45798
```

## Spec (from the dialog)

- Three ASCII strings `red_<nonce1>`, `blue_<nonce2>`, `green_<nonce3>`, hashed separately.
- Each nonce is a canonical decimal in 0..9999999 (seven nines; the bound line was zoomed).
- The three SHA-256 digests must share the first 7 hex characters (28 bits); full digests need not match.
- Submission = the three strings joined by pipes; the separator is never hashed; no leading zeroes.
- Example red_123 / blue_456 / green_789 is not a collision (digests start 8087588 / 173f44b / 21d6235).

## Verification

- Digests: red_1138934 `cc5be9d27486...`, blue_32742 `cc5be9d8394e...`, green_45798 `cc5be9d9cddc...`; shared prefix `cc5be9d`; 8th chars 2 / 8 / 9.
- Builder (reproduces the flag): red table 0..1499999 (1,500,000 hashes, 1,495,913 prefixes), blue table 0..1499999 (1,500,000 hashes, 1,495,791 prefixes), scan green from 0 -> first triple at green_45798 (45,799 green hashes), prefix `cc5be9d`; 3,045,799 hashes, 16.7 s.
- `--verify-file` passes; `scr/independent_check.py` rebuilds the tables and confirms the same first hit.

## Numbers

- 28-bit space: 2^28 = 268,435,456.
- P(prefix in red table) = 1.5e6 / 2^28 = 0.00559; in both = 3.12e-05; expected first green hit ~32,100; found at 45,798.
- Hash counts: 1,500,000 red + 1,500,000 blue + 45,799 green = 3,045,799; 16.7 s.

## Artifacts

- `solve/hash-puzzles-3/solve.py` (build / `--verify` / `--verify-file`), `flag.txt`.
- `work/hash-puzzles-3/scr/independent_check.py`.
- `work/hash-puzzles-3/out/`: `build_run.txt`, `build.log`, `build_raw.png`, `verify_run.txt`, `verify.log`, `verify_raw.png`, `independent.log`, `independent_raw.png`.
- `work/annotate_dialogs_batch.py`, `work/annotate_terminals_batch.py`, `work/make_figs_batch.py` (shared batch helpers).
- `writeups/hash-puzzles-3/assets/`: `01-challenge.png`, `02-search.png`, `03-solver.png`, `04-verify.png`, `05-independent-check.png`, `raw/`.

## CyberChef spot check

CyberChef (work/cc_shot_wait.mjs, Fork + From Hex + SHA2-256 on the three strings as hex lines) -> three digests start cc5be9d. Captured in `out/cc_verify_raw.png`, annotated in `assets/06-cyberchef.png` (the tables/green scan stay in Python).

## Status

- [x] bound zoomed: 9999999 (seven nines)
- [x] flag verified (three digests share cc5be9d, 28 bits)
- [x] builder reproduces the exact triple (3,045,799 hashes, 16.7 s)
- [x] independent check OK
- [x] write-up, notes, figures
