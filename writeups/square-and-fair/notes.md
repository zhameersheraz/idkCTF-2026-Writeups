# Square_and_Fair - crypto, 200 - working ledger

## 2026-12-26 - intake

- Event: idktheCTF 2026.
- Challenge: **Square_and_Fair**, category `crypto`, 200 points, author `pork_roast/Highest-Climber`, 102 solves.
- Description (verbatim): "Who doesn't like squares? The bigger, the better!"
- Files: `ciphertext (6).txt` (612 bytes): three paragraphs of text with spaces and punctuation preserved, plus a flag-shaped token `ebp{...}` at the end.

## First look

- The token `ebp{...}` is almost certainly `idk{...}` under the cipher.
- The text mixes letters and digits, and word lengths/spaces/punctuation are preserved.
- Index of coincidence of the letters is 0.048 (English is about 0.067), and 0.0416 over the a-z0-9 stream, so it is not a simple monoalphabetic substitution.
- Tried Vigenere / Beaufort over the 36-character a-z0-9 alphabet and checked whether any key length up to 60 was consistent with the known plaintext; none was.
- Title/description: "Square_and_Fair" points at Playfair, and "the bigger, the better" points at a 6x6 square instead of the usual 5x5, so the alphabet can hold a-z0-9.

## Crib

- `vgf lwi0rsxe bxlcne si s ...` reads as `the playfair cipher is a ...`.
- The end of paragraph 1, `cz bjuekri vjmikq1gmf ue 2765`, reads as `by charles wheatstone in 1854` (the date confirms the mapping of `2765` to `1854`).
- The plaintext of paragraph 1 is therefore:
  "the playfair cipher is a method of secret-key encryption invented by charles wheatstone in 1854. it takes its name from lord playfair, who promoted its use."

## Failed attempts

- Tried standard Playfair with keyword squares (`square`, `fair`, `playfair`, `squareandfair`, `bigger`, `thebigger`, `thebetter`, `wheatstone`, ...) using the usual right/down encryption rules: no match.
- Built a constraint solver for the 6x6 square from the known digraphs, treating each pair as same-row / same-column / rectangle. Solving the constraints for the known digraphs from the first paragraph gave 12 consistent case assignments.
- Enumerating grids from those constraints produced a square that decrypted most of the text:
  `the playfiqr cipher ix i eothod mn secret-key encrkption ...`
  It was readable but wrong in places (`playfiqr`, `ix`, `eothod`, `4nown`, `analksis`, `an4thing`), and the flag prefix came out as `cdk{...}` instead of `idk{...}`.
- The cause: the cipher uses the opposite Playfair shift direction. Encryption shifts left on the same row and up on the same column (and rectangle pairs swap columns), so decryption shifts right / down. With the wrong direction the crib was partly satisfied and produced a very convincing near-miss.

## Fix and exact square

- Reconstructed the full plaintext from the readable near-miss, then re-ran the constraint solver with the reversed shift direction. The solver narrowed to 2 case assignments and 36 candidate grids; the correct square decrypts the flag prefix to `idk{` and gives the clean plaintext.
- Recovered 6x6 square (a-z0-9):
  ```
  v t p l k w
  h g d c b j
  n o f e r m
  u q x i s a
  8 7 6 5 4 9
  2 1 0 z y 3
  ```
- Forward check: encrypting the recovered plaintext with left/up shifts reproduces the ciphertext alphanumeric stream exactly, and the punctuation pattern matches.
- dCode Playfair tool with the 6x6 grid, "Cell on the right" and "Cell below" settings confirms the plaintext (dCode strips punctuation and uppercases, so the flag body is shown in uppercase without braces/underscores).

## Decision

- Flag: `idk{p14yf41r_mu5tv3_rea1ly_l0v3d_squ4r35_0c5620c8c785ad46a5b7f5}`

## Status

- [x] derived and locally verified
- [ ] player submission confirmed
