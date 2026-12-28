# Qidong Yuanshen

**Category:** Forensics
**Author or team:** zham (0xZen)
**Tools:** Python 3, NumPy, Numba, zstandard

## Challenge

> You click Launch. The screen flashes white.
>
> Tonight, however, you are not opening the game; Teyvat is opening you.
>
> You do not wake up in Mondstadt, nor in Liyue or Sumeru. You are standing inside Irminsul, the World Tree, the ledger of heaven and earth, where every single leaf is a memory: the tolling bells of Inazuma, the scent of incense from Liyue Harbor, and even the names that the world itself has erased. And the tree is sick. The poison of forbidden knowledge, the very affliction that plunged Sumeru into nightmare during the Cataclysm, still seeps through its branches. Memories are twisted, overwritten, and forged; some fabrications are flawless down to the finest stroke, distinguishable only by the Ley Lines. Mistake a single thread, and you become one whose name Irminsul devours, as if you had never existed.
>
> Deepest beneath the canopy of roots lies a memory belonging to no page of the ledger: the Primordial Word, the very first verse hummed by the Primordial One when Teyvat was still an unnamed sun. The Heavenly Principles sealed it away, erased its name from all memory, and wiped out its very language. The ancients passed down a legend: whoever can recite those words in the exact erased language will be obeyed by the world as though by the very creator who wrote it into being.
>
> So descend. Follow the true stream of memories. Mend the Ley Lines until the world resonates to its proper rhythm. Only then will you be worthy to stand before the gate of the dead language, and speak.
>
> Yet that gate will not open for one who only knows how to move forward. The Primordial Word was usurped, and the Heavenly Principles hold the key using the very seal of that usurpation. Before you speak, you must reverse-usurp: trace backward along the very seal you have just uncovered, climb back to its root, and call out the true hidden name. Descend through the true vein, then climb back by the true seal. Miss either half, and the gate remains deaf.
>
> Irminsul does not believe in pleas. It believes only in those who walk the entire path. And it records everything.

Misc/Forensics, 300 points, 89 solves (the dialog shows the title as "Qidòng Yuánshén" and 300 points; the category is not shown in the dialog). The handout is `qidong-yuanshen-player-handout.zip` (67,053,812 bytes) with two files:

| File | Size | What it is |
|---|---|---|
| `chall.sage` | 4,382 | the checker: reads `archon_params.bin` + `solution.json`, validates everything, prints the flag |
| `irminsul_dump.raw.zst` | 67,032,061 | a zstd-compressed memory dump: 16,420 pages of 4,096 bytes |

`chall.sage` expects `archon_params.bin` next to it, but that file is not in the handout: it is encrypted inside the dump. Sage is not installed here either, so instead of running `chall.sage` we re-implemented its checks in Python and matched every value against a hash stored in the blob.

![the Qidong Yuanshen challenge dialog](assets/01-challenge.png)

## What I tried

Parsed the dump and walked the five roots; four fail the checks. Root 1 gives the leyline map, the tree reduction and the gate pair.

## Solution

### The dump format

Decompressing `irminsul_dump.raw.zst` gives 67,256,320 bytes, i.e. exactly 16,420 pages of 4,096 bytes. Page 0 is a header that carries the whole specification as a 4,029-byte ASCII hint ("teyvat frame ledger v5"):

- `"IRMSDMP\x01"`, `u32le n_pages = 16420`, `u32le n_roots = 5`, five `u64le` candidate roots `15415, 15918, 15383, 1, 15411`, a `u32le` crc32 over the preceding bytes (matches), `u16le hint_len = 4029`, then the hint text.

Pages 1 to 16,419 are frames: 4,088 body bytes followed by a `u64le` trailer, and `decoded ordinal = trailer XOR crc32(body)`. Frames whose decoded ordinal is invalid are noise. In this dump 13,772 frames decode to ordinals in `0..16419`; they cover the 12,775 values `0..12774` with 499 ordinals appearing two or three times.

Page tables are 512 `u64le` entries filling a whole 4,096-byte page:

| bits | meaning |
|---|---|
| bit 0 | present |
| bits 12..51 | target frame ordinal |
| bit 61 | archon chunk tag |
| bit 62 | leyline chunk tag |

Walking from a root means reading its page table: present entries without a tag bit chain to another page table (the next level), present entries with exactly one tag bit are leaves pointing at a chunk frame. The true walk revisits no frame and its tagged leaves decode to ordinals `0..K-1` exactly once. The walk is also the key: `e_k` is the full `u64le` leaf entry whose target frame decodes to ordinal `k`, and `chunk_k` is the 4,088-byte body of that target frame, ordered by ordinal:

```
E     = e_0 || e_1 || ... || e_{K-1}
KS    = SHAKE256(b"irminsul-ks" || E, K*4088)
plain = (chunk_0 || ... || chunk_{K-1}) XOR KS
```

The plaintext is one zstd frame holding `u64le leyline_len`, `u64le archon_len`, `leyline_map.bin` (magic `IRML`) and `archon_params.bin` (magic `ARCN`, 561 bytes).

![Qidong Yuanshen: dump layout, page-table entry bits, root walk results and keystream](assets/02-dump-format.png)

### Walking the five roots

Five candidate roots are given. Walking all of them gives:

| root | pages | leaves | leaf tag | decrypted payload | verdict |
|---|---|---|---|---|---|
| 15415 | 4 | 499 | bit 62 | zstd 9,403,217 B: `n = 80000`, `nrec = 427384`, 80,000 distinct pairs vs `n-1 = 79999` | decoy (one cycle) |
| 15918 | 4 | 498 | bit 62 | zstd 9,366,437 B: `n = 80000`, `nrec = 425712`, 79,998 distinct pairs vs `n-1 = 79999` | decoy (disconnected) |
| 15383 | 28 | 12775 | bit 61 | 12,775 chunks, decrypted head `3bc8ec46` is not a zstd frame | rejected (wrong tag set) |
| 1 | 28 | 12775 | bit 62 | zstd 234,742,253 B: `n = 2000000`, `nrec = 10670067`, 1,999,999 distinct pairs = `n-1`, connected | **real** |
| 15411 | 4 | 156 | both | leaf ordinals `795880506393344..18411625758402982963` | rejected (invalid ordinals) |

Three roots give a clean walk and a valid zstd payload, but only root 1 reduces to a spanning tree. Roots 15415 and 15918 are small `n = 80000` parallel instances: the first has 80,000 distinct reduced pairs for 80,000 nodes (one cycle), the second has 79,998 (one node too many or disconnected), so both fail the tree invariant. Root 15383 has the same shape as root 1 (28 pages, 12,775 leaves) but its leaves carry bit 61 instead of bit 62; because the tag bit is part of the `u64le` leaf entry, its `E` produces a different keystream and the decryption is garbage. Root 15411's leaves do not decode to a contiguous ordinal range at all.

![terminal: walking all five candidate roots, decrypting and reducing each payload](assets/03-walk.png)

Root 1 gives `K = 12775` chunks, a 234,742,253-byte zstd frame, `leyline_len = 234,741,676`, `archon_len = 561`, and both embedded CRCs check out.

### The leyline map and `lam`

`leyline_map.bin` (`IRML`, version 2, tier 1, flags 0) has `n = 2,000,000` nodes, `nrec = 10,670,067` records and a 120-digit decimal string `bob`. After the 56-byte target list come the records: `u32le u`, `u32le v`, seven `u16le` weights `w[0..6]`, then a `u32le` crc32. Records repeat edges: for each unordered pair `{u, v}` the true weight vector is the per-position XOR of all payloads of that pair.

Reduction with numpy (10.67M records sorted by the packed 64-bit key `min(u,v) * 2^32 + max(u,v)`, then `bitwise_xor.reduceat` over each weight column) gives exactly 1,999,999 distinct pairs for 2,000,000 nodes. The reduced graph is connected and acyclic, so it is a spanning tree:

- `gamma = nrec - (n - 1) = 10,670,067 - 1,999,999 = 8,670,068`, `U = n = 2,000,000`;
- all 7 weight columns lie in `[2, 113]` (mean 53.10), and the 7 targets are `(1457, 1748, 1061, 1677, 1240, 1394, 1466)`;
- `alpha = digit sum(bob) mod 2 = 1`, which equals the `alpha` byte stored in `archon_params.bin`.

For each `k`, `R_k` is the number of unordered node pairs `{x, y}` whose tree-path sum of the reduced `w[k]` equals `targets[k]`. The tree has diameter 66 edges and 2,000,000 nodes, so this needs a real algorithm: centroid decomposition. The kernel is compiled with numba: for each centroid it collects weighted distances into each neighbour subtree, pruning as soon as all 7 distances exceed their targets (weights are positive), counts pairs `d1 + d2 == target` across different subtrees with per-target counter arrays reset through a touched list, then recurses into the components left after removing the centroid. It runs in about 23 s and gives:

```
R = [2260927968, 1210074967, 1793333193, 1092926128, 2329056375, 2416714714, 2333049398]
```

Then

```
lam = SHA256(b"irminsul" || u64le(gamma) || u64le(U) || u64le(R_0..R_6))
    = 10ed3433528945b4a89ec2ff9858bc462a2083b27ea40a29f1010bacce16669f
```

and `SHA256(b"beta" + lam)` equals the 32-byte `beta` field of `archon_params.bin`, which confirms the walk, the reduction, the spanning tree and all seven path-sum counts at once.

### The archon parameters, cores and the flag

`archon_params.bin` (`ARCN`, 561 bytes, version 4, tier 1) holds `u128be n`, `u128be A`, `beta`, `alpha`, `SHA256(b"alpha" + bytes([alpha]))`, eight header bytes `[k, nvars, 12, 32, 20, 16, minus, m] = [4, 64, 12, 32, 20, 16, 2, 14]`, `u16le poly = 0x11d`, the 56-byte `tprime`, `SHA256(tprime)`, four 32-byte core hashes, `whip_cnt = 0`, `core_cnt = 0` and a crc32.

**Gate pair.** `P(x) = x^2 + a*x + b` must have two distinct integer roots and `P(P(x)) = 0` must have four. Every valid pair is `(-(r1+r2), r1*r2)` with `r1 = (p1^2 - u^2)/4`, `r2 = (p2^2 - u^2)/4`, `u = 4m`, `p1 = 2(c+d)`, `p2 = 2(d-c)` for a divisor pair `c < d` of `m`. Starting from `rho = u64le(lam[:8]) mod 2^32`, `m` steps by `2^32` until a divisor pair works; the instance uses that `m`'s valid pair with smallest `abs(a) + abs(b)`, ties by smallest `a`. This gives

```
a0 = 4428384653558662654
b0 = 4902647659968469160964694085537805825
```

**Roots.** `n = p*q` with `p, q` 512-bit primes both `3 mod 4` and `abs(p - q) < 2^256`. Fermat's method finds the factors in 0 steps (`a = ceil(sqrt(n))` already makes `a^2 - n` a perfect square): `p` is 511 bits, `q` 512 bits, `abs(p - q)` is 249 bits. Since both primes are `3 mod 4`, `rp = A^((p+1)/4) mod p` and `rq = A^((q+1)/4) mod q` are square roots of `A`, and the four CRT combinations `(±rp, ±rq)` give the four sorted roots `r1 < r2 < r3 < r4` of `A mod n`.

**Whip matrix.** `V` is 56×56 over `GF(2^8)` (polynomial `0x11D`) from

```
V = SHAKE256(b"whip" || dec(a0) || "\0" || dec(b0) || "\0" || u8(cnt), 3136)
```

`cnt = 0` is already invertible (`whip_cnt = 0`). Since `tprime = V · f_minus`, `f_minus = V^-1 · tprime`, a vector of 56 bytes. It splits into 4 members of 14 values: for member `i`, the 12 values `u_j^2 ^ u_j` with `u_j = row_j(E) · c_i`, followed by two linear values `row14 · c_i` and `row15 · c_i`.

**Cores.** For member `i = 1..4`:

```
ring    = b"ring" || lam || bytes([alpha]) || u128be(r1..r4)
sigma_i = SHAKE256(ring || b"member" || u8(i), 32)
E       = 12x12 over GF(2^8) from SHAKE256(sigma_i || b"coreeta" || u8(core_cnt), 144)
comb    = SHAKE256(sigma_i || b"corecomb", 48)
```

`core_cnt = 0` gives a full-rank `E`; `comb` gives four 12-byte vectors whose products with `E` are rows 12..15, of which rows 14 and 15 are kept. Each of the 12 values `f_j` is solved as `u^2 + u = f_j` in `GF(2^8)`: the map has kernel `{0, 1}`, so there are two roots per equation and `2^12 = 4096` candidate vectors `u`. For each candidate `c = E^-1 · u`, check the two linear rows and `SHA256(b"core" + bytes([i]) + c) == core_hash_i`. Exactly one candidate per member passes:

```
c1 = b4841bb3d303a91677b6263e
c2 = cc6fae8534b85cad5fd0ad3d
c3 = 16ce75be29c08a97b844cf30
c4 = e8a3dd637e7d174ee77d05a6
```

Rebuilding `f_minus` from these cores and multiplying by `V` reproduces `tprime` exactly, and `SHA256(tprime) == tph`. Finally

```
mat = b"irminsul-final" || dec(a0) || "\0" || dec(b0) || "\0" ||
      u128be(n) || u128be(A) || u128be(r1..r4) || c1 || c2 || c3 || c4
flag = "idk{" + SHA256(mat).hexdigest()[:32] + "}"
```

`SHA256(mat) = c4e29708f2a96c30901efbe08dfdf5db59c71adb0d10a4c8e6c614e6b74adcd5`, so the flag is `idk{c4e29708f2a96c30901efbe08dfdf5db}`.

![Qidong Yuanshen: leyline map to lam, gate pair, roots, whip, cores and flag](assets/05-archon.png)

### Verifying without Sage

`chall.sage` cannot be run here (no Sage) and it expects `archon_params.bin` in the handout directory, which is not shipped; that blob only exists after decrypting the dump. So the checker's assertions were re-implemented in plain Python (`solve/qidong-yuanshen/solve.py`). Every value that can be tested against a hash stored in the blob matches:

```
page 0 header crc32, IRML crc32, ARCN crc32
SHA256(b"beta" || lam) == beta
SHA256(b"alpha" || alpha) == alphah   and   alpha == digit sum(bob) mod 2
SHA256(tprime) == tph   and   V * f_minus == tprime   (f_minus rebuilt from the recovered cores)
SHA256(b"core" || u8(i) || c_i) == core_hash_i   for i = 1..4
r^2 == A mod n for all four roots, p*q == n, p, q == 3 mod 4
```

The full solver run (one command, about 61 s, including the numba centroid decomposition) is:

![terminal: the complete solver run ending in the flag](assets/04-solve.png)

### Solver and verification

I wrote `solve/qidong-yuanshen/solve.py` to repeat the solve (needs `numpy`, `numba`, `zstandard`): it `python solve.py <handout_dir>` reads the zst dump, walks all five roots, picks the spanning-tree payload, counts `R_0..R_6`, derives `lam`, the gate pair, the roots, the cores and the flag. My working notes are in `notes.md`.

## Why it worked

- The first page of the dump is a self-describing format hint; reading it before writing any parsing code turned a 67 MB blob into a clear pipeline: frames, page tables, walk, keystream, zstd, `IRML` + `ARCN`.
- Decoys are cheap when the key is the walk itself: the same 12,775 ordinals exist under a second tag bit (root 15383), and two small complete instances (15415, 15918) decrypt and parse perfectly but fail the spanning-tree invariant after duplicate-edge reduction.
- The tag bit is part of `e_k`, so using the "wrong" tree of leaves does not just relabel chunks, it changes the SHAKE256 keystream completely; only the tree whose leaves decode to a spanning tree gives a zstd frame.
- Duplicate-edge XOR reduction on 10.67M records is easy with numpy: sort by the packed unordered pair key, then `bitwise_xor.reduceat` per weight column. The reduced graph is a tree with 2,000,000 nodes and diameter 66.
- Counting pairs with a fixed path sum on a 2M-node tree needs centroid decomposition; doing it in Python is too slow (the distance-limited ball is huge), so the kernel was compiled with numba and prunes subtrees as soon as all 7 distances exceed their targets. 23 s.
- `lam` pins the whole tree computation through `beta`, and the cores are pinned by `core_hash_i`; `V · f_minus == tprime` plus `tph` closes the loop. Re-implementing `chall.sage`'s checks in Python was enough to be confident in the flag even without Sage or `archon_params.bin`.
- Fermat with `a = ceil(sqrt(n))` factored `n` in zero steps because `abs(p - q) < 2^256`; both primes are `3 mod 4`, which makes the four square roots of `A` immediate via CRT.
- For `u^2 + u = f` in `GF(2^8)` the kernel is `{0, 1}`, so each of the 12 equations has exactly two roots; `2^12` candidates per member is small enough to brute force, and the two extra linear rows plus the core hash leave exactly one.

## Flag

```
idk{c4e29708f2a96c30901efbe08dfdf5db}
```
