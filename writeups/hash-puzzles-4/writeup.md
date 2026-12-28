# Hash Puzzles 4

**Category:** Hash-Puzzles
**Author or team:** zham (0xZen)
**Tools:** Python 3, CyberChef

## Challenge

> Nine leaves. One root. The order matters.
>
> You're given nine pieces of data and the SHA-256 Merkle root produced from a secret ordering of those pieces. Reconstruct the original ordering.

The nine leaves, with their indices:

```
0: ember    1: cobalt   2: delta    3: quartz   4: orbit
5: willow   6: raven    7: atlas    8: pixel
```

The hashing rules from the dialog:

```
leaf hash     = SHA256(0x00 || leaf_text_ascii)
internal node = SHA256(0x01 || left_hash || right_hash)
odd level     = duplicate the final node at that level
stop when exactly one hash remains
```

The double bar is byte concatenation, internal hashes are raw 32-byte digests (not hex strings), and the target Merkle root is:

```
5c89132ff29b84f2fe5dee6ee6a5c37398b8795e77ed89d0319833640c5c8526
```

Hash puzzles, 400 points, 101 solves, author Zemi. Dialog only, one 352x912 screenshot.

![the Hash Puzzles 4 challenge dialog](assets/01-challenge.png)

One glyph needs care: the screenshot font draws zero with a slash, so the `0` in `...77ed89d0319833640c5c8526` looks like an `8` at low resolution. Reading the target at 8x and 12x, and checking against the recovered ordering, confirms it is `0` (the computed root for the submitted order ends `...77ed89d0319833640c5c8526`).

## What I tried

Read the Merkle rules and tried the natural leaf order. Trying all 9! orderings finds exactly one that matches the root.

## Solution

### Reading the rules

- leaves are hashed as SHA256 of the byte 0x00 followed by the leaf's ASCII bytes; internal nodes as SHA256 of the byte 0x01 followed by the left and right 32-byte hashes;
- when a level has an odd number of nodes, the final node is duplicated at that level, so nine leaves build a 9 -> 5 -> 3 -> 2 -> 1 tree (11 internal hashes);
- the submission is the nine leaf indices in the secret order, comma separated, each index exactly once.

The example `0,1,2,3,4,5,6,7,8` is not the solution.

### The recovered tree

The accepted ordering is `7,2,8,0,5,1,6,3,4`, which is atlas, delta, pixel, ember, willow, cobalt, raven, quartz, orbit. The tree it builds, with the first 8 hex characters of every node:

![the recovered Merkle tree: 9 leaves, 5, 3, 2 nodes and the root matching the target](assets/02-merkle.png)

The three duplicated nodes are visible: `orbit` is duplicated at the leaf level (node `547c0843`), then `547c0843` is duplicated (node `86f08474`), then `86f08474` is duplicated (node `bf8463b4`), after which the two level-3 nodes hash to the target root.

### The search

There are only `9! = 362,880` orderings. The builder walks all of them, computes the 11 hashes of each tree (leaf hashes are precomputed once) and keeps every ordering whose root equals the target. That is 3,991,680 SHA-256 calls, 21.9 seconds in plain Python, and exactly one ordering matches:

```
search  : 362,880 orderings x 11 hashes = 3,991,680 SHA-256 calls in 21.9 s
matches : 1 ordering(s) give the target root
names   : atlas, delta, pixel, ember, willow, cobalt, raven, quartz, orbit
flag    : 7,2,8,0,5,1,6,3,4
```

![terminal: all 9! orderings are tried and exactly one gives the target root](assets/03-solver.png)

### Verification

The verifier parses the nine indices, checks that they are a permutation of 0..8, rebuilds the tree with the odd-level duplication rule and compares the root with the target:

![terminal: the verifier rebuilds the tree for the submitted order and matches the target root](assets/04-verify.png)

A second implementation, `work/hash-puzzles-4/scr/independent_check.py`, prints every tree level (including which levels duplicate their last node) and confirms the same root:

![terminal: the independent check prints all five tree levels and matches the target root](assets/05-independent-check.png)

CyberChef can check the tree arithmetic directly too: the first input line is `00` followed by the ASCII of atlas, which hashes to the leaf value `61a29a2b...`; the second line is `01` followed by the two level-3 node hashes, which hashes to the target root `5c89132f...`. Fork, From Hex and SHA2 (Size 256) reproduce both without any Python. Trying all 362,880 trees is out of reach for the tool; this confirms the last two hash steps of the recovered order.

![CyberChef: Fork, From Hex and SHA2-256 on the 0x00-prefixed leaf input and the 0x01-prefixed root input give the leaf hash and the target root](assets/06-cyberchef.png)

I wrote `solve/hash-puzzles-4/solve.py` to repeat the solve (attached, flag in `solve/hash-puzzles-4/flag.txt`); by default it tries all 9! orderings and prints the unique match; `--verify` and `--verify-file` check an ordering against the target root. My working notes are in `notes.md`.

### Solver and verification

The complete submission line to paste into the challenge dialog is:

It satisfies every rule: nine leaf indices, each of 0..8 exactly once, and the Merkle tree built with the leaf rule (0x00 prefix), the internal rule (0x01 prefix) and the odd-level duplication rule produces the target root `5c89132ff29b84f2fe5dee6ee6a5c37398b8795e77ed89d0319833640c5c8526`. It is the only one of the 362,880 orderings that does.

## Why it worked

- 9! is only 362,880, so brute force over the orderings is cheaper than writing a clever tree search: 3,991,680 hashes, about 22 seconds.
- The odd-level rule is what makes 9 leaves work: 9 -> 5 (last leaf duplicated), 5 -> 3 (last node duplicated), 3 -> 2 (last node duplicated), 2 -> 1.
- Leaf and internal hashes use different domain bytes (0x00 and 0x01), and internal nodes are raw 32-byte digests, not hex text.
- The slashed zero in the screenshot font can be mistaken for an 8. The computed root for the recovered order is `...77ed89d0319833640c5c8526`, and it is the only ordering of the 362,880 whose root equals the dialog target.
- The answer is the comma-separated index order, not an `idk{...}` flag.

## Flag

```
7,2,8,0,5,1,6,3,4
```
