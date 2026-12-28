# Multiple_Ciphers

**Category:** Crypto
**Author or team:** zham (0xZen)
**Tools:** CyberChef, Python 3

## Challenge

> Instead of just having one cipher, let's have multiple!

One handout, `ciphertext.txt`: two paragraphs of text with spaces kept, and one accented character (`è`) in `Xseorèpx`:

```
Mym Xseorèpx tqrrcb mw t dmvrmn sd xektindmrz rtrrylirbt bghr ewmgx i uopsiq hw qpdcbasovv Ekccep vzxjopc felvl qx rri jxkbgbq yj e kvxgkrsre dvgyypn. ...
```

Crypto, 100 points, 122 solves.

![the Multiple_Ciphers challenge dialog](assets/01-challenge.png)

## What I tried

Tried a short Vigenere key first; 9 letters decode almost everything but not the flag. The 18-letter key from the same crib gives the full plaintext.

## Solution

### First tries (none of them gave the flag)

- Single substitution, Caesar or Atbash: the letter distribution is too flat for a monoalphabetic cipher. The index of coincidence of the 335 letters is 0.043 (English is 0.067), so it is polyalphabetic.
- IC by period: splitting the letters by position mod 9 gave English-like columns (average IC 0.065), so the key looked 9 letters long. A per-column frequency attack gave the key candidate `iyfkrqynn`, which decrypted to garbage.
- Why that failed: the `è` in `Xseorèpx` was being counted as a letter, which shifted the column alignment after position 8, and the real key period is 18, not 9.

### The crib that opened it

`Xseorèpx` is eight letters with `è` as the sixth, which looks exactly like `Vigenère`. If the first words are "The Vigenère cipher...", the plaintext is the standard paragraph about the Vigenère cipher. Aligning the guessed plaintext with the ciphertext and subtracting gives the shifts:

```
trickykeytrickykeetrickykeytrickykeetrickykey...
```

That is the 18-letter repeating key `trickykeytrickykee` (two copies of `trickykey`, the second one ending in `ee`).

### Trying the 9-letter key first

With the obvious 9-letter key `trickykey`, CyberChef's `Vigenère Decode` gives almost readable text, but every 18th letter is wrong: "iy" instead of "is", "encryptitg", "usong", "bgsed", and the flag starts `sU1t1P13`. This failed attempt is what showed the key was not 9 letters.

![CyberChef Vigenère Decode with the 9-letter key trickykey: mostly readable, every 18th letter wrong](assets/02-cyberchef-wrong-key.png)

### The 18-letter key

With `trickykeytrickykee` in the same CyberChef operation, the text is clean and the flag comes out:

`Wasn't that key pretty tricky? No tricks with this flag though: idk{mU1t1P13_C1ph3r5_d0nT_b3aT_0nE_6feda6998b1a21a0d787208eafbb}`

![CyberChef Vigenère Decode with the 18-letter key trickykeytrickykee: clean plaintext and flag](assets/03-cyberchef-right-key.png)

The terminal run of the solver gives the same result:

![terminal: Vigenère decode with the 18-letter key](assets/04-decode.png)

### Solver and verification

I wrote `solve/multiple-ciphers/solve.py` to repeat the solve (attached): it decrypts `ciphertext.txt` with the 18-letter Vigenère key and prints the flag. My working notes are in `notes.md`.

## Why it worked

- "Multiple ciphers" points at Vigenère: one Caesar cipher per key letter, interwoven.
- The `è` in the ciphertext is a gift: it is not shifted, and it sits at the same place as the `è` in "Vigenère", which gave the crib.
- A 9-letter key that decodes almost everything is a trap: the error pattern (every 18th letter wrong) tells you the real period is 18.

## Flag

```
idk{mU1t1P13_C1ph3r5_d0nT_b3aT_0nE_6feda6998b1a21a0d787208eafbb}
```
