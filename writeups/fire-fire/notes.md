# FIRE_FIRE - crypto, 100 - working ledger

## 2026-12-26 - intake

- Event: idktheCTF 2026.
- Challenge: **FIRE_FIRE**, category `crypto`, 100 points, author `pork_roast/Highest-Climber`, 160 solves.
- Description (verbatim): "Torches, torches on either side. A total of 12 I can see reside."
- Files: `ciphertext.txt` (1260 bytes): digit-pair stream, pairs of digits 1-6, spaces and punctuation kept.

## Observations

- 569 pairs, 35 distinct (all of 11..66 except 42): a 6x6 Polybius square, 12 torches = 6 row
  labels and 6 column labels.
- Plaintext punctuation and spaces are preserved; each letter/digit is one pair.

## Recovering the square (substitution attack)

- Flag prefix `113512{` = `idk{` -> 11=i, 35=d, 12=k.
- Repeated 3-letter word `162122` (7 times, sentence starts) = `the` -> 16=t, 21=h, 22=e.
- Dictionary word patterns: `sometimes` (32 14 43 22 16 11 43 22 32) -> 32=s, 14=o, 43=m;
  `checkerboard` (34 21 22 34 12 22 45 26 14 33 45 35) -> 34=c, 45=r, 26=b, 33=a;
  `encoding` -> 13=n, 41=g; `developed` -> 46=v, 24=l, 23=p; `polybius` -> 25=y;
  `square` -> 44=q; `of` -> 36=f; `popularized` -> 31=u, 52=z; `cleoxenus` -> 51=x;
  `allowed`/`was` -> 15=w.
- Dimensions: "the original was 5 by 5 but this one is 6 by 6" -> 62=5, 63=6.
- Flag words: 26 letters, 10 numbers, make 6 times 6: 55=2, 56=3, 61=4, 54=1, 53=0, 64=7.
- Last segment `e[66]773ab1edd0fc515b` is hex -> 66=9; "8 * 8 characters long" (64) -> 65=8.
- Unused symbol 42 = j (the square is a-z + 0-9).

## Recovered square

        1 2 3 4 5 6
     1  i k n o w t
     2  h e p l y b
     3  u s a c d f
     4  g j m q r v
     5  x z 0 1 2 3
     6  4 5 6 7 8 9

## Decoded message

    the polybius square, sometimes called the polybius checkerboard, is a system of encoding
    developed by the ancient greek inventors cleoxenus and democleitus and later popularized
    by the greek historian polybius. it converts characters into combinations of a limited
    set of symbols, making it useful in telegraphy, steganography, and cryptography.
    originally developed for communication through fire signals, the system allowed users
    to transmit arbitrary messages rather than relying on a predetermined selection of
    signals.

    the original was 5 by 5 but this one is 6 by 6. the flag is
    idk{26_l3t7er5_4nd_10_numb3r5_m4k3_6_t1me5_6_e9773ab1edd0fc515b}, all lowercase and
    8 * 8 characters long!

## Decision

- Flag: `idk{26_l3t7er5_4nd_10_numb3r5_m4k3_6_t1me5_6_e9773ab1edd0fc515b}` (64 characters, matches
  the "8 * 8 characters long" hint).

## Status

- [x] derived and locally verified
- [ ] player submission confirmed
