# Qidong Yuanshen - working notes

## Handout

- No handout files at first; player attached `qidong-yuanshen-player-handout.zip` (67,053,812 bytes).
- Category: misc/forensics (per player; dialog does not show category). 300 points, 89 solves, dialog title "Qidòng Yuánshén".
- Zip contents: `chall.sage` (4,382 B) and `irminsul_dump.raw.zst` (67,032,061 B).
- Flag (player-confirmed): `idk{c4e29708f2a96c30901efbe08dfdf5db}`.
- `chall.sage` reads `archon_params.bin` + `solution.json`, validates lam/beta, alpha, gate pair, 4 roots, tprime via whip matrix and 4 cores, prints flag. No `archon_params.bin` in handout (it is encrypted inside the dump). No Sage on this machine.

## Dump format (page 0 hint, "teyvat frame ledger v5", 4029 B)

- Decompressed size 67,256,320 B = 16,420 pages x 4,096 B.
- Page 0: "IRMSDMP\x01", u32 n_pages=16420, u32 n_roots=5, roots u64le [15415,15918,15383,1,15411],
  u32 crc32 (over bytes 0..55, ok), u16 hint_len=4029, hint text.
- Pages 1..16419: 4,088 body + u64le trailer; decoded ordinal = trailer XOR crc32(body); invalid -> noise.
  13,772 frames decode to 0..16419, covering 12,775 distinct ordinals 0..12774 (499 duplicated).
- Page tables: 512 u64le entries per page; entry bit0 present, bits12..51 target frame, bit61 archon chunk,
  bit62 leyline chunk. Walk: non-leaf -> next page table, leaf -> chunk frame. True walk: no revisited page,
  leaf ordinals exactly 0..K-1.
- Stream key: e_k = full u64le leaf entry for ordinal k; E = e_0..e_{K-1};
  KS = SHAKE256(b"irminsul-ks"||E, K*4088); plain = concat(chunk_k bodies) XOR KS; zstd frame holding
  u64le leyline_len, u64le archon_len, IRML, ARCN.

## Root walks (probe_walk.py, 45 s incl. reductions)

| root | pages | leaves | tag | payload | verdict |
|---|---|---|---|---|---|
| 15415 | 4 | 499 | bit62 | zstd 9,403,217 B; n=80000 nrec=427384 distinct=80000 vs 79999 | decoy (cycle) |
| 15918 | 4 | 498 | bit62 | zstd 9,366,437 B; n=80000 nrec=425712 distinct=79998 vs 79999 | decoy (disconnected) |
| 15383 | 28 | 12775 | bit61 | decrypt head 3bc8ec46 not zstd | rejected |
| 1 | 28 | 12775 | bit62 | zstd 234,742,253 B; n=2000000 nrec=10670067 distinct=1999999 = n-1, connected | REAL |
| 15411 | 4 | 156 | both | leaf ordinals invalid (795880506393344..) | rejected |

## Leyline map -> lam

- IRML v2 tier1 flags0 n=2000000 nrec=10670067 boblen=120 bob digits targets=(1457,1748,1061,1677,1240,1394,1466).
- crc ok. Records 22 B each: u32 u, u32 v, 7 x u16 w.
- Reduce: numpy sort by (min<<32|max), group, bitwise_xor.reduceat per weight column -> 1,999,999 distinct pairs,
  gamma = 10670067 - 1999999 = 8,670,068, U = 2,000,000.
- Weights min 2 max 113 mean 53.10 for all 7 columns. alpha = digit sum(bob) % 2 = 1 == ARCN alpha.
- Tree: connected (2,000,000 nodes, 0..1999999), n-1 edges, no cycles. Diameter 66 edges (BFS).
- R_k: unordered pairs with tree path sum of w[k] == targets[k]; numba centroid decomposition
  (work/qidong-yuanshen/scr/count_paths.py; prunes when all 7 dists > targets; touched-list counters).
  Self-test 20 random trees vs brute force OK. Real: 23 s.
  R = [2260927968, 1210074967, 1793333193, 1092926128, 2329056375, 2416714714, 2333049398]
- lam = SHA256("irminsul" || u64le(gamma) || u64le(U) || u64le(R_0..R_6)) = 10ed3433528945b4a89ec2ff9858bc462a2083b27ea40a29f1010bacce16669f
  SHA256("beta"||lam) == beta: True.

## Archon params

- ARCN 561 B v4 tier1: n 1023 bits, A 122 bits = 4902647659968469165393078739096468479,
  alpha=1, alphah ok, hdr [4,64,12,32,20,16,2,14], poly 0x11d, tp 56 B, tph ok, 4 coreh, whipc=0, corec=0, crc ok.
- gate pair: a0=4428384653558662654, b0=4902647659968469160964694085537805825 (matches player's numbers).
- Fermat: 0 steps (a=ceil(sqrt(n)) gives square d); p 511 bits, q 512 bits, |p-q| 249 bits, both 3 mod 4.
- roots: rp=A^((p+1)/4) mod p, rq mod q, CRT(+-rp,+-rq) -> 4 sorted roots, all r^2==A mod n.
- ring = "ring"||lam||alpha||u128be(r1..r4).
- V 56x56 GF(2^8) from SHAKE256("whip"||ei(a0)||ei(b0)||u8(0),3136), first invertible cnt=0.
- f_minus = V^-1 * tprime. Per member i: sig, E 12x12 (corec=0), comb 48 B, rows 14,15 = v2.E, v3.E.
  For j=0..11 solve u^2+u=f_j (2 roots each), 2^12 choices, c=E^-1 u, filter rows14/15 and
  SHA256("core"+u8(i)+c)==coreh_i -> unique.
  c1=b4841bb3d303a91677b6263e c2=cc6fae8534b85cad5fd0ad3d c3=16ce75be29c08a97b844cf30 c4=e8a3dd637e7d174ee77d05a6
- V*fm == tprime True, sha256(tprime)==tph True, core hashes all True.
- mat = "irminsul-final"||ei(a0)||ei(b0)||u128be(n)||u128be(A)||r1..r4||c1..c4
  sha256(mat) = c4e29708f2a96c30901efbe08dfdf5db59c71adb0d10a4c8e6c614e6b74adcd5
  flag = idk{c4e29708f2a96c30901efbe08dfdf5db}.

## Tooling

- Solver: solve/qidong-yuanshen/solve.py (numpy, numba, zstandard); end-to-end 61 s; prints walk table,
  weights, centroid R, lam, checks, cores, final hash, flag. Also --json out/solution.json.
- Probe: work/qidong-yuanshen/scr/probe_walk.py (walk+decrypt+reduce only, 45 s).
- Exploration: work/qidong-yuanshen/scr/count_paths.py (numba kernel + self-test), solve_archon.py (first core/flag check).
- Evidence: make_dialog.py (01-challenge.png), make_figs.py (02-dump-format.png, 05-archon.png),
  make_evidence.py (03-walk.png, 04-solve.png from real run logs via scripts/kterm_shot.py + annotate_m1).
- Needed `pip install numba` (0.68.1, llvmlite 0.50.0) for the centroid kernel; zstandard already present.
- Out files kept: lam.bin, factors.json, archon_solution.json, solution.json, solve_run.txt, walk_run.txt, 03-walk/04-solve
  logs and raw renders. Large intermediates (dump.bin, plain_*.bin, reduced.npz, tree_csr.npz, ~420 MB) were deleted;
  solve.py and probe_walk.py regenerate them from the handout.

## Artifacts

- solve/qidong-yuanshen/solve.py.
- work/qidong-yuanshen/{art (chall.sage, irminsul_dump.raw.zst, dialog.png), scr, out, NOTES.md, HANDOFF.md, ANSWER.txt}.
- writeups/qidong-yuanshen/{Qidong-Yuanshen.md, notes.md, assets/{01-challenge,02-dump-format,03-walk,04-solve,05-archon}.png, assets/raw/}.

## Status

- [x] dump format read from page 0 hint; page-table walk for all 5 roots
- [x] real payload selected by spanning-tree invariant; decoys explained
- [x] lam rebuilt from R via numba centroid decomposition; beta matches
- [x] gate pair, Fermat, roots, whip inverse, cores recovered; all blob hashes match
- [x] flag reproduced: idk{c4e29708f2a96c30901efbe08dfdf5db}
- [x] write-up, notes, evidence images
