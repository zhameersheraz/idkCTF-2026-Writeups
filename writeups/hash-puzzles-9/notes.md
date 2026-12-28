# Hash Puzzles 9 - hash puzzles, 700 - working ledger

## 2026-12-27 - intake

- Event: idktheCTF 2026.
- Challenge: **Hash Puzzles 9**, category hash puzzles, 700 points, 81 solves, author Zemi.
- No handout files: two overlapping dialog screenshots (341x896, 347x902).
- Player supplied the accepted flag (280 chars, 15 pairs + root); verified locally.

## Spec (from the dialog)

- State: 40 bits = 5 raw bytes.
- Compression: F(state, nonce) = SHA256(state followed by BE32(nonce))[:5]; nonce is a
  u32, BE32 = 4 big-endian bytes (9 bytes hashed, first 5 digest bytes kept).
- Leaves: 16 states H[0..15] from the HP9 prefix plus one index byte, first 5 bytes. The
  prefix has a TRAILING pipe (confirmed at 10x zoom). Exact formulas:

```
F(state, nonce) = SHA256(state || BE32(nonce))[:5]
H[i]           = SHA256(b"HP9|prefix|" + bytes([i]))[:5]
```
- Levels: level 0 merges the 16 leaves in pairs (0,1), (2,3), ..., (14,15) -> 8 states;
  level 1: 8 -> 4; level 2: 4 -> 2; level 3: 2 -> 1. 15 merges total.
- Submission: 15 pairs `a,b` separated by `;`, then a pipe, then the 10-hex root; each nonce
  exactly 8 lowercase hex chars, root exactly 10 lowercase hex chars, pairs in processing
  order (8 from level 0, 4 from level 1, 2 from level 2, 1 from level 3), root = final
  5-byte state, no spaces/prefixes/extra text.

## Flag

```
0005e4e9,000cb177;000a8a37,00064c53;000b8d19,00056e4e;000ff780,0003b926;0005bccb,0007d770;000f6398,0006e85f;0007d065,0007d2b1;000d3f62,001dff5b;000a87fb,000ef269;00025254,00058c20;00039a4c,000bdbcf;0007e19b,0004b485;000ef2e6,0002a4bf;000697a4,0020d309;0008cada,00295994|63b252842a
```

## Attempts / verification

1. First replay with the prefix missing its trailing pipe failed at merge 0 (left `6982...`
   vs right `6ed6...`); 10x zoom of the formula line showed the prefix ends with a pipe.
   With the trailing pipe all 15 merges and the root match.
2. Verifier `solve.py --verify-file flag.txt`: 15/15 merges equal, root `63b252842a` OK
   (`out/verify_run.txt`, `out/verify.log`).
3. Builder `solve.py` (table a = 0..2^20-1 first-wins, scan b from 0): reproduces the exact
   same 15 pairs and root; 15,728,640 left + 12,752,737 right = 28,481,377 SHA-256 calls,
   144.1 s (`out/build_run.txt`, `out/build.log`). Pair 0 hit at a=`0005e4e9`, b=`000cb177`
   (831,864 right hashes); root pair #14 at a=`0008cada`, b=`00295994` (2,709,909 right
   hashes).
4. Independent replay `scr/independent_check.py`: format regex + both F values per pair +
   root, all OK (`out/independent.log`).
5. CyberChef: Fork + From Hex + SHA2 (Size 256) on the two root-merge 9-byte inputs
   `bb21a28e730008cada` and `cdc9a7c5b300295994` -> both digests start `63b252842a`
   (`out/cc_root_raw.png`, `assets/07-cyberchef.png`). The search itself cannot be done in
   CyberChef: it needs a 2^20-entry prefix table and ~2M hashes per merge.

## Numbers

- 40-bit state space: 2^40 = 1,099,511,627,776.
- Per merge: 2^20 = 1,048,576 left hashes; right hashes geometric with mean 2^20.
- 15 merges: 15,728,640 left hashes; 12,752,737 right hashes (min 173,248 at merge 12, max
  2,709,909 at merge 14); total 28,481,377 SHA-256 calls; 144.1 s (~200k hashes/s including
  dict inserts).
- Leaves H[0..15]: `096a4a80cd 5c15ec2c6c 7dd3af7682 726f61e04f 6b962ade35 d6b3f980e8
  77c771d60e cb143424d4 c75122e55d 6e7d3673ff 46aad75b95 a6eaa05154 8724a2031e 15f6ea4d1a
  287cf5269f fa6330a908`.
- Level 0 out: `6982069e01 916690c02b e4f287a555 1b3be2dbfb 2bf16f3994 42499ee7ce 586eb85329
  d1cfb52f62`.
- Level 1 out: `644220fe06 d5434f4892 f132b18666 df9eda9e47`.
- Level 2 out: `bb21a28e73 cdc9a7c5b3`.
- Root: `63b252842a`.

## Artifacts

- `solve/hash-puzzles-9/solve.py`: builder (default), `--verify`, `--verify-file`;
  `solve/hash-puzzles-9/flag.txt` (280 chars).
- `work/hash-puzzles-9/scr/independent_check.py`: independent replay.
- `work/hash-puzzles-9/scr/make_dialog.py`: annotated dialog parts 1 and 2.
- `work/hash-puzzles-9/scr/make_figs.py`: `03-diamond.png`, `04-merges.png`.
- `work/hash-puzzles-9/scr/annotate_terminals.py`: `05-verify.png`, `06-builder.png`,
  `08-independent-check.png`.
- `work/hash-puzzles-9/scr/annotate_cyberchef.py` + `cc_probe_ui*.mjs`: `07-cyberchef.png`
  (Fork + From Hex + SHA2-256 on the root merge).
- `work/hash-puzzles-9/out/`: `verify_run.txt`, `verify.log`, `verify_raw.png`,
  `build_run.txt`, `build.log`, `build_raw.png`, `independent.log`, `independent_raw.png`,
  `cc_root_raw.png`.
- `writeups/hash-puzzles-9/assets/`: `01-challenge.png` .. `08-independent-check.png`, `raw/`.

## Status

- [x] spec read at 3x/10x zoom (trailing pipe in the HP9 prefix)
- [x] flag replayed: 15/15 merges equal, root `63b252842a`
- [x] builder reproduces the exact 15 pairs + root (28,481,377 hashes, 144.1 s)
- [x] independent replay OK
- [x] CyberChef verification of the root merge
- [x] write-up, notes, figures
