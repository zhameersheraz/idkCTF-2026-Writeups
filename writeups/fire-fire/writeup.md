# FIRE_FIRE

**Category:** Crypto
**Author or team:** zham (0xZen)
**Tools:** Python 3

## Challenge

> Torches, torches on either side. A total of 12 I can see reside.

One handout, `ciphertext.txt`: a long stream of two-digit numbers using only digits 1 to 6, with spaces and punctuation kept in place:

```
162122 2314242526113132 324431334522, 321443221611432232 343324242235 162122 ...
```

Crypto, 100 points, 160 solves.

![the FIRE_FIRE challenge dialog](assets/01-challenge.png)

## What I tried

Tried reading the pairs as ordinary Polybius coordinates first; the alphabet is unknown. The flag prefix and word patterns work as a substitution crib to rebuild the 6x6 square.

## Solution

### Six torches on each side

The numbers come in pairs from 11 to 66, and 35 of the 36 possible pairs appear (everything except 42). Twelve torches, six on either side, is a 6x6 Polybius square: each character is a row digit and a column digit, 1 to 6. The text mentions fire signals, which is where the Polybius square was first used.

Spaces and punctuation are not encoded, so the ciphertext keeps the word and sentence layout of the plaintext.

### Recovering the square

The square is not the plain alphabet, so the first step is a substitution attack on the 35 pair-symbols:

- The flag prefix `113512{` has to be `idk{`, which gives 11=i, 35=d, 12=k.
- The 3-letter word `162122` appears seven times, including at sentence starts, so it is `the`: 16=t, 21=h, 22=e.
- From there the repeated words fall to dictionary patterns: `sometimes` gives 32=s, 14=o, 43=m; `checkerboard` gives 34=c, 45=r, 26=b, 33=a; `encoding`, `developed`, `polybius`, `square`, `popularized`, `cleoxenus` and `allowed` fill in the rest.
- The sentence "the original was 5 by 5 but this one is 6 by 6" gives 62=5 and 63=6, and the flag words give the remaining digits (26, 10, 4nd, 6, t1me5, 3, 0, 7), with 66=9 and 65=8 from the "8 * 8 characters long" hint.

The recovered square:

```
    1 2 3 4 5 6
 1  i k n o w t
 2  h e p l y b
 3  u s a c d f
 4  g j m q r v
 5  x z 0 1 2 3
 6  4 5 6 7 8 9
```

### Reading the message

Decoding every pair with the square gives a short text about the Polybius square and its use for fire signals, ending with the flag:

`idk{26_l3t7er5_4nd_10_numb3r5_m4k3_6_t1me5_6_e9773ab1edd0fc515b}`

The body reads "26 letters and 10 numbers make 6 times 6", and the closing line says the flag is all lowercase and "8 * 8 characters long", which matches its length of 64.

![terminal: Polybius decode of ciphertext.txt](assets/02-decode.png)

### Solver and verification

I wrote `solve/fire-fire/solve.py` to repeat the solve (attached): it applies the recovered 6x6 square to `ciphertext.txt`, prints the plaintext and extracts the flag. My working notes are in `notes.md`.

## Why it worked

- Two-digit numbers with digits 1 to 6, 35 of 36 used, means a 6x6 Polybius square, not a 5x5 one.
- The flag prefix `idk{` is a free crib whenever the plaintext has a known wrapper; the rest of the square fell out of word patterns.
- The hint "8 * 8 characters long" is a check on the result: the decoded flag is exactly 64 characters.

## Flag

```
idk{26_l3t7er5_4nd_10_numb3r5_m4k3_6_t1me5_6_e9773ab1edd0fc515b}
```
