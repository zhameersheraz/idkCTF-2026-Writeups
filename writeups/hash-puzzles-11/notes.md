# Hash Puzzles 11 - hash puzzles, 900 - working ledger

## 2026-12-27 - intake

- Event: idktheCTF 2026.
- Challenge: **Hash Puzzles 11: Sixteen Lanes**, category hash puzzles, 900 points, 93 solves, author Zemi.
- No handout files: two dialog screenshots (352x902, 335x902).
- Accepted flag supplied by the player and verified locally:
  `03c71,d3e1e,16abf,1c7be,329f4,d4293,486ec,c8f43,f90c2,caaf1,9d8db,7bc27,c895a,ae18e,7c917,71b6c`.

## Spec (from the dialog)

- Formula (raw lane byte for i, BE32 nonce, 96-bit value, i = 0..15):

```
H(i, n) = SHA256(b"HP11|lane|" + bytes([i]) + BE32(n))[:12]
```
- Find 16 nonces with 0 <= n < 1048576 (2^20), all distinct, XOR of the sixteen 96-bit values ==
  `817e51a589d2db3b84a483da`.
- Submission: 16 comma-separated nonces, exactly 5 lowercase hex characters each, lane order, no spaces.

## Verification of the submitted flag

- 16 nonces (5 hex each, all < 1048576, distinct); lane values printed by the verifier.
- XOR = `817e51a589d2db3b84a483da`, matches the target.
- With the target folded into lane 0, pairs (0,1), (2,3), ..., (14,15) cancel their low 20 bits.

## Builder (Wagner)

- Fold the target into lane 0 (XOR), so the goal is XOR == 0.
- 16 lanes x 2^20 = 16,777,216 lane hashes; 4 levels [20,20,20,36].
- First run forgot the fold: 15 final candidates with XOR 0, 0 valid (the decode check compares to target).
- With the fold: level 1 8 lists ~1.05M (248.1 s), level 2 4 lists ~1.05M (45.4 s), level 3 2 lists
  ~1.05M (36.6 s), level 4 (36 bits) 17 candidates (13.3 s); 343.4 s, 17 valid distinct-nonce solutions.
- One valid flag from the builder (different from submitted):
  `fffef,59d02,9732a,26450,ecb51,04c29,4b127,be2da,e6360,28a32,cd9cd,24482,2e2fc,35fc0,8bf98,06954`.
- `--verify-file` passes; `scr/independent_check.py` recomputes all lanes and the XOR target.

## Artifacts

- `solve/hash-puzzles-11/solve.py` (build / `--verify` / `--verify-file`), `flag.txt`.
- `work/hash-puzzles-11/scr/independent_check.py`.
- `work/hash-puzzles-11/out/`: `build_run.txt`, `build.log`, `build_raw.png`, `verify_run.txt`, `verify.log`, `verify_raw.png`, `independent.log`, `independent_raw.png`.
- `writeups/hash-puzzles-11/assets/`: `01-challenge.png`, `02-dialog-rules.png`, `03-wagner.png`, `04-solver.png`, `05-verify.png`, `06-independent-check.png`, `raw/`.

## CyberChef spot check

CyberChef (work/cc_shot_wait.mjs, Fork + From Hex + SHA2-256 on the sixteen 15-byte lane inputs as hex lines) -> sixteen digests whose first 24 hex chars are the lane values. Captured in `out/cc_verify_raw.png`, annotated in `assets/07-cyberchef.png` (XOR and Wagner stay in Python).

## Status

- [x] flag verified (XOR target, range, distinct)
- [x] Wagner builder run (after target fold fix): 17 valid solutions, 343.4 s
- [x] independent check OK
- [x] write-up, notes, figures
