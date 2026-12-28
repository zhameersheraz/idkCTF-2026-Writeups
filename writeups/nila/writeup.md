# nila

**Category:** Crypto
**Author or team:** zham (0xZen)
**Tools:** CrackStation, Python 3

## Challenge

> This is one of my favorite foods, but can you figure out what it is?
>
> flag format idk{original_text}

One handout, `chall.png`: a plate with a fork and knife, the caption "My favorite breakfast that I look forward to every week", and four lines of hex sitting on the plate:

```
5eb67f9f8409b9c3f
739735633cbdf921
21393d0e13bd0f46
4b1b2a6a15ad2dc
```

Crypto, 100 points, 209 solves.

![the nila challenge dialog](assets/01-challenge.png)

![chall.png with the hex string on the plate](assets/02-image.png)

## What I tried

Tried reading the four hex lines as a cipher. They are four chunks of one SHA-256 hash; a wordlist crack on CrackStation gives brown, and hash + brown = hash browns.

## Solution

### One hash, not four

The hex text is in a proportional font, so the four lines are one 64-character string that the text box wrapped:

`5eb67f9f8409b9c3f739735633cbdf92121393d0e13bd0f464b1b2a6a15ad2dc`

64 hex characters is 32 bytes, the size of a SHA-256 digest. The plate is carrying a hash.

### Cracking the hash

The digest is a plain unsalted SHA-256 of one common word, so the quick way is CrackStation's online lookup: paste the hash, press "Crack Hashes", and it comes back as an exact match for `brown`.

![CrackStation result: the sha256 hash cracks to brown](assets/03-crackstation.png)

The plate holds a hash, and the hash's original text is brown: hash + brown = hash browns, the breakfast from the caption.

The local script gets the same word offline by hashing every entry of an English wordlist until the digest matches: `solve/nila/solve.py` with `solve/nila/words.txt.gz`.

### Solver and verification

The dialog asks for the original text, so the flag is the cracked word:

I wrote `solve/nila/solve.py` to repeat the solve (attached): it reads the SHA-256 from the plate and cracks it against `solve/nila/words.txt.gz`, the same answer CrackStation gives in the browser. My working notes are in `notes.md`.

## Why it worked

- Four lines of hex in a proportional font can be a single wrapped string: join them before counting. 17 + 16 + 16 + 15 = 64 characters.
- 64 hex characters is a SHA-256 digest, and the plaintext is an ordinary English word, so a wordlist crack is enough.
- The answer is the original text ("brown"), not the food ("hash browns"); the food name is the hash plus the word.

## Flag

```
idk{brown}
```
