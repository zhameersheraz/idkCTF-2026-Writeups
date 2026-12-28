# Hash Puzzles 11

**Category:** Hash-Puzzles
**Author or team:** zham (0xZen)
**Tools:** Python 3, CyberChef

## Challenge

> Hash Puzzles 11: Sixteen Lanes
>
> Eight wasn't enough.
>
> Sixteen independent hash domains. Ninety-six bits. One exact target.
>
> Your objective is to construct a 16-element solution satisfying a 96-bit XOR equation. Every element must originate from a different input domain. You may select only one integer from each domain.

There are 16 lanes, numbered 0 through 15:

```
H(i, n) = SHA256(b"HP11|lane|" + bytes([i]) + BE32(n))[:12]
```

The lane index is one raw byte, the nonce is four unsigned big-endian bytes, and `[:12]` keeps the first twelve digest bytes as a 96-bit big-endian integer. The objective is

```
H(0,n0) XOR H(1,n1) XOR ... XOR H(15,n15) == 817e51a589d2db3b84a483da
```

Every nonce must satisfy `0 <= n < 1048576`, all sixteen must be distinct, the operation is bitwise XOR, and the submission is sixteen comma-separated nonces in lane order, each exactly five lowercase hex characters, no spaces.

Hash puzzles, 900 points, 93 solves, author Zemi. Dialog only, two screenshots (352x902 and 335x902).

![the Hash Puzzles 11 dialog, part 1: the hash function and the objective](assets/01-challenge.png)

![the Hash Puzzles 11 dialog, part 2: the target, range, submission format, restrictions](assets/02-dialog-rules.png)

## What I tried

Read the lane rules and folded the target into lane 0. Four Wagner levels (20 + 20 + 20 + 36 bits) give 17 valid sixteen-tuples.

## Solution

### Verifying the submitted sixteen-tuple

Each lane hashes to a 96-bit value; the XOR of all sixteen equals the target:

| Lane | Nonce | H(i, n) |
|---|---|---|
| 0 | 15473 | `7f0a10ca6bcac6ef4bb45286` |
| 1 | 867870 | `91303a7ff688365ccde0d15c` |
| 2 | 92863 | `90409ec1ffc59ccdea8519b4` |
| 3 | 116670 | `3513ea8f7f896f45e87519b4` |
| 4 | 207348 | `71f6575d69402a2929a7beb1` |
| 5 | 869011 | `6252762aac754fa05897beb1` |
| 6 | 296684 | `fd60369496c7f5eec572a747` |
| 7 | 823107 | `8ee79351c72e4867b442a747` |
| 8 | 1020098 | `66cf4d9cad05b0c9ae9c9906` |
| 9 | 830193 | `9370767dbd707256d36c9906` |
| 10 | 645339 | `67466c1b667746c4b6044e63` |
| 11 | 506919 | `eaa920c585c2645bcbf44e63` |
| 12 | 821594 | `e896bd81fc2752cbcaffa821` |
| 13 | 713102 | `a7566d9ff96316910a9fa821` |
| 14 | 510231 | `3697a1ebf925fe9e1cfb37e1` |
| 15 | 465772 | `ab338d260fa15ac4dc9b37e1` |

The XOR is `817e51a589d2db3b84a483da`, exactly the target. The solution has the Wagner shape: folding the target into lane 0 (XOR the two values), the pairs (0,1), (2,3), ..., (14,15) all cancel their low 20 bits (visible above as shared endings such as `...45286`, `...19b4`, `...beb1`, `...a747`).

### Wagner's generalized birthday attack

Sixteen lanes of `2^20 = 1,048,576` nonces each, 96-bit values. First fold the target into lane 0, replacing `H(0,n)` with `H(0,n) XOR target`; the goal becomes "XOR of all sixteen values is zero". Then merge the lanes pairwise in four rounds:

1. Level 1: 8 pairs match on bits 0..19. Each pair of `2^20` lists gives `2^40 / 2^20 = 2^20` matches, so 8 lists of about `2^20`.
2. Level 2: 4 pairs match on bits 20..39, again keeping about `2^20` candidates per list.
3. Level 3: 2 pairs match on bits 40..59, again about `2^20` per list.
4. Level 4: the last two lists match on bits 60..95. `2^20 x 2^20 / 2^36 = 16` matches are expected, and each survivor has XOR zero on all 96 bits.

![the Wagner merge ladder for sixteen lanes: 20 + 20 + 20 + 36 bits](assets/03-wagner.png)

### The builder run

The builder hashes the 16,777,216 lane values, folds the target into lane 0, and merges with sorted lists. The first version forgot the fold and matched the raw values: it found 15 candidates whose XOR was zero, none of which could pass the target check. After folding the target into lane 0 the same run produced 17 valid, distinct-nonce solutions:

```
level 1 : match 20 bits -> 8 lists, sizes 1050778,1048471,1048558,1048929,1048343,1047705,1048656,1047440 (248.1 s)
level 2 : match 20 bits (shift 20) -> 4 lists, sizes 1051497,1048903,1045253,1045788 (45.4 s)
level 3 : match 20 bits (shift 40) -> 2 lists, sizes 1052412,1043576 (36.6 s)
level 4 : match 36 bits (shift 60) -> 1 lists, sizes 17 (13.3 s)
total   : 343.4 s, 17 valid distinct-nonce solution(s)
flag    : fffef,59d02,9732a,26450,ecb51,04c29,4b127,be2da,e6360,28a32,cd9cd,24482,2e2fc,35fc0,8bf98,06954
```

![terminal: the Wagner builder runs four levels and finds 17 valid sixteen-tuples](assets/04-solver.png)

The printed flag is one valid sixteen-tuple found by our builder, different from the submitted one; the submitted flag is verified by replay below.

### Verification

The verifier parses the sixteen 5-hex nonces, checks range and distinctness, re-hashes each lane and compares the XOR with the target:

![terminal: the verifier replays the submitted sixteen-tuple and matches the target](assets/05-verify.png)

A second implementation, `work/hash-puzzles-11/scr/independent_check.py`, recomputes the same values and checks the XOR against the target:

![terminal: the independent check recomputes all sixteen lanes and matches the target](assets/06-independent-check.png)

CyberChef spot-checks the custom hash: the sixteen 15-byte inputs (HP11 prefix, lane byte, BE32 nonce) are written as hex lines and run through Fork, From Hex and SHA2 (Size 256). The sixteen digests start with the same 24 hex characters as the lane table (`7f0a10ca6bcac6ef4bb45286`, `91303a7ff688365ccde0d15c`, and so on). The XOR and the Wagner search stay in Python; the online tool confirms the lane hash values.

![CyberChef: Fork, From Hex and SHA2-256 on the sixteen lane inputs give digests whose first 24 hex chars are the lane values](assets/07-cyberchef.png)

I wrote `solve/hash-puzzles-11/solve.py` to repeat the solve (attached, flag in `solve/hash-puzzles-11/flag.txt`); by default it runs the folded Wagner search and prints a valid sixteen-tuple; `--verify` and `--verify-file` check a submission against the dialog rules. My working notes are in `notes.md`.

### Solver and verification

The complete submission line to paste into the challenge dialog is:

It satisfies every rule: sixteen comma-separated nonces, five lowercase hex characters each, all below 1,048,576 and distinct, lane order, no spaces, and the XOR of the sixteen 96-bit lane values is `817e51a589d2db3b84a483da`, exactly the target.

## Why it worked

- The target must be folded into one lane before Wagner's attack (XOR it into lane 0). Without the fold the merge finds tuples whose XOR is zero, not tuples whose XOR is the target: the first run produced 15 such candidates and 0 valid solutions.
- Sixteen lanes of 96 bits fall to the generalized birthday attack: four merge levels of 20, 20, 20 and 36 bits keep lists at about `2^20` and end with about 16 expected matches.
- The submitted flag's hex values show the merge tree directly: with the target folded into lane 0, the eight lane pairs cancel the low 20 bits, groups of four cancel the next 20, and so on.
- The full build is 16.7 million lane hashes plus a few million list merges, about 6 minutes in Python.
- The answer is the sixteen comma-separated 5-hex nonces, not an `idk{...}` flag.

## Flag

```
03c71,d3e1e,16abf,1c7be,329f4,d4293,486ec,c8f43,f90c2,caaf1,9d8db,7bc27,c895a,ae18e,7c917,71b6c
```
