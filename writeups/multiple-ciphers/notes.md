# Multiple_Ciphers - crypto, 100 - working ledger

## 2026-12-26 - intake

- Event: idktheCTF 2026.
- Challenge: **Multiple_Ciphers**, category `crypto`, 100 points, author `pork_roast/Highest-Climber`, 122 solves.
- Description (verbatim): "Instead of just having one cipher, let's have multiple!"
- Files: `ciphertext.txt` (431 bytes): two paragraphs, spaces kept, contains one `è` (in `Xseorèpx`).

## First tries (failed)

- Monoalphabetic (substitution / Caesar / Atbash): overall IC of the 335 letters is 0.0434 (English 0.0667),
  too flat -> polyalphabetic.
- IC by period: average IC peaks at period 9 (0.065), columns look English-like -> guessed Vigenere, key length 9.
- Per-column chi-square attack gave key candidate `iyfkrqynn` -> decryption was garbage.
- Cause: `è` was counted as a letter in the letter stream (shifting columns after position 8), and the real
  key period is 18, not 9.

## The crib

- `Xseorèpx` = 8 letters with `è` as the 6th -> looks like `Vigenère`.
- Guessed plaintext: "The Vigenère cipher is a method of encrypting alphabetic text using a series of
  interwoven Caesar ciphers based on the letters of a repeating keyword. ..." (the Wikipedia paragraph).
- Aligned ciphertext and guessed plaintext, subtracted -> shifts repeat every 18 letters:
  `trickykeytrickykee` (two copies of `trickykey`, the second ending in `ee`).

## 9-letter key attempt

- Vigenere decode with `trickykey` (period 9) in CyberChef: almost readable, but every 18th letter is wrong
  ("iy" for "is", "encryptitg", "usong", "bgsed", flag `sU1t1P13`). Screenshot:
  `writeups/multiple-ciphers/assets/02-cyberchef-wrong-key.png`.

## 18-letter key

- Vigenere decode with `trickykeytrickykee`: clean plaintext:
  "The Vigenère cipher is a method of encrypting alphabetic text using a series of interwoven Caesar ciphers
  based on the letters of a repeating keyword. It is a form of polyalphabetic substitution that remained
  widely regarded as resistant to cryptanalysis for several centuries after its introduction.

  Wasn't that key pretty tricky? No tricks with this flag though:
  idk{mU1t1P13_C1ph3r5_d0nT_b3aT_0nE_6feda6998b1a21a0d787208eafbb}"
- Screenshot: `writeups/multiple-ciphers/assets/03-cyberchef-right-key.png`.

## Decision

- Flag: `idk{mU1t1P13_C1ph3r5_d0nT_b3aT_0nE_6feda6998b1a21a0d787208eafbb}`

## Status

- [x] derived and locally verified
- [ ] player submission confirmed
