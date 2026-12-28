# Hash Puzzles 4 - hash puzzles, 400 - working ledger

## 2026-12-27 - intake

- Event: idktheCTF 2026.
- Challenge: **Hash Puzzles 4**, category hash puzzles, 400 points, 101 solves, author Zemi.
- No handout files: one dialog screenshot (352x912).
- Accepted flag supplied by the player and verified locally: `7,2,8,0,5,1,6,3,4`.

## Spec (from the dialog)

- Leaves (index: text): 0 ember, 1 cobalt, 2 delta, 3 quartz, 4 orbit, 5 willow, 6 raven, 7 atlas, 8 pixel.
- Leaf hash = SHA256 of 0x00 followed by the leaf ASCII bytes; internal node = SHA256 of 0x01 followed by the left and right 32-byte hashes;
  odd level duplicates the final node at that level; stop when one hash remains.
- Target Merkle root: `5c89132ff29b84f2fe5dee6ee6a5c37398b8795e77ed89d0319833640c5c8526`.
- Submission: nine leaf indices in order, comma separated, each exactly once.

## Reading the target (slashed zero)

- The screenshot font draws zero with a slash; the 48th hex character of the target looks like `8`
  at low resolution but is `0`. The root computed for the submitted order ends
  `...77ed89d0319833640c5c8526`, and brute force over all 9! orderings finds exactly one match
  with that target (none with `8` there).

## Tree for the submitted order 7,2,8,0,5,1,6,3,4

- Order: atlas, delta, pixel, ember, willow, cobalt, raven, quartz, orbit.
- Leaves (8-hex prefix): 61a29a2b, 5c7117fb, aeca420d, e12b441f, cdbe625c, 9ca6ab9a, cacce979, 3e5007e7, 3a8e0e93.
- Level 1 (9 -> 5, last leaf duplicated): b81b1e12, 857f0d06, 1b558768, 30fd2d73, 547c0843 (orbit+orbit).
- Level 2 (5 -> 3, last node duplicated): 96147267, be2f37d4, 86f08474 (547c0843 twice).
- Level 3 (3 -> 2, last node duplicated): 6e9dd1a7, bf8463b4 (86f08474 twice).
- Root: 5c89132ff29b84f2fe5dee6ee6a5c37398b8795e77ed89d0319833640c5c8526 (matches target).

## Verification

- Builder tries all 9! = 362,880 orderings x 11 hashes = 3,991,680 SHA-256 calls, 21.9 s; exactly 1 match: 7,2,8,0,5,1,6,3,4.
- `--verify-file` passes; `scr/independent_check.py` prints all five levels and matches the target root.

## Artifacts

- `solve/hash-puzzles-4/solve.py` (build / `--verify` / `--verify-file`), `flag.txt`.
- `work/hash-puzzles-4/scr/independent_check.py`.
- `work/hash-puzzles-4/out/`: `build_run.txt`, `build.log`, `build_raw.png`, `verify_run.txt`, `verify.log`, `verify_raw.png`, `independent.log`, `independent_raw.png`.
- `work/annotate_dialogs_batch.py`, `work/annotate_terminals_batch.py`, `work/make_figs_batch.py`.
- `writeups/hash-puzzles-4/assets/`: `01-challenge.png`, `02-merkle.png`, `03-solver.png`, `04-verify.png`, `05-independent-check.png`, `raw/`.

## CyberChef spot check

CyberChef (work/cc_shot_wait.mjs, Fork + From Hex + SHA2-256 on 00||atlas and 01||lv3L||lv3R as hex lines) -> leaf hash 61a29a2b... and root 5c89132f... (the target). Captured in `out/cc_verify_raw.png`, annotated in `assets/06-cyberchef.png`.

## Status

- [x] target root read (slashed zero confirmed as 0)
- [x] flag verified (root matches target)
- [x] builder: 9! search, unique match 7,2,8,0,5,1,6,3,4 (21.9 s)
- [x] independent check OK
- [x] write-up, notes, figures
