# Square_and_Fair

**Category:** Crypto
**Author or team:** zham (0xZen)
**Tools:** dCode, Python 3

## Challenge

> Who doesn't like squares? The bigger, the better!

One handout, `ciphertext (6).txt`, 612 bytes: three paragraphs of English-looking text with spaces, hyphens and punctuation kept, and a flag-shaped token at the end:

```
... okic: ebp{t0s4r6yo_na7lw2_efq3kz_pzw2b_xuasbz9_zd6731h5g596xj57i9g4e6}
```

Crypto, 200 points, author pork_roast/Highest-Climber, 102 solves.

![the Square_and_Fair challenge dialog](assets/01-challenge.png)

## What I tried

Tried Playfair with the obvious key first and got near-misses. The crib from the description fixes the square, and the reversed shifts are then undone.

## Solution

### First look

The text keeps word lengths and punctuation, but mixes letters and digits, which rules out a plain 26-letter cipher. The token `ebp{...}` is almost certainly `idk{...}` under the cipher.

The index of coincidence of the letters is 0.048 (English is about 0.067), and 0.0416 over the a-z0-9 stream, so this is not a simple monoalphabetic substitution. I checked whether it could be Vigenere or Beaufort over the 36-character a-z0-9 alphabet, but no key length up to 60 was consistent with the crib below.

The title and description are the hint: `Square_and_Fair` points at Playfair, and "the bigger, the better" points at a 6x6 square instead of the usual 5x5, which gives exactly 36 cells for a-z and 0-9.

### The crib

The first words, `vgf lwi0rsxe bxlcne si s`, read as `the playfair cipher is a`. The end of the first paragraph, `cz bjuekri vjmikq1gmf ue 2765`, reads as `by charles wheatstone in 1854`; the date confirms `2765` is `1854`.

That gives the first paragraph:

```
the playfair cipher is a method of secret-key encryption invented by charles wheatstone in 1854.
it takes its name from lord playfair, who promoted its use.
```

### First Playfair attempts and the near-miss

I first tried ordinary Playfair with keyword squares (`square`, `fair`, `playfair`, `squareandfair`, `bigger`, `wheatstone`, ...) using the usual right/down encryption rules. None of them matched.

Next I used the crib as known plaintext and solved for the 6x6 square as a constraint problem: every known digraph can be same row, same column, or a rectangle, and the constraints must place 36 distinct characters in a 6x6 grid. Solving the constraints for the known digraphs from the first paragraph gave 12 consistent case assignments.

Enumerating the grids from those constraints produced a square that decrypted most of the text:

```
the playfiqr cipher ix i eothod mn secret-key encrkption invented by charles wheatstone in 1854.
...
```

It was readable, but wrong in places: `playfiqr`, `ix`, `eothod`, `4nown`, `analksis`, `an4thing`, and the flag prefix came out as `cdk{...}` instead of `idk{...}`.

The cause was the shift direction. This cipher is Playfair with the shifts reversed: encryption shifts left on the same row and up on the same column (rectangle pairs still swap columns), so decryption shifts right and down. With the usual direction, the crib was partly satisfied and produced a convincing near-miss.

### Recovering the exact square

I reconstructed the full plaintext from the readable near-miss and re-ran the constraint solver with the reversed direction. The solver narrowed to 2 case assignments and 36 candidate grids; the correct one decrypts the flag prefix to `idk{` and gives clean text. The recovered square is:

```
v t p l k w
h g d c b j
n o f e r m
u q x i s a
8 7 6 5 4 9
2 1 0 z y 3
```

Decrypting with right/down shifts and putting the original punctuation back gives the three paragraphs:

```
the playfair cipher is a method of secret-key encryption invented by charles wheatstone in 1854. it takes its name from lord playfair, who promoted its use.

the cipher encrypts pairs of characters, known as digrams, using a square grid formed from a keyword. each pair is transformed based on its positions in the grid. this method reduces the effectiveness of conventional frequency analysis and generally requires more ciphertext for cryptanalysis.

playfair and i love squares, but i bet you'd like this lowercase flag more than anything else: idk{p14yf41r_mu5tv3_rea1ly_l0v3d_squ4r35_0c5620c8c785ad46a5b7f5}
```

The same square in the dCode Playfair tool, with "Cell on the right" and "Cell below" selected, reproduces the plaintext. dCode strips punctuation and uppercases, so the result panel shows the flag body in uppercase without the braces and underscores; the yellow box marks the flag part:

![dCode Playfair with the recovered 6x6 square, right/down shifts, and the decrypted flag body highlighted](assets/02-dcode.png)

The solver also verifies the forward direction: encrypting the plaintext with left/up shifts reproduces the ciphertext alphanumeric stream exactly.

### Solver and verification

I wrote `solve/square-and-fair/solve.py` to repeat the solve (attached): it decrypts `ciphertext.txt` with the recovered 6x6 Playfair square, restores the punctuation, prints the plaintext and the flag, and checks that left/up encryption reproduces the ciphertext. My working notes are in `notes.md`.

![terminal: solve.py prints the 6x6 square, the plaintext and the flag](assets/03-solver.png)

## Why it worked

- "The bigger, the better" was literal: a 6x6 Playfair square gives 36 cells for a-z0-9, which is why digits appear in the ciphertext.
- The near-miss was more useful than a complete failure: readable text with a few wrong letters told me the square was close and the rule direction was wrong.
- Playfair decryption is not symmetric in direction: getting left/right and up/down backwards still satisfies some pairs, which is exactly how the wrong square stayed readable.
- An online Playfair tool (dCode) was useful as an independent check once the square was known; a local solver was still needed to recover the square from the crib.

## Flag

```
idk{p14yf41r_mu5tv3_rea1ly_l0v3d_squ4r35_0c5620c8c785ad46a5b7f5}
```
