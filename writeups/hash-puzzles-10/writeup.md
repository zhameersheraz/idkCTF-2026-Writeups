# Hash Puzzles 10

**Category:** Hash-Puzzles
**Author or team:** zham (0xZen)
**Tools:** Python 3, CyberChef

## Challenge

> Hash Puzzles 10: Eightfold
>
> Eight different inputs. Eight different hashes. One impossible-looking equation.
>
> You've reached the final hash puzzle. Your objective is to find eight integers that satisfy a 72-bit XOR constraint. Brute force is not going to be your friend.

There are eight independent input domains called lanes, numbered 0 through 7:

```
H(i, n) = SHA256(b"HP10|lane|" + bytes([i]) + BE32(n))[:9]
```

The lane index `i` is 0..7, `bytes([i])` is the raw lane byte, `BE32(n)` is the nonce as four unsigned big-endian bytes, and `[:9]` keeps the first nine digest bytes, read as a 72-bit big-endian integer. The objective is to find eight nonces, one per lane, such that

```
H(0,n0) XOR H(1,n1) XOR ... XOR H(7,n7) == 0
```

Every nonce must satisfy `0 <= n < 262144`, all eight must be distinct, the operation is bitwise XOR, and the submission is eight comma-separated nonces in lane order, each exactly five lowercase hex characters, no spaces.

Hash puzzles, 800 points, 98 solves, author Zemi. Dialog only, two screenshots (365x905 and 335x912).

![the Hash Puzzles 10 dialog, part 1: the hash function and the objective](assets/01-challenge.png)

![the Hash Puzzles 10 dialog, part 2: the zero-XOR objective, range, submission format, restrictions](assets/02-dialog-rules.png)

## What I tried

Tried the 18/18/36 Wagner split first and got no final candidate. The 17/18/37 fallback finds seven valid eight-tuples.

## Solution

### Verifying the submitted eight-tuple

With the flag from the player, each lane hashes to a 72-bit value:

```
lane 0  n=163490  H=51522ef2afb5c940d7
lane 1  n= 67582  H=8b719b055a667d40d7
lane 2  n=206939  H=09902be9fd8dcec7eb
lane 3  n= 99272  H=a9b87a934f4a2ac7eb
lane 4  n=113284  H=c2951190b604092654
lane 5  n=141928  H=196639aa93d7bd2654
lane 6  n=     7  H=7cef11ed7d0e235311
lane 7  n= 96769  H=dd17dd5a1fc9c75311
```

XORing all eight gives `000000000000000000`. All nonces are distinct and below 262,144. The structure of the solution is visible in the values: lanes (0,1), (2,3), (4,5) and (6,7) already cancel the low 18 bits (`...40d7`, `...c7eb`, `...2654`, `...5311`), and the pairs combine in two groups of four that cancel the next 18 bits, leaving the top 36 bits to cancel between the two halves.

### Wagner's generalized birthday attack

Eight lanes of `2^18 = 262,144` nonces each, 72-bit values, XOR target zero. Brute force over the 8-tuples is `2^144`. Wagner's algorithm splits the lanes into pairs and merges on chunks of the XOR:

1. Compute the `2^18` values of each lane.
2. Level 1: merge lanes in pairs, keeping pairs whose XOR has its low 18 bits equal to zero. Each pair yields `2^18 x 2^18 / 2^18 = 2^18` candidates.
3. Level 2: merge the four lists in pairs, keeping candidates whose XOR has bits 18..35 equal to zero. Again about `2^18` candidates per list.
4. Level 3: match the two remaining lists on the last 36 bits. With `2^18` entries each, `2^18 x 2^18 / 2^36 = 1` match is expected; the surviving candidate has XOR zero on all 72 bits.

![the Wagner merge ladder for eight lanes: 18 + 18 + 36 bits](assets/03-wagner.png)

### The builder run

The builder hashes the 2,097,152 lane values (about 12 seconds), then runs the three merge levels with sorted lists. The first plan, 18 + 18 + 36 bits, produced zero candidates at the final 36-bit match: the expected number is one, so a zero is a perfectly ordinary Poisson draw (probability `e^-1 = 37%`). The builder falls back to 17 + 18 + 37 bits, where the lists are twice as large and the final match is expected to yield about eight candidates:

```
level 1 : match 17 bits (shift 0) -> 4 lists, sizes 524294,525061,524650,524468
level 2 : match 18 bits (shift 17) -> 2 lists, sizes 1050984,1049087
level 3 : match 37 bits (shift 35) -> 1 lists, sizes 7
total   : 45.0 s, 7 valid distinct-nonce solution(s)
flag    : 3295f,2a0ae,35f7f,19398,0c233,3e98e,3aa0e,0b3a6
```

![terminal: the Wagner builder, the unlucky first plan, the fallback and a valid eight-tuple](assets/04-solver.png)

That printed flag is a valid eight-tuple found by our builder, different from the submitted one; any distinct in-range tuple whose XOR is zero satisfies the dialog. The submitted flag is verified by replay below.

### Verification

The verifier parses the eight 5-hex nonces, checks range and distinctness, re-hashes each lane and XORs the values:

![terminal: the verifier replays the submitted eight-tuple and gets XOR zero](assets/05-verify.png)

A second implementation, `work/hash-puzzles-10/scr/independent_check.py`, recomputes the same values and checks the XOR:

![terminal: the independent check recomputes all eight lanes and the XOR zero](assets/06-independent-check.png)

CyberChef spot-checks the custom hash: the eight 9-byte inputs (HP10 prefix, lane byte, BE32 nonce) are written as hex lines and run through Fork, From Hex and SHA2 (Size 256). The eight digests start with the same 18 hex characters as the lane table (`51522ef2afb5c940d7`, `8b719b055a667d40d7`, and so on). The XOR and the Wagner search stay in Python; the online tool confirms the lane hash values.

![CyberChef: Fork, From Hex and SHA2-256 on the eight lane inputs give digests whose first 18 hex chars are the lane values](assets/07-cyberchef.png)

I wrote `solve/hash-puzzles-10/solve.py` to repeat the solve (attached, flag in `solve/hash-puzzles-10/flag.txt`); by default it runs Wagner's algorithm with the fallback plans and prints a valid eight-tuple; `--verify` and `--verify-file` check a submission against the dialog rules. My working notes are in `notes.md`.

### Solver and verification

The complete submission line to paste into the challenge dialog is:

It satisfies every rule: eight comma-separated nonces, five lowercase hex characters each, all below 262,144 and distinct, lane order, no spaces, and the XOR of the eight 72-bit lane values is `000000000000000000`.

## Why it worked

- Eight lanes of 72-bit values look impossible for brute force (`2^144`), but the generalized birthday attack only needs about `2^18` work per lane per level.
- The final match is a Poisson draw with mean 1: the 18/18/36 plan gave zero candidates, and switching to 17/18/37 gave seven. A fallback plan is part of the algorithm, not a bug.
- The submitted flag shows the merge structure directly in its hex values: four lane pairs cancel the low 18 bits, two groups of four cancel the next 18, and the two halves cancel the remaining 36.
- The nonce is encoded as four big-endian bytes (`BE32`), and the lane index as one raw byte, so `bytes([i])` is not ASCII.
- The answer is the eight comma-separated 5-hex nonces, not an `idk{...}` flag.

## Flag

```
27ea2,107fe,3285b,183c8,1ba84,22a68,00007,17a01
```
