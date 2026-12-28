# Hash Puzzles 12 - hash puzzles, 1000 - working ledger

## 2026-12-27 - intake

- Event: idktheCTF 2026.
- Challenge: **Hash Puzzles 12: Carry Chain**, category hash puzzles, 1000 points, 96 solves, author Zemi.
- No handout files: three dialog screenshots (362x900, 382x915, 355x645; third overlaps second).
- Accepted flag supplied by the player and verified locally (32 nonces, 223 chars):
  `14ca86,19863b,04c349,191c01,0e1188,1e0167,05f622,1790dd,0e73d4,01fb58,1194a0,0c863d,0486c2,1bc3ef,05b129,04bd9b,12c9e5,04c575,095bc2,1ec63f,039993,0d0c2c,1aa755,040e86,042d23,137bcd,009f90,084479,12fcd9,0d348e,0c7423,17169f`.

## Spec (from the dialog)

- Formula (raw lane byte for i, BE32 nonce, 120-bit value, i = 0..31):

```
H(i, n) = SHA256(b"HP12|lane|" + bytes([i]) + BE32(n))[:15]
```
- Find 32 nonces with 0 <= n < 2097152 (2^21), pairwise distinct, with
  `(H(0,n0) + ... + H(31,n31)) mod 2^120 == T`, T = `0e7b7e0b4cf7a8308a1dd067f00c7f`.
- Operation is ordinary integer addition modulo 2^120 (carries), not XOR.
- Submission: 32 comma-separated nonces, exactly 6 lowercase hex characters each, lane order, no spaces.

## Target reading (slashed zero)

- The screenshot font draws zero with a slash: the leading `0` and the `0` in `a830` look like `8` at
  low resolution. The sum of the submitted nonces is `0e7b7e0b4cf7a8308a1dd067f00c7f`, which confirms
  T = `0e7b7e0b4cf7a8308a1dd067f00c7f` (30 hex chars).

## Verification of the submitted flag

- 32 nonces (6 hex each, all < 2097152, pairwise distinct); lane values printed by the verifier.
- Sum mod 2^120 = `0e7b7e0b4cf7a8308a1dd067f00c7f` = T.
- `--verify-file` passes; `scr/independent_check.py` recomputes all 32 lanes and the sum.

## Builder

- `solve/hash-puzzles-12/solve.py` implements Wagner for modular sums: fold T into lane 0
  (`(H(0,n) - T) mod 2^120`), merge 32 lanes in 5 levels (20+20+20+20+40 bits) with
  key(left) = (v >> shift) & mask, key(right) = -(v >> shift) & mask, merged value = (a + b) mod 2^120.
- NOT run to completion here: level-1 output is 16 lists of ~2^20 entries (~1 GB of Python ints) and
  the machine had < 1 GB free memory. The submitted flag is verified by replay and independent check.

## Artifacts

- `solve/hash-puzzles-12/solve.py` (build / `--verify` / `--verify-file`), `flag.txt`.
- `work/hash-puzzles-12/scr/independent_check.py`.
- `work/hash-puzzles-12/out/`: `verify_run.txt`, `verify.log`, `verify_raw.png`, `independent.log`, `independent_raw.png`.
- `writeups/hash-puzzles-12/assets/`: `01-challenge.png`, `02-dialog-rules.png`, `03-dialog-format.png`, `03-carry.png`, `04-verify.png`, `05-independent-check.png`, `raw/`.

## CyberChef spot check

CyberChef (work/cc_shot_wait.mjs, Fork + From Hex + SHA2-256 on the 15-byte lane inputs for lanes 0, 1, 30, 31) -> four digests matching the lane table. Captured in `out/cc_verify_raw.png`, annotated in `assets/06-cyberchef.png` (the 32-way modular sum stays in Python).

## Status

- [x] target T read (slashed zero confirmed as 0)
- [x] flag verified (sum mod 2^120 equals T, range, distinct)
- [ ] builder not run (memory); included in solve.py
- [x] independent check OK
- [x] write-up, notes, figures
