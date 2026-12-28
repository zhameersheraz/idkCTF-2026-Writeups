# Spartan_Attack - crypto, 100 - working ledger

## 2026-12-26 - intake

- Event: idktheCTF 2026.
- Challenge: **Spartan_Attack**, category `crypto`, 100 points, author `pork_roast/Highest-Climber`, 196 solves.
- Description (verbatim): "Do you like anagrams? The Spartans sure did!"
- Files: `ciphertext.txt` (561 characters, one line, no spaces).

## Solve

- "Anagrams" + "Spartans" = the Spartan scytale, a transposition cipher: plaintext written in rows
  of k columns, ciphertext read down the columns.
- Brute force over every column count k = 2..560 with the standard scytale decrypt (split the
  ciphertext into k columns whose lengths differ by at most one, then read row by row).
- k = 17 gives English: a paragraph about the scytale, "Good job figuring that out! Enjoy the
  flag!", the flag, and nine X's of padding.
- Flag: `idk{S3nd_Th15_f14g_t0_Ly5and3r_3e89636e333529e53e27d71629b6a25a}`

## Status

- [x] derived and locally verified
- [ ] player submission confirmed
