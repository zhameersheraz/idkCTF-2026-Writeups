# ADFGX_V2

**Category:** Crypto
**Author or team:** zham (0xZen)
**Tools:** Python 3, PySAT (CaDiCaL)

## Challenge

> We got an update in a record breaking 3 months! Unfortunately, it got broken in another record breaking 26 hours.

One handout, `ciphertext.txt`, 3320 bytes: five paragraphs of text made only of the letters a, d, f, g, v and x, with spaces, commas, periods, brackets, an apostrophe and a colon kept in place, ending in a flag-shaped token.

```
axaadd avgvvvgdvfag fgagfaadgdfv aafaad fx agafggdffaxgavga ...
... xdaf dfaafg{fgdffd_affgfg_agdvagadff_adfdddfa_vdaaadadfdgg_dvdgdvgv_gvfgfg_dffddgfvfaag?_dffgdgfdgdffffaxfvadfvfdaaddxvdg}
```

Crypto, 200 points, 50 solves.

![the ADFGX_V2 challenge dialog](assets/01-challenge.png)

## What I tried

Read the statistics first and tried a standard ADFGX square. The first crib was wrong; the flag token and the punctuation fixed the column count and the square.

## Solution

### What the title says

"ADFGX_V2" and the description point at the history: the German Army introduced the ADFGX cipher in March 1918 and updated it three months later, in June 1918, by adding a sixth letter V. ADFGVX uses a 6x6 Polybius square over a-z and 0-9, where every character is replaced by a pair of symbols from a, d, f, g, v, x, and the symbol stream then goes through a single columnar transposition. Painvin broke it soon after it appeared. So the cipher is ADFGVX: a keyword square plus a keyword transposition, with no other twist advertised.

The word lengths are kept: every alphanumeric word has even length, so spaces and punctuation were never encrypted. The stream has 3018 symbols, that is 1509 pairs.

### Reading the statistics

The pair index of coincidence is 0.0393, between uniform (1/36 = 0.028) and English (0.066), and the 6x6 pair-count matrix is statistically independent (chi-square 28.0 on 25 degrees of freedom). That is what a symbol-level transposition does: the two coordinates of a ciphertext pair come from two different plaintext letters.

The first symbol of each pair and the second symbol of each pair have clearly different marginals:

```
first : a 414  d 335  f 331  g 234  v 133  x 62
second: a 309  d 337  f 288  g 332  v 179  x 64
```

and the two distributions alternate along the stream. A two-state HMM on the symbol stream (P = the first-position distribution, Q = the second-position one) shows strict alternation P,Q,P,Q with exactly eight "stays", at symbol offsets 137, 523, 1046, 1185, 1448, 1581, 1969 and 2494. The phase runs are therefore 137, 386, 523, 139, 263, 133, 388, 525 and 524 symbols.

Since 3018 = 23 * 131 + 5, these runs are 1, 3, 4, 1, 2, 1, 3, 4 and 4 chunks of 131 or 132 symbols: 23 columns. An odd number of columns keeps the parity of every position, so the first coordinate of every pair stays at a first position, which is exactly the alternating phase we see. This pins the transposition: columnar, 23 columns, columns 0..4 one symbol longer than the rest.

### The crib that was wrong

The first words have lengths 3, 6, 6, 3, 1, 8, and the natural reading is `the adfgvx cipher was a manually`. I modelled the 23-column transposition exactly: perm[t] is the column read at rank t, the chunk at rank t starts at S_t = 131 t + LB_t where LB_t counts the long columns (0..4) among the earlier ranks, and the phase of the stream fixes the parity of every column: parity(perm[t]) = phase(S_t) XOR parity(S_t), with a tolerance of six symbols around the eight flip positions.

A direct SAT encoding of this model (one-hot permutation, a unary prefix counter for LB_t, one-hot symbol variables for the crib positions) answered each crib query in under a second. The result was a surprise: the phrase up to `manual` plus the list `a, d, f, g, v and x` was satisfiable, but adding the second `l` of `manually` made it UNSAT. The plaintext word has eight letters, and its 6th and 7th letters are different, so it is not `manually`.

### Military intelligence

Trying another 8-letter word, `military`, gave a satisfying model at once. Naming the pairs with the crib letters and printing the text gave readable English with a pair IC of 0.0580:

![terminal: SAT recovery with the military crib, readable plaintext with unknown letters shown as question marks](assets/02-recover.png)

The rest of the plaintext is then obvious from context. It is a short history of the cipher, from Fritz Nebel and the Imperial German Army to the 6x6 square and the columnar transposition, ending with the flag. With the full plaintext as a crib the remaining pairs are pinned down, and the last unknowns are the digits 0-9, which appear in the text as `0123456789`.

### Solver and verification

The recovered square is a 6x6 grid with the keyword `idontknow` followed by the remaining characters, and the recovered column order (rank to column) is 0, 13, 4, 16, 22, 11, 14, 3, 12, 6, 15, 7, 5, 8, 19, 21, 2, 18, 1, 20, 9, 10, 17. Decrypting gives the flag, with the leetspeak body the author uses in this CTF:

The plaintext ends "the germans thought wrong, which is why you know the all lowercase flag is idk{...}", and re-encrypting the plaintext with the square and the column order reproduces the 3018-symbol ciphertext exactly:

![terminal: solve.py prints the square, the plaintext and the flag, and the forward check passes](assets/03-solver.png)

I wrote `solve/adfgx-v2/solve.py` to repeat the solve (attached): it applies the recovered 23-column transposition and the 6x6 square, prints the plaintext and the flag, and checks that fractionation plus columnar transposition reproduces the ciphertext. My working notes are in `notes.md`.

## Why it worked

- The odd number of columns is visible in the data: only then does the first coordinate stay at first positions, which is why the two marginals alternate with a handful of phase flips.
- The phase runs are not exactly the column lengths, because the flip positions are noisy by a few symbols; the parity constraint with a tolerance is enough to let the SAT model decide.
- The word-length pattern suggested `manually`, and that guess was wrong. The SAT model disproved it quickly (the double `l` conflicts with the rest of the crib), which pointed straight at the real word.
- The 36 pairs are exactly a-z and 0-9; the digits appear in the plaintext in the dates, in `0123456789` and in the leetspeak flag, so they are the last pairs to be named.
- The flag body asks "did you solve this faster than the french?", a nod to Painvin, who broke the cipher in 1918.

## Flag

```
idk{d1d_y0u_501v3_7h1s_f45t3r_7h4n_th3_fr3nch?_20f57c21df8fc6df}
```
