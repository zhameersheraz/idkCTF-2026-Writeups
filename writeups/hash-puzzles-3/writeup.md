# Hash Puzzles 3

**Category:** Hash-Puzzles
**Author or team:** zham (0xZen)
**Tools:** Python 3, CyberChef

## Challenge

> Two was easy. How about three?
>
> Find three distinct ASCII strings whose SHA-256 hashes share the exact same first 7 hexadecimal characters (28 bits).
>
> Each string must have a specific prefix: red, blue and green, followed by an underscore and the nonce. Each nonce must be a decimal integer between 0 and 9999999, inclusive, without leading zeroes.
>
> Hash each individual string separately and do not include the separator when hashing. The complete SHA-256 digests do not need to match, and no nonce may have leading zeroes. The example triple (red 123, blue 456, green 789) is not a valid collision.

The exact formats and submission line:

```
first string : red_<nonce1>
second string: blue_<nonce2>
third string : green_<nonce3>
submission   : red_<nonce1>|blue_<nonce2>|green_<nonce3>
```

Hash puzzles, 400 points, 107 solves, author Zemi. No handout, the dialog is the challenge; it arrived as one 327x707 screenshot. The bound line was zoomed before trusting it: the upper bound is 9999999 (seven nines), not 999999.

![the Hash Puzzles 3 challenge dialog](assets/01-challenge.png)

## What I tried

Tried hashing prefixes by hand first; the space is 10M nonces each. Two prefix tables and a green scan find the 28-bit match.

## Solution

### Reading the rules

- three ASCII strings with prefixes `red_`, `blue_` and `green_`, hashed separately;
- each nonce is a canonical decimal integer in `[0, 9999999]`;
- only the first 7 hexadecimal characters of each SHA-256 digest must match: 28 bits;
- the submission joins the three strings with pipes, and the separator is never hashed;
- the full digests do not have to match, only the 28-bit prefix.

The dialog example is a format sample only. Its three digests start with `8087588`, `173f44b` and `21d6235`, so it is not a collision.

### Why the search is easy

28 bits is tiny: `2^28 = 268,435,456` possible prefixes. Each of the three lists has millions of candidates, and the first two can be precomputed into tables:

1. Hash `red_0..red_1499999` (1,500,000 strings) and store `prefix -> first red nonce`.
2. Hash `blue_0..blue_1499999` (1,500,000 strings) and store `prefix -> first blue nonce`.
3. Scan `green_0, green_1, ...` from 0 and stop at the first prefix that is present in both tables.

With 1,500,000 red and 1,500,000 blue strings, a given prefix is in the red table with probability `1,500,000 / 2^28 = 0.00559`, in the blue table with the same probability, so it is in both with probability `0.00559^2 = 3.12e-05`. The expected first green hit is around `1 / 3.12e-05 = 32,100`; the run found it at green nonce 45,798.

![three prefixed lists, the two prefix tables, and the first triple hit](assets/02-search.png)

### The run

The builder is the three steps above, with the tables keyed by the 7-hex prefix. It hashes 1,500,000 red strings (1,495,913 distinct prefixes), 1,500,000 blue strings (1,495,791 distinct prefixes), then scans 45,799 green strings and stops at prefix `cc5be9d`:

```
triple  : red_1138934, blue_32742, green_45798
time    : 16.7 s, 3045799 hashes total
flag    : red_1138934|blue_32742|green_45798
```

![terminal: the builder finds the first triple at green_45798 with prefix cc5be9d](assets/03-solver.png)

### Verification

The three digests, computed separately:

```
red_1138934   cc5be9d274863ecb91f751e5f6c9b054e4d896b7baed7d5f9643d8e5af900efa
blue_32742    cc5be9d8394ee6dcaab9a8c10c472fc3a66744e8a0bebbad1a9db90509365319
green_45798   cc5be9d9cddceda32e261c4b3a9a1b5be98afc672a2504bcb9028f338f79ba55
```

All three start with `cc5be9d` (7 hex characters = 28 bits) and differ at the 8th character (`2`, `8`, `9`), so the match is exactly 28 bits. The verifier re-parses the submission line, re-hashes the three strings and checks the range, the canonical decimal form and the prefix equality:

![terminal: the verifier re-hashes the three strings and confirms the shared prefix cc5be9d](assets/04-verify.png)

A second implementation, `work/hash-puzzles-3/scr/independent_check.py`, parses the line with its own regex, checks the digests, then rebuilds the two 1.5M-entry tables and re-scans green nonces to confirm this is the first triple hit:

![terminal: the independent check rebuilds the tables and finds the same first hit](assets/05-independent-check.png)

CyberChef checks the three strings without any Python: the hex-encoded strings go through Fork, From Hex and SHA2 (Size 256), and the three output digests start with `cc5be9d`. The search itself (two 1.5M-entry tables and the green scan) is not something CyberChef can do; the online tool is a spot check of the final answer.

![CyberChef: Fork, From Hex and SHA2-256 on the three strings give digests starting cc5be9d](assets/06-cyberchef.png)

I wrote `solve/hash-puzzles-3/solve.py` to repeat the solve (attached, flag in `solve/hash-puzzles-3/flag.txt`); by default it builds the two tables and scans green nonces from 0, printing the first triple; `--verify` and `--verify-file` check a submission line against the dialog rules. My working notes are in `notes.md`.

### Solver and verification

The complete submission line to paste into the challenge dialog is:

It satisfies every rule: three ASCII strings with the required prefixes, canonical nonces in 0..9999999 (1138934, 32742, 45798), no leading zeroes, each string hashed on its own, and all three SHA-256 digests start with `cc5be9d` (28 bits) while differing at the 8th character. The verifier and the independent check both accept it.

## Why it worked

- The bound is 9999999 (seven nines), so a 7-digit nonce like 1,138,934 is in range. Zoom the bound line before choosing table sizes.
- 28 bits is only `2^28 = 268,435,456` prefixes, so two tables of 1.5M strings already cover about 0.56% of the space each; a green nonce hits both with probability `3.1e-05`, and the first hit arrives after tens of thousands of green hashes.
- The three strings must be hashed individually; hashing the pipe-joined submission would be a different message and would not match anything.
- The digests only need to agree on the first 7 hex characters. The 8th characters (`2`, `8`, `9`) differ, which confirms the truncation is 28 bits.
- The answer is the pipe-joined triple line, not an `idk{...}` flag.

## Flag

```
red_1138934|blue_32742|green_45798
```
