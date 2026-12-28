# Hash Puzzles 10 - hash puzzles, 800 - working ledger

## 2026-12-27 - intake

- Event: idktheCTF 2026.
- Challenge: **Hash Puzzles 10: Eightfold**, category hash puzzles, 800 points, 98 solves, author Zemi.
- No handout files: two dialog screenshots (365x905, 335x912).
- Accepted flag supplied by the player and verified locally: `27ea2,107fe,3285b,183c8,1ba84,22a68,00007,17a01`.

## Spec (from the dialog)

- Formula (raw lane byte for i, BE32 nonce, 72-bit value, i = 0..7):

```
H(i, n) = SHA256(b"HP10|lane|" + bytes([i]) + BE32(n))[:9]
```
- Find 8 nonces with 0 <= n < 262144 (2^18), all distinct, XOR of the eight 72-bit values == 0.
- Submission: 8 comma-separated nonces, exactly 5 lowercase hex characters each, lane order, no spaces.

## Verification of the submitted flag

- Nonces: 163490, 67582, 206939, 99272, 113284, 141928, 7, 96769 (all < 262144, distinct).
- Lane values: 51522ef2afb5c940d7, 8b719b055a667d40d7, 09902be9fd8dcec7eb, a9b87a934f4a2ac7eb,
  c2951190b604092654, 196639aa93d7bd2654, 7cef11ed7d0e235311, dd17dd5a1fc9c75311.
- XOR = 000000000000000000.
- Structure: pairs (0,1), (2,3), (4,5), (6,7) cancel the low 18 bits; the pairs combine in two
  groups of four (0,1)+(4,5) and (2,3)+(6,7) that cancel bits 18..35; the two halves cancel bits 36..71.

## Builder (Wagner)

- 8 lanes x 2^18 = 2,097,152 lane hashes; levels merge on 18-bit chunks.
- Plan [18,18,36]: level 1 4 lists ~2^18, level 2 2 lists ~2^18, level 3 (36 bits) gave 0 candidates
  (mean 1, P(0) = 37%) in 37.6 s.
- Fallback plan [17,18,37]: lists 2^19 -> 2^20, final 37-bit match gave 7 valid distinct-nonce solutions,
  45.0 s total; one flag: `3295f,2a0ae,35f7f,19398,0c233,3e98e,3aa0e,0b3a6` (valid, different from submitted).
- `--verify-file` passes; `scr/independent_check.py` recomputes all lanes and XOR zero.

## Artifacts

- `solve/hash-puzzles-10/solve.py` (build / `--verify` / `--verify-file`), `flag.txt`.
- `work/hash-puzzles-10/scr/independent_check.py`.
- `work/hash-puzzles-10/out/`: `build_run.txt`, `build.log`, `build_raw.png`, `verify_run.txt`, `verify.log`, `verify_raw.png`, `independent.log`, `independent_raw.png`.
- `writeups/hash-puzzles-10/assets/`: `01-challenge.png`, `02-dialog-rules.png`, `03-wagner.png`, `04-solver.png`, `05-verify.png`, `06-independent-check.png`, `raw/`.

## CyberChef spot check

CyberChef (work/cc_shot_wait.mjs, Fork + From Hex + SHA2-256 on the eight 9-byte lane inputs as hex lines) -> eight digests whose first 18 hex chars are the lane values. Captured in `out/cc_verify_raw.png`, annotated in `assets/07-cyberchef.png` (XOR and Wagner stay in Python).

## Status

- [x] flag verified (XOR zero, range, distinct)
- [x] Wagner builder run: 18/18/36 unlucky, 17/18/37 finds 7 solutions
- [x] independent check OK
- [x] write-up, notes, figures
