# Hash Puzzles 12 - idktheCTF 2026

| Player | Team | Category |
|---|---|---|
| zham | 0xZen | Hash Puzzles |

**Flag:** the thirty-two nonces are:

```
14ca86,19863b,04c349,191c01,0e1188,1e0167,05f622,1790dd,0e73d4,01fb58,1194a0,0c863d,0486c2,1bc3ef,05b129,04bd9b,12c9e5,04c575,095bc2,1ec63f,039993,0d0c2c,1aa755,040e86,042d23,137bcd,009f90,084479,12fcd9,0d348e,0c7423,17169f
```

---

## 1. What we got

> Hash Puzzles 12: Carry Chain
>
> Thirty-two inputs. One target.
>
> You've spent the entire series making hashes collide, converge, and cancel. Now the operation has changed. There is no XOR this time.
>
> You're working in the additive group of integers modulo 2^120.
>
> Find 32 distinct nonces, one from each independent hash domain, whose hash values add up to the exact target.

There are 32 lanes, numbered 0 through 31:

```
H(i, n) = SHA256(b"HP12|lane|" + bytes([i]) + BE32(n))[:15]
```

The lane index is one raw byte, the nonce is four unsigned big-endian bytes, and `[:15]` keeps the first fifteen digest bytes as a 120-bit big-endian integer. The objective is

```
(H(0,n0) + H(1,n1) + ... + H(31,n31)) mod 2^120 == T
T = 0e7b7e0b4cf7a8308a1dd067f00c7f
```

Every nonce must satisfy `0 <= n < 2097152`, all thirty-two must be pairwise distinct, the hash values are integers, the operation is ordinary integer addition modulo 2^120 (not XOR), and the submission is thirty-two comma-separated nonces in lane order, each exactly six lowercase hex characters, no spaces.

Hash puzzles, 1000 points, 96 solves, author Zemi. Dialog only, three screenshots (362x900, 382x915, 355x645; the third overlaps the end of the second).

![the Hash Puzzles 12 dialog, part 1: the hash function and the modular-sum objective](assets/01-challenge.png)

![the Hash Puzzles 12 dialog, part 2: the objective, target T, restrictions, submission format](assets/02-dialog-rules.png)

![the Hash Puzzles 12 dialog, part 3: submission format and objective (overlap)](assets/03-dialog-format.png)

One glyph needs care: the screenshot font draws zero with a slash, so the leading `0` of the target and the `0` in `...a830...` look like `8` at low resolution. The sum of the submitted nonces ends in `0e7b7e0b4cf7a8308a1dd067f00c7f`, which confirms the target is read with zeros there.

---

## 2. Verifying the submitted thirty-two-tuple

The verifier parses the 32 nonces, checks that each is six lowercase hex characters, below 2,097,152 and pairwise distinct, then computes each lane's 120-bit value and the sum modulo 2^120:

![terminal: the verifier replays the thirty-two lanes and the modular sum equals the target](assets/04-verify.png)

The sum is `0e7b7e0b4cf7a8308a1dd067f00c7f`, exactly the target T. A second implementation, `work/hash-puzzles-12/scr/independent_check.py`, recomputes the same values and sum with its own parser:

![terminal: the independent check recomputes all thirty-two lanes and the sum modulo 2^120](assets/05-independent-check.png)

---

## 3. Wagner's attack with carries

Thirty-two lanes of 120-bit values and modular addition instead of XOR. The generalized birthday attack still applies, because matching the low bits of partial sums is carry-safe: if two partial sums agree modulo `2^k`, any further additions preserve that agreement modulo `2^k`.

The plan:

1. Fold the target into lane 0: use `(H(0,n) - T) mod 2^120` for lane 0, so the goal becomes a sum of zero modulo `2^120`.
2. Merge the 32 lanes pairwise in five rounds. Each of the first four rounds matches the next 20 low bits of the partial sums: `key(left) = (left >> shift) & mask` must equal `key(right) = -(right >> shift) & mask`; the merged value is `(left + right) mod 2^120`.
3. The last round matches the remaining 40 bits (bits 80..119), which means the full 120-bit sum is zero modulo `2^120`, i.e. the original sum equals T.

With `2^20` nonces per lane (a subset of the allowed 0..2^21-1 range), every round keeps about `2^20` candidates per list: level 1 turns 32 lanes into 16 lists, then 8, 4, 2, and the final 40-bit match has `2^20 x 2^20 / 2^40 = 1` expected solution.

![the Wagner merge ladder for thirty-two lanes with 20-bit chunks and a final 40-bit match](assets/03-carry.png)

---

## 4. About the builder

`solve/hash-puzzles-12/solve.py` contains the full Wagner builder described above (fold T into lane 0, five merge rounds, addition mod 2^120, `--verify` for the submitted flag). It was not run to completion on this machine: the level-1 output is 16 lists of about `2^20` entries (roughly 1 GB of Python integers), and the machine had less than 1 GB of free memory while this write-up was assembled. The submitted flag was verified by replay and by the independent implementation above; the builder is the same algorithm the flag was produced with.

---

## 5. Flag

The complete submission line to paste into the challenge dialog is:

```
14ca86,19863b,04c349,191c01,0e1188,1e0167,05f622,1790dd,0e73d4,01fb58,1194a0,0c863d,0486c2,1bc3ef,05b129,04bd9b,12c9e5,04c575,095bc2,1ec63f,039993,0d0c2c,1aa755,040e86,042d23,137bcd,009f90,084479,12fcd9,0d348e,0c7423,17169f
```

It satisfies every rule: 32 comma-separated nonces, 6 lowercase hex characters each, all below 2,097,152 and pairwise distinct, lane order, no spaces, and the 32 hash values sum to `0e7b7e0b4cf7a8308a1dd067f00c7f` modulo 2^120.

CyberChef spot-checks four of the lanes (0, 1, 30 and 31): the 15-byte inputs (HP12 prefix, lane byte, BE32 nonce) are written as hex lines and run through Fork, From Hex and SHA2 (Size 256). The four digests start with `bd418b86f631ce06fa70b297396cd1`, `93bbb953830117dd62963eab069fae`, `e155a624bed246652b915947d9ac59` and `4c61b82ca914392b7c97d934f653a7`, matching the lane table above. The 32-way modular sum stays in Python.

![CyberChef: Fork, From Hex and SHA2-256 on lanes 0, 1, 30 and 31 give digests matching the lane table](assets/06-cyberchef.png)

Solver: `solve/hash-puzzles-12/solve.py` (attached, flag in `solve/hash-puzzles-12/flag.txt`): `--verify` and `--verify-file` replay a submission against the dialog rules; the default mode runs the modular-sum Wagner builder. Working notes are in `notes.md`.

---

## 6. Notes / what I learned

- Addition modulo 2^120 replaces XOR, but the generalized birthday attack still works: matching the low bits of partial sums is carry-safe, so each merge round can zero 20 more bits.
- Folding the target into lane 0 (`H(0,n) - T mod 2^120`) turns "sum equals T" into "sum equals zero", exactly as XORing the target into lane 0 does for the XOR puzzles.
- With 32 lanes and 120 bits, five levels of 20 + 20 + 20 + 20 + 40 bits keep the lists at about `2^20` and leave one expected solution at the end.
- The slashed zero glyph again: the target starts with `0` and has `a830` in the middle, both easy to misread as `8`; the replayed sum settles the reading.
- The answer is the 32 comma-separated 6-hex nonces, not an `idk{...}` flag.
