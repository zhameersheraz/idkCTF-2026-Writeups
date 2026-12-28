# vernamvernamvernam - crypto, 200 - working ledger

## 2026-12-26 - intake

- Event: idktheCTF 2026.
- Challenge: **vernamvernamvernam**, category `crypto`, 200 points, author `pork_roast/Highest-Climber`, 84 solves.
- Description (verbatim): "I was told the Vernam Cipher is impossible to break. My random number generator takes too long to generate the key though, so I just reused it. No big deal, right?"
- Files: `ciphertext1.bin` (505 bytes), `ciphertext2.bin` (501 bytes), `ciphertext3.bin` (488 bytes). Raw binary, high entropy.

## First look

- Reused Vernam key = many-time pad. XORing any two ciphertexts cancels the key: C1 xor C2 = P1 xor P2.
- The pairwise XORs contain many small values (0x00-0x1f, letter vs letter) and 0x40-0x5f values (space vs lowercase letter), so the plaintexts are ordinary English text with spaces.
- C2 and C3 share the same first 4 bytes, so P2 and P3 start with the same 4 characters.

## Crib dragging and recovering the plaintext

- Crib-dragging common words ("one-time", "message", "random", "the ", "in ", ...) and reading the other two plaintexts at the same positions recovered the text piece by piece.
- First paragraph: "...tion methods, the one-time pad (OTP) provides perfect secrecy when used correctly. It works by converting a readable message, known as plaintext, into an encrypted message called ciphertext. Before communicating, the sender and recipient must share a secret key consisting of randomly generated characters or bits. Each element of the key through a mathematical operation, such as modular addition ..."
- Second paragraph: "... the one-time pad depends on four requirements: the key must be at least as long as the original message, generated through a truly random process, used only once, and kept secret. When these conditions are satisfied, an intercepted message reveals no information about its original contents. Although governments have used this method to protect sensitive military and diplomatic communications, securely distributing and storing large quantities of random keys limits ..."
- Third paragraph: "... back to 1882, when Frank Miller first described it. In 1917, the method was independently reinvented, and Gilbert Vernam received a patent in 1919 for an encryption operation associated with it. Joseph Mauborgne later recognized the importance of random, single-use keys. Some pads were printed on flammable material for easy destruction. The one-time pad makes it impossible for you to decrypt this flag: idk{y0U_mU57_bE_a_m4G1c14n!_64338b18f209d89603607deeab0020ea894}"

## Recovering the flag

- The flag sits in plaintext 3 at byte offset 424 and is 64 bytes long:
  `idk{y0U_mU57_bE_a_m4G1c14n!_64338b18f209d89603607deeab0020ea894}`
- The key slice for bytes 424..487 is:
  `c8d099aaed084d5761acf8ff2556327fce5bcce3aa4d602a67e0f6cd853ee15e329bc9140579f25cc6815164fc3d2ba6563297ece7fe8af0c0690ab06e2cb750`
- The same key slice decrypts ciphertext1 and ciphertext2 to readable English at those positions:
  - P1: "through a mathematical operation, such as modular addition or ex"
  - P2: "ibuting and storing large quantities of random keys limits its p"
- Solver: `solve/vernamvernamvernam/solve.py` reads the three ciphertexts, shows that C1 xor C2 cancels the key, decrypts the flag region with the recovered key slice, and prints the flag.
- Earlier mistake: I first stopped the flag at offset 483 because I guessed the next plaintext letters as `s` and `u` (from `such` / `using`), which gave a premature `}`. The correct plaintext continuation is `or ex...` / `its p...`, so the flag ends at offset 487 and the suffix is `...0020ea894`, not `...0020e`.

## Decision

- Flag: `idk{y0U_mU57_bE_a_m4G1c14n!_64338b18f209d89603607deeab0020ea894}`

## Status

- [x] derived and locally verified
- [ ] player submission confirmed
