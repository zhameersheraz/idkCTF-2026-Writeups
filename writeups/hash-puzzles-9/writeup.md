# Hash Puzzles 9 - idktheCTF 2026

| Player | Team  | Category     |
| ------ | ----- | ------------ |
| zham   | 0xZen | Hash Puzzles |

**Flag:** the 280-character submission line is:

```
0005e4e9,000cb177;000a8a37,00064c53;000b8d19,00056e4e;000ff780,0003b926;0005bccb,0007d770;000f6398,0006e85f;0007d065,0007d2b1;000d3f62,001dff5b;000a87fb,000ef269;00025254,00058c20;00039a4c,000bdbcf;0007e19b,0004b485;000ef2e6,0002a4bf;000697a4,0020d309;0008cada,00295994|63b252842a
```

---

## 1. What we got

> Hash construction
>
> The internal state is exactly 40 bits, represented as five raw bytes.
>
> The compression function is given below. The state is a five-byte chaining state, the nonce is an unsigned 32-bit integer, BE32(nonce) encodes the nonce as exactly four big-endian bytes, the double bar means byte concatenation and [:5] takes the first five raw digest bytes. This is a deliberately truncated construction, not full SHA-256.
>
> There are 16 different starting states, numbered 0 through 15. Each state is generated from the HP9 prefix and the index byte.
>
> The diamond is a binary collision tree with four levels. At every merge you are given two existing states, L and R, and you must find two unsigned 32-bit integers a and b such that F(L, a) == F(R, b). The matching state becomes a node in the next level.
>
> Level 0 merges the 16 initial states into eight: pair 0 is states 0 and 1, pair 1 is states 2 and 3, and so on through states 14 and 15. Level 1 merges the eight resulting states into four, level 2 merges the four into two, level 3 merges the final two into one. In total you must construct exactly 15 valid collision pairs.

The two formulas, verbatim from the dialog:

```
F(state, nonce) = SHA256(state || BE32(nonce))[:5]
H[i]           = SHA256(b"HP9|prefix|" + bytes([i]))[:5]      i = 0..15
```

The submission line and its rules:

```
a0,b0;a1,b1;...;a14,b14|root
```

Each nonce is exactly eight lowercase hex characters, pairs are separated by semicolons, the root is exactly ten lowercase hex characters, pairs are listed in processing order (eight from level 0, four from level 1, two from level 2, one from level 3), the root must equal the final five-byte state of the diamond, and no spaces, prefixes or extra text are allowed.

Hash puzzles, 700 points, 81 solves, author Zemi. It is the same series as Hash Puzzles 1, 2 and 8: no handout files, the dialog is the whole challenge. It arrived as two overlapping screenshots (341x896 and 347x902).

![the Hash Puzzles 9 dialog, part 1: hash construction, initial states, the diamond, level 0](assets/01-challenge.png)

![the Hash Puzzles 9 dialog, part 2: levels 0..3, submission format, rules, objective](assets/02-dialog-rules.png)

---

## 2. Reading the rules, and the one character that matters

The spec is small and complete:

- the state is 40 bits (5 raw bytes), and F hashes 9 bytes (5 state bytes plus 4 big-endian nonce bytes), keeping the first 5 digest bytes;
- the 16 leaves are the SHA-256 of the HP9 prefix followed by one index byte, truncated to 5 bytes;
- 15 merges: 8 at level 0 (leaves 0+1, 2+3, ..., 14+15), 4 at level 1, 2 at level 2, 1 at level 3;
- the submission is the 15 nonce pairs in processing order, then a pipe, then the 10-hex root.

The one character to zoom on is the trailing pipe of the prefix. The prefix is not `HP9` followed by a pipe and `prefix`; it is `HP9`, a pipe, `prefix`, and a second pipe before the closing quote:

```
b"HP9|prefix|" + bytes([i])
```

At 3x zoom the closing bar is easy to read as the quote; at 10x it is clearly a pipe. A first replay with the shorter prefix failed at merge 0 (the left side gave 6982... from a different leaf, the right side 6ed6...), which is how the missing pipe was caught. With the trailing pipe, leaf 0 is `096a4a80cd` and leaf 1 is `5c15ec2c6c`, and merge 0 gives `6982069e01` on both sides.

The dialog's example values and the exact byte layout of one compression:

```
state (5 bytes) || BE32(nonce)  =  9 bytes fed to SHA-256, keep the first 5 digest bytes
leaf i = SHA256(b"HP9|prefix|" + bytes([i]))[:5]
```

---

## 3. Why every merge is a birthday collision

A merge asks for two 32-bit nonces a and b with F(L, a) == F(R, b). The output is 40 bits, so there are only `2^40 = 1,099,511,627,776` possible states, and both nonces are free. This is a birthday problem, not a preimage search: build a table of `F(L, a)` for `a = 0..2^20-1` (1,048,576 entries), then scan `b = 0, 1, 2, ...`. Each right hash lands in the table with probability `2^20 / 2^40 = 2^-20`, so a hit arrives after about `2^20` right hashes on average. That is roughly 2.1 million SHA-256 calls per merge and about 31.5 million for the 15 merges.

The one-sided version would be hopeless: a fixed target state needs `2^40` hashes (about 1.1 trillion, days in Python). The 40-bit truncation plus a free nonce on both sides is the whole vulnerability.

The submitted diamond has this shape, with the actual states on every node:

![the submitted diamond: 16 leaves, 8, 4, 2 states and the root 63b252842a](assets/03-diamond.png)

The 15 merges in submission order, with the left and right states, the nonces a and b, the merged state, and how many right hashes the sequential scan needed:

![the 15 merges: left state, a, right state, b, merged state, right hashes scanned](assets/04-merges.png)

Every row reads as `F(left, a) = F(right, b) = merged state`. The first eight rows are level 0 (leaves in pairs), the next four level 1, the next two level 2, and row 14 is the root merge. Notice how the right-hash counts vary: 173,248 for merge 12 up to 2,709,909 for the root merge, which is exactly the geometric spread expected from a mean of `2^20`.

---

## 4. Replaying the submitted diamond

The verifier parses the 280-character line, rebuilds the 16 leaves, replays the 15 merges in order and compares the final state with the submitted root. Format checks come first: exactly 15 pairs, each nonce 8 lowercase hex characters, a pipe, a 10-lowercase-hex root, no spaces.

![terminal: the verifier replays all 15 merges of the submitted flag and matches the root](assets/05-verify.png)

All 15 merges check out, and the computed root `63b252842a` equals the submitted root. The submitted line passes every rule in the dialog.

---

## 5. Rebuilding the diamond from scratch

The builder runs the same deterministic birthday search the submitted flag came from: for each merge, table `F(L, a)` for `a = 0..2^20-1` (dictionary, first `a` wins), then scan `b = 0, 1, 2, ...` until `F(R, b)` is in the table. Because that strategy has no random choices, it reproduces the submitted pairs exactly, which is a strong check that the leaves and the merge order are read correctly.

![terminal: the builder finds the same 15 pairs and the same root in 28,481,377 SHA-256 calls](assets/06-builder.png)

The numbers: 15,728,640 left hashes (15 times `2^20`), 12,752,737 right hashes, 28,481,377 SHA-256 calls in 144.1 seconds of plain Python (about 200,000 hashes per second including the table inserts). The rebuilt 280-character line matches the submitted flag character for character.

---

## 6. Can this be done in CyberChef or another online tool?

The search: no. Each merge needs a million-entry table of 40-bit prefixes and about two million hashes, and there are 15 merges (28.5 million hashes). CyberChef bakes a recipe over one input or a small Fork; it has no loop over a million nonces and no birthday lookup table, and online hash calculators take one input at a time. Building the diamond needs a script (this Python solver took about 2.4 minutes); there is no realistic point-and-click route.

The check: yes. CyberChef is a good independent way to verify one merge by hand. The input for a merge is the 9-byte string (the 5-byte state followed by the 4 big-endian nonce bytes) written as 18 hex characters; From Hex turns it into bytes, SHA2 (Size 256) hashes it, and the first 10 hex characters of the digest are the merged state. For the root merge the two inputs are `bb21a28e730008cada` (state `bb21a28e73` plus `0008cada`) and `cdc9a7c5b300295994` (state `cdc9a7c5b3` plus `00295994`). A Fork splits the two lines, From Hex runs on each branch, and SHA2-256 outputs two digests that both start with `63b252842a`:

![CyberChef: Fork, From Hex and SHA2-256 on the two 9-byte inputs of the root merge give two digests starting 63b252842a](assets/07-cyberchef.png)

The same recipe with any other row of the merge table (concatenate the 5-byte state and the 8-hex nonce, hash, read 10 hex characters) confirms that pair. That is the realistic split: a script for the birthday search, CyberChef for spot checks.

---

## 7. Flag

The complete submission line to paste into the challenge dialog is:

```
0005e4e9,000cb177;000a8a37,00064c53;000b8d19,00056e4e;000ff780,0003b926;0005bccb,0007d770;000f6398,0006e85f;0007d065,0007d2b1;000d3f62,001dff5b;000a87fb,000ef269;00025254,00058c20;00039a4c,000bdbcf;0007e19b,0004b485;000ef2e6,0002a4bf;000697a4,0020d309;0008cada,00295994|63b252842a
```

It satisfies every rule: 15 pairs of 8 lowercase hex nonces separated by semicolons, a pipe, a 10-lowercase-hex root, pairs in processing order (8 + 4 + 2 + 1), the root equals the final state produced by the diamond, and there are no spaces or extra characters.

Four checks agree. The verifier replays the submitted line and reports all 15 merges equal and the root matching. The builder regenerates the exact same 15 pairs and the same 280-character line from the formulas alone. A second, independent replay script, `work/hash-puzzles-9/scr/independent_check.py`, parses the line with its own regex, rebuilds the leaves, prints both sides of every merge and confirms the root:

![terminal: an independent replay prints both F values for every pair and confirms the root](assets/08-independent-check.png)

And CyberChef confirms the root merge from the raw 9-byte inputs. Solver: `solve/hash-puzzles-9/solve.py` (attached, flag in `solve/hash-puzzles-9/flag.txt`): by default it builds the diamond with the 2^20 birthday search and prints the 280-character flag; `--verify` and `--verify-file` replay a submission against every rule. Working notes are in `notes.md`.

---


## 8. Notes / what I learned

- The trailing pipe in the HP9 prefix is part of the formula. A first replay with the shorter prefix failed at merge 0, and the 10x zoom showed the second bar before the quote. Formula lines deserve a high zoom.
- A 40-bit state makes each merge a birthday collision: `2^20` left hashes into a table and about `2^20` right hashes to hit it, instead of `2^40` for a one-sided preimage search.
- The submitted flag and the builder use the same deterministic strategy (left table `a = 0..2^20-1` with first-wins, right scan from 0), so rebuilding reproduces the exact same 15 pairs and root. That is a much stronger check than "some valid diamond".
- Right-hash counts per merge follow a geometric distribution with mean `2^20`: the shortest here was 173,248, the longest 2,709,909 (root merge). 15 merges came to 12,752,737 right hashes against 15,728,640 left hashes.
- The whole build is 28.5 million SHA-256 calls, about 2.4 minutes in plain Python. The search needs a script; CyberChef can only verify individual merges by hand.
- The answer is the 280-character line, not an `idk{...}` flag.

