# ADFGX_V2 - working ledger (solved)

- Challenge: ADFGX_V2, crypto, 200 pts, author pork_roast/Highest-Climber, 50 solves.
- Description: "We got an update in a record breaking 3 months! Unfortunately, it got broken in another record breaking 26 hours."
- Handout: `solve/adfgx-v2/ciphertext.txt` (copy in `work/adfgx-v2/art/ciphertext.txt`).
- Status: **solved**. Flag in `ANSWER.txt`.
- Flag: `idk{d1d_y0u_501v3_7h1s_f45t3r_7h4n_th3_fr3nch?_20f57c21df8fc6df}`

## Key facts

- 5 paragraphs, 260 words, 14 sentences, 3018 ADFGVX symbols = 1509 pairs.
- Every alphanumeric word has even length; punctuation and spaces preserved.
- Flag-shaped token at end: `dfaafg{...}` -> plaintext `idk{...}` at global letter indices 1456-1458.
- P4 colon list `af, dg, af, aa, fa, gfvdxd fa` = `a, d, f, g, v and x` at global letter indices 1004-1012.
- P5 ending `... aaagxxaafdgfdffgaf gfdddafv xdaf dfaafg{` = `the [9] flag is idk{`; global 1450-1458 = `flagisidk`.

## Statistics

- Pair IC 0.0393; all 36 pairs occur; 6x6 pair matrix is independent (chi2 28.04, df 25).
- First-of-pair marginal: a414 d335 f331 g234 v133 x62; second-of-pair: a309 d337 f288 g332 v179 x64.
- The symbol stream alternates between two distributions P = [.349 .211 .264 .111 .039 .026] and
  Q = [.131 .235 .146 .264 .168 .058] with 8 phase flips (a symbol-level HMM gives stays at
  137, 523, 1046, 1185, 1448, 1581, 1969, 2494).  Phase runs: 137, 386, 523, 139, 263, 133, 388, 525, 524.
- 3018 = 23 * 131 + 5: the runs are 1, 3, 4, 1, 2, 1, 3, 4, 4 chunks of 131/132 symbols = 23 columns.
  That is a columnar transposition with a 23-letter key (odd K, so the parity of positions, hence the
  R/C coordinate type, is preserved).  K=23 is the only odd K whose chunk boundaries can sit at the
  first flip (S_1 = 131 or 132).

## Ruled out (mostly by the earlier session, see HANDOFF.md)

- Standard columnar K<=15 (flag+list crib), K<=17 (strong crib), inverse columnar, block permutation,
  bottom-up, reversed ciphertext, rail fence, route ciphers, separate R/C transpositions, double
  transposition, periodic Vigenere/autokey/affine, Bifid, candidate keywords: no crib match.
- Row transposition (23 contiguous rows permuted) is ruled out by the pair matrix: the pairs would be
  intact plaintext pairs (pair IC ~0.066) inside the even-start rows, but the pair matrix is independent.
- Inverse columnar (fill columns in key order, read rows) is ruled out by parity counts (14/9 vs 12/11).

## The crib that was wrong

- The word lengths 3, 6, 6, 3, 1, 8 suggested `the adfgvx cipher was a manually`.
- With the phase parity constraints, the SAT model showed: `theadfgvxcipherwasamanual` + list SAT,
  `...manuall` + list UNSAT.  `manually` has the 6th and 7th letters equal (`ll`); the plaintext word
  does not.  So the 8-letter word is not `manually`.
- Trying `military` instead gave a model immediately: `the adfgvx cipher was a military encryption
  system employed by the imperial german army in 1918 ...` (pair IC 0.058, readable text).

## Solution

- Model: 23 columns; chunk at rank t starts at S_t = 131*t + LB_t (LB_t = number of long columns 0..4
  before rank t); perm[t] = column at rank t (all different); parity(perm[t]) = phase(S_t) XOR parity(S_t)
  (phase from the 8 flips, tolerance +-6 symbols); s[row*23+col] = ciphertext[S_rank(col)+row].
- Direct CNF encoding (one-hot permutation, unary prefix counter for LB, one-hot symbol variables) with
  pysat/cadical153: `work/adfgx-v2/scr/sat_col.py`, driver `work/adfgx-v2/scr/recover_crib.py`.
- Recovered column order (rank -> column): [0, 13, 4, 16, 22, 11, 14, 3, 12, 6, 15, 7, 5, 8, 19, 21, 2, 18, 1, 20, 9, 10, 17].
- Recovered 6x6 square (rows/cols a d f g v x), keyword `idontknow` then the remaining characters:
  ```
  i d o n t k
  w h c a l p
  b e u s f g
  j m q r v x
  y z 9 8 7 6
  5 4 3 2 1 0
  ```
- The whole plaintext was reconstructed from context (it is the author's summary of the ADFGVX history),
  the pairs mapped to letters and digits, and the flag read off.  Re-encryption reproduces the 3018-symbol
  ciphertext exactly.

## Scripts

- `work/adfgx-v2/scr/sat_col.py` - CNF model of the 23-column transposition with the phase parity constraints.
- `work/adfgx-v2/scr/recover_crib.py` - crib SAT recovery (prints the readable text and pair IC 0.0580).
- `work/adfgx-v2/scr/final_solve.py` - full-plaintext check (kept for history).
- `solve/adfgx-v2/solve.py` - self-contained solver (square + column order, decrypt, forward check).
