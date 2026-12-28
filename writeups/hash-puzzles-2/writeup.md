# Hash Puzzles 2

**Category:** Hash-Puzzles
**Author or team:** zham (0xZen)
**Tools:** Python 3, CyberChef

## Challenge

> Two different messages. One matching fingerprint.
>
> SHA-256 is supposed to make collisions practically impossible. Fortunately, we're only interested in part of the hash.
>
> Your task is to construct **two different ASCII strings whose SHA-256 digests have identical first 9 hexadecimal characters (36 bits).**

The rest of the dialog fixes the two formats, the nonce range and the submission line:

```
first string : left_<nonce>
second string: right_<nonce>
submission   : left_<nonce1>|right_<nonce2>
```

`<nonce>` is a decimal integer between 0 and 9999999, inclusive, without leading zeroes. Both complete strings must follow their formats, the two digests must match on the first 9 hex characters, neither nonce may have leading zeroes, and only the individual strings are hashed, never the separator or the combined submission. The example pair in the dialog (nonces 12345 and 67890) is only a format sample, not a valid collision.

Hash puzzles, 300 points, 101 solves, author Zemi. It is the same series as Hash Puzzles 1 and Hash Puzzles 8: no handout files, the whole challenge is the dialog text. It arrived as one 332x842 screenshot. The bound is the one number that has to be read carefully: it is 9999999, seven nines, so each nonce ranges over 0..9,999,999 (10,000,000 values). At phone-screenshot size it is easy to read as 999999 (six nines), and that misread is what produced the first, wrong pair in section 4.

![the Hash Puzzles 2 challenge dialog](assets/01-challenge.png)

The bound line at 6x zoom, with the seven nines boxed:

![zoomed bound line of the dialog: 9999999, seven nines, not 999999](assets/02-bound.png)

## What I tried

The first read of the bound gave 999,999 and the wrong pair. With nonces up to 9,999,999 a 2M-entry left table hits right_53580 against left_1803188.

## Solution

### Reading the rules

The dialog pins the problem down completely:

- two ASCII strings, `left_<nonce1>` and `right_<nonce2>`, hashed separately;
- each nonce is a canonical decimal integer in `[0, 9999999]`, so `0` is allowed, `060438` is not, and a 7-digit nonce like `1803188` is in range;
- only the first 9 hexadecimal characters of each SHA-256 digest must match, which is 36 bits;
- the submission joins the two strings with a pipe (ASCII 0x7C), as in the block above;
- the pipe-joined submission is never hashed, only the individual strings.

A full SHA-256 collision is out of reach (birthday bound 2^128), but the challenge does not ask for one. Matching the first 36 bits of two digests is a much smaller target: `16^9 = 2^36 = 68,719,476,736` possible values, and both strings can be chosen freely from their nonce ranges.

The example pair in the dialog is only a format sample. Hashing its two strings shows how far apart unrelated digests are: `left_12345` starts with `604969f61` and `right_67890` starts with `7f8418a27`, so the example is not a collision, exactly as the dialog says.

### Why 10^14 pairs beat 2^36 values

If one string were fixed and only the other nonce free, a 36-bit prefix match would be a preimage search: 2^36 hashes expected, about 68.7 billion. At roughly 300,000 hashes per second in Python that is around 64 hours, and the free nonce range (10,000,000 values) could not cover it.

Both nonces are free here. With 10,000,000 left strings and 10,000,000 right strings the pair space is `10^7 x 10^7 = 10^14` pairs sharing `2^36` fingerprint values, so the full allowed space holds

```
10^14 / 2^36 = 1455.2
```

expected collisions. A birthday search does not need all of that: the classic balance point is `sqrt(2^36) = 2^18 = 262,144` candidates per side, and any left table of a few million entries collides quickly against the right list. With the 2,000,000 left strings `left_0..left_1999999` the pair space is `2e6 x 10^7 = 2e13`, or 291.0 expected pairs, and each right hash hits the table with probability `2,000,000 / 2^36 = 2.91e-05`.

![the 2M left table, right scan from 0, and the 36-bit birthday arithmetic](assets/03-birthday.png)

Scanning the right nonces from 0, the first hit is expected near right nonce `2^36 / 2,000,000 = 34,360`.

### First attempt: the six-nine misread

My first read of the 332x842 screenshot took the bound as 999,999 (six nines), so the first search built a table from `left_0..left_999999` and scanned `right_0..right_999999`. That space is `10^6 x 10^6 = 10^12` pairs, `10^12 / 2^36 = 14.55` expected collisions, and the run found 12 pairs in 7.1 seconds. The first was:

```
left_199687   -> eb655fd589063fe88928526b1031dea8d76b5d78cc5b23c7fab91663581cf5b8
right_60438   -> eb655fd58bc8ce7e067ffde0118e79c01b1da0d0f84473f73bafaad8fa11afca
```

![terminal: the 1M x 1M search from the six-nine misread, 12 pairs, first left_199687 with right_60438](assets/04-first-attempt.png)

That pair really does share the first 9 hex characters (`eb655fd58`, 10th chars `9` vs `b`) and both nonces are in range, but it is not the accepted flag. The accepted pair uses a 7-digit left nonce, `left_1803188`, which a six-nine bound of 999,999 would have excluded. Zooming the bound line at 6x and 8x showed the truth: it reads `9999999, inclusive, without leading zeroes`, seven nines. The nonce range is 0..9,999,999, ten million values per side.

With the real bound the same idea applies at a larger scale: a 2,000,000-entry left table (`left_0..left_1999999`, the first 2M nonces) collides with the right list after only tens of thousands of right hashes, and the first hit is the pair the platform accepts.

### The accepted search

The search that reproduces the flag:

1. For `n = 0..1999999`, hash `left_<n>`, keep the first 9 hex characters as the key, and store `key -> n` in a dictionary. The 2,000,000 left strings give 1,999,977 distinct prefixes (23 left-left duplicates).
2. For `n = 0..9999999` in order, hash `right_<n>`, keep the first 9 hex characters, and look it up. Stop at the first hit.

The first hit is right nonce 53,580: `sha256("right_53580")[:9] = 727398a83` matches `left_1803188`, the left nonce stored for that prefix. The scan took 53,581 right hashes, slightly later than the expected 34,360 (the chance of no earlier hit is `(1 - 2.91e-05)^53580 = 0.21`, so this is an ordinary position). Total work: 2,053,581 hashes, 9.7 seconds in plain Python.

```
left_1803188  -> 727398a83bc7dbe2ebc80a8945270f4e9fd0c805433b161bb0269c5188618185
right_53580   -> 727398a830971755a11378b599cbc87339380042f3003e4b42d2c801d27179a0
```

![terminal: the accepted 2M-left-table search, first hit right_53580 -> left_1803188 on prefix 727398a83](assets/05-solver.png)

For completeness, the full 2M x 10M scan (`--all`) walks all 10,000,000 right nonces and finds 282 colliding pairs in 59.2 seconds, close to the 291.0 expected. The accepted pair is the first of the 282 by right nonce; the pair from the six-nine misread is the second, which is why it looked right and still was not the flag.

Both digests of the accepted pair begin with `727398a83`. The 10th hex character is where they part: `b` on the left, `0` on the right. The match is exactly the required 36 bits and nothing more.

![the accepted pair: shared 9-hex prefix 727398a83, divergence at the 10th hex character, and the two bound reads side by side](assets/06-collision.png)

### Solver and verification

The complete submission line to paste into the challenge dialog is:

It satisfies every requirement in the dialog: both strings are ASCII and follow the `left_<nonce>` and `right_<nonce>` formats; the nonces 1803188 and 53580 are canonical decimals in `0..9999999`; the two strings differ; each string is hashed on its own and never the pipe-joined submission; and the first 9 hex characters of the two digests are both `727398a83`.

The check runs twice. `openssl dgst -sha256` hashes the two strings separately and prints two digests that start with the same `727398a83`, and `solve.py --verify` re-parses the submission line, re-hashes both strings and re-checks every rule (range, canonical nonces, formats, strings differ, prefix match), ending with `valid collision pair`.

![terminal: openssl hashes both strings and --verify confirms the pair](assets/07-verify.png)

A second implementation, `work/hash-puzzles-2/scr/independent_check.py`, rebuilds the 2,000,000 left fingerprints as 36-bit integers, sorts them, scans right nonces from 0 with a binary search, and finds the same first hit (right_53580 to left_1803188, 53,581 right hashes). It then re-checks the submitted pair straight from the dialog text.

![terminal: sorted fingerprints and binary search rebuild the same first hit and validate the submission](assets/08-independent-check.png)

A third check runs in CyberChef, without any Python: the two strings are written as hex lines and passed through Fork, From Hex and SHA2 (Size 256); both digests come out starting with `727398a83`, the shared 36-bit prefix. CyberChef cannot run the birthday search itself (a million hashes per side plus a 1,000,000-entry lookup table), but it confirms the two hashes of the submitted pair independently of the solver.

![CyberChef: Fork, From Hex and SHA2-256 on left_1803188 and right_53580 give two digests starting 727398a83](assets/09-cyberchef.png)

I wrote `solve/hash-puzzles-2/solve.py` to repeat the solve (attached): it by default builds the 2,000,000-entry left prefix table over `0..1999999` and scans right nonces from 0 to 9999999, stopping at the first hit (left_1803188 with right_53580); `--all` scans the whole right range and lists every pair, `--left-max` and `--right-max` reproduce the 1M x 1M misread, and `--verify` checks any pair line in the submission format. My working notes are in `notes.md`.

## Why it worked

- Read bounds at high zoom. The dialog's bound line is `9999999` (seven nines); at phone-screenshot size six and seven nines look almost identical, and the six-nine misread cost a full search and produced a pair that hashes correctly but is not the flag.
- Truncation turns a SHA-256 collision into a birthday problem. 36 bits is only `2^36` values, and with 10,000,000 nonces per side the full space holds `10^14 / 2^36 = 1455.2` expected collisions.
- The two nonces are independent variables, which is what makes meet-in-the-middle possible. With one string fixed, the same 36-bit match would be a 2^36 preimage search, about 68.7 billion hashes, far beyond the nonce range.
- A 2,000,000-entry left table is already far past the birthday balance point (`sqrt(2^36) = 262,144`): each right hash hits it with probability 2.91e-05, so the first hit arrives after tens of thousands of right hashes, not millions.
- The accepted flag is the first hit of that scan, right nonce 53,580 meeting left nonce 1,803,188. The full 2M x 10M scan finds 282 pairs and this one is first by right nonce; the six-nine pair left_199687 with right_60438 is second.
- 9 hex characters is 36 bits, not 32 or 40. The accepted pair matches on exactly those 9 characters (`727398a83`) and differs on the 10th (`b` vs `0`).
- Hash only the individual strings. Hashing the pipe-joined submission as one message gives a different digest and matches nothing.
- The answer is the pipe-joined pair line, not an `idk{...}` flag.

## Flag

```
left_1803188|right_53580
```
