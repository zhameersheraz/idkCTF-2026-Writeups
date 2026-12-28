# Hash Puzzles 8 - hash puzzles, 600 - working ledger

## 2026-12-27 - intake

- Event: idktheCTF 2026.
- Challenge: **Hash Puzzles 8** on the platform card (600 points, 65 solves, author Zemi);
  the description itself opens with the heading **"Hash Puzzles 9: Second Opinion"**.
  Category: hash puzzles (same series as Hash Puzzles 1).
- No handout files: the whole challenge is the dialog text, sent as 5 scrolled screenshots.
- Target commitment: `8b6844e8fbed3c74302032708b2ec42e8bc1ee225322157e044dbec9dbc085d2`.
- Certificate recovered locally (see `ANSWER.txt` and `solve/hash-puzzles-8/certificate.txt`).

## Spec from the dialog

- State: 40 bits = 5 bytes. `state0 = SHA256(b"HP9│IV")[:5]`.
- Block: unsigned 32-bit int, 4 bytes big-endian. `F(state, word) = SHA256(state ‖ BE32(word))[:5]`.
- Original message: `block[i] = int.from_bytes(SHA256(b"HP9│original│" + BE32(i))[:4], "big")`, i = 0..262143.
- Commitment: `SHA256(b"HP9│FINAL│" ‖ state ‖ BE32(262144))`, full 32-byte hex.
- Goal: second message, exactly 262,144 blocks, differs from the original in >= 60,000
  block positions, same final commitment, reconstructed from the certificate.
- Certificate: 17 stages i = 0..16. At stage i, current state S, provide a[i], b[i]:
  - short branch: 1 block a[i] -> F(S, a[i])
  - long branch: 2^i copies of FILL(i), then b[i] -> F(T, b[i]), T = state after the 2^i fillers
  - FILL(i) = 0xA5A5A5A5 ^ ((0x9E3779B9 * (i + 1)) & 0xFFFFFFFF)
  - both branches must end in the same 40-bit state; next stage starts there.
- Bridging: H[j] = original state after j blocks; S17 = state after 17 stages.
  Choose j in [65536, 131089] and 32-bit bridge with F(S17, bridge) = H[j].
- Expansion: mask = j - 1 - 17; bit i of mask: 0 = short, 1 = long. Total blocks before
  bridge must be j - 1; bridge is block j - 1; then original blocks j..262143.
- Submission: one line `j│bridge│a0,b0;a1,b1;...;a16,b16`; j decimal, no leading zeros;
  every block 8 lowercase hex chars; 17 pairs separated by semicolons; no spaces.

## Validation of the spec

- IV = d3dba3b619; original final state after 262144 blocks = a08cc1a773.
- Recomputed commitment = 8b6844e8fbed3c74302032708b2ec42e8bc1ee225322157e044dbec9dbc085d2
  (matches the dialog, so IV, BE32 and the block derivation are read correctly).

## Solve

1. Stage collisions: 40-bit state -> birthday search needs ~2^20 work per stage.
   Store short-side states F(S, a) for a = 0..2^20-1 in a table, scan long-side b = 0, 1, 2, ...
   until F(T, b) is in the table. Expected 2^20 short + 2^20 long hashes per stage.
   - Parallelised with an 8-worker process pool over shared-memory numpy arrays (sorted
     states + argsort); each stage adds a 2^20 short-side chunk if 8 rounds of long-side
     scanning (4,194,304 b's) miss.
   - Stage 15 was the only unlucky one: first chunk + 4,194,304 long-side candidates missed,
     so it added a second chunk (2,097,152 short hashes, 6,291,456 long-side candidates).
2. Bridge: computed H[65536..131089] (65,554 targets) from the original message, then scanned
   bridge = 0, 1, 2, ... looking the state up in the sorted H table. Hit at bridge = 0010836e:
   F(S17, bridge) = H[103759] = 79f5b90ad8. (1,572,864 bridge candidates tested; expected
   ~16.8M, so a lucky early hit.)
3. Expansion: mask = 103759 - 18 = 103741 = 0b11001010100111101 (10 long, 7 short).
   - long stages: 0, 2, 3, 4, 5, 8, 10, 12, 15, 16 -> 2 + 5 + 9 + 17 + 33 + 257 + 1025 + 4097 + 32769 + 65537 = 103,751 blocks
   - short stages: 1, 6, 7, 9, 11, 13, 14 -> 7 blocks
   - 103,751 + 7 = 103,758 = j - 1 blocks before the bridge; + 1 bridge = j blocks;
     + original[j:] (262,144 - 103,759 = 158,385 blocks) = 262,144 blocks.
4. Result: S17 = 41cf73fa93; all 103,759 blocks before the tail differ from the original
   (indices 0..103,758); final state a08cc1a773; commitment matches the dialog.

## Stats

- Short-side hashes: 18 chunks * 1,048,576 = 18,874,368.
- Long-side hashes: 24,117,248. Bridge hashes: 1,572,864. Total stage+bridge: 44,564,480.
- Filler steps: sum 2^i = 131,071. Elapsed: 51.4 s (8 workers), earlier run 72.4 s.

## Certificate (321 chars)

```
103759|0010836e|00020d55,00076fc8;0009ab71,000cfcaf;000914a3,0002db19;000a9f40,00051df9;000de8e2,0002210b;00028e73,0008639d;000dacdd,000d174b;000a4a0d,00247012;00041a2a,001148dc;000c7225,001283b3;00032e3f,0009cf6f;000e2e12,000f0654;000cc140,000b7822;000b00bd,001c07b1;000bed96,000a4ece;000170c7,005aa06f;000ab7fc,00070300
```

## Verification

- `solve/hash-puzzles-8/solve.py` re-checks the certificate (format, j range, mask fits,
  17 stage collisions, bridge, length, diff count, commitment).
- `work/hash-puzzles-8/scr/independent_check.py` is a second, independent implementation
  written straight from the dialog: format regex, stage replay, bridge, expansion, diff
  count (103,759), commitment. All checks passed.

## Artifacts

- `art/` - the 5 raw dialog screenshots.
- `scr/make_dialog.py` - stitches the 5 screenshots (seams: overlap 38, cut+15, overlap 36,
  overlap 796) and writes `01-challenge.png`, `02-dialog-rules.png`, `03-dialog-format.png`.
- `scr/make_figs.py` - draws `04-construction.png` and `05-collision.png`.
- `scr/annotate_terminals.py` - yellow boxes + labels on `06-solver.png`, `07-verify.png`.
- `scr/independent_check.py` - independent verifier.
- `scr/bench_pool.py`, `scr/zoom_*.png`, `scr/z_img*.png`, `scr/seam_*.png` - scratch.
- `out/` - `solve_run.txt`, `run.log`, `solver_raw.png`, `verify_run.txt`, `verify.log`,
  `verify_raw.png`.
- `writeups/hash-puzzles-8/assets/` - `01-challenge.png` .. `07-verify.png` and `raw/`.

## CyberChef spot check

CyberChef (work/cc_shot_wait.mjs, From Hex + SHA2-256 on the 19-byte commitment preimage 4850397c...00040000) -> 8b6844e8...dbc085d2, the dialog commitment. Captured in `out/cc_verify_raw.png`, annotated in `assets/08-cyberchef.png`.

## Status

- [x] dialog stitched and spec read (title quirk noted)
- [x] original commitment reproduced (validates the spec)
- [x] 17 stage collisions + bridge found, certificate expanded and verified
- [x] independent verifier passes
- [x] write-up, notes, solver, figures
- [x] preview fix: ASCII vertical bars removed from prose and inline code (the preview panel
      reads pipe lines as tables); formulas and the certificate now sit in fenced code blocks
