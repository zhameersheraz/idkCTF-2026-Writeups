# Mystical Magic Number

**Category:** Crypto
**Author or team:** zham (0xZen)
**Tools:** Python 3, CyberChef

## Challenge

The dialog tells a short story: the author applied to a certain Mason for powers, was accepted for a test, and got sent a strange file. Then a second file shows up:

> I made an application for certain powers to a certain Mason. He told me he accepted my application but wanted to test me, and sent this strange file.
>
> No clue what to do with it!
>
> ...huh? What's this? Another file? Maybe I could use it in decoding his message

Two handouts: `glevwix.txt` (67 bytes) and `secret.txt` (311 bytes). Crypto, 100 points, 200 solves.

![the Mystical Magic Number dialog with its two files](assets/01-challenge.png)

## What I tried

Tried treating the second file as another ciphertext first. It is an alphabet: the 67-character permutation maps digits to characters, so the message is one base-67 number.

## Solution

### The second file is an alphabet, not a message

`glevwix.txt` is 67 characters long and all 67 are different:

```
jiIxEoz6w4D3-egd2FtBMuVUs1Y=WkQX~vh_AlZPT5GrHycK+SLqCpN9nfbm8Ra70OJ
```

A random string that long would repeat characters, so the file is a permutation of a 67-symbol set: a digit table. `secret.txt` uses 66 of the same 67 symbols (only `E` is missing), which ties the two files to one alphabet. A standard base has a fixed alphabet (64 symbols for base64, 85 for base85); here the author built a custom base-67 alphabet and shipped it as the key.

### Reading secret.txt in base 67

Number the characters of `glevwix.txt` from 0 to 66 in the order they appear. Each character of `secret.txt` is one digit of a single large integer in base 67: start with 0 and for every digit do `n = n * 67 + digit`. The result is a 236-byte big-endian integer; converting it to bytes gives ASCII text:

> You thought I'd actually accept your pathetic application? Think again! I'd be surprised if you even managed to decode this; you don't seem like the type who knows much. Even if you did, I don't want you. idk{cuSt0m_ch4r53t_n_b4s3_ftw!}

The flag is the last token of the Mason's reply.

The transcript below is rendered from the captured output of the decoder.

![base-67 decode transcript](assets/02-decode.png)

### Solver and verification

I wrote `solve/mystical-magic-number/solve.py` to repeat the solve (attached): it reads the two files, uses `glevwix.txt` as the base-67 digit alphabet, converts `secret.txt` to bytes and prints the message and the flag. My working notes are in `notes.md`.

## Why it worked

- 67 unique characters in a file is not a message, it is an alphabet. Counting distinct characters before guessing an encoding saved time here.
- The alphabet order matters: base 67 with the characters in ASCII order gives garbage, only the `glevwix.txt` order gives the message.
- CyberChef's `From Base` only accepts radix 2 to 36 with the standard digit set, so a custom 67-character alphabet needs a short script.
- Other guesses that failed: base64/base85 (`=` and `~` appear in the middle of the strings), and Vigenere/XOR with the key file (each character appears once, so it is a permutation, not a repeating key).

## Flag

```
idk{cuSt0m_ch4r53t_n_b4s3_ftw!}
```
