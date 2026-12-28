# vernamvernamvernam

**Category:** Crypto
**Author or team:** zham (0xZen)
**Tools:** Python 3, CyberChef

## Challenge

> I was told the Vernam Cipher is impossible to break. My random number generator takes too long to generate the key though, so I just reused it. No big deal, right?

Three raw binary files: `ciphertext1.bin` (505 bytes), `ciphertext2.bin` (501 bytes) and `ciphertext3.bin` (488 bytes).

Crypto, 200 points, author pork_roast/Highest-Climber, 84 solves.

![the vernamvernamvernam challenge dialog](assets/01-challenge.png)

## What I tried

XORed pairs of ciphertexts to cancel the key and looked for English. Crib dragging one word at a time recovered the key slice and the flag region.

## Solution

### Many-time pad

The description says the Vernam key was reused. For a one-time pad, XORing two ciphertexts cancels the shared key:

```
C1 xor C2 = (P1 xor K) xor (P2 xor K) = P1 xor P2
```

The pairwise XORs are full of small values (letter against letter) and values around `0x40` to `0x5f` (a space against a lowercase letter), which is exactly what English plaintext XOR looks like. `ciphertext2.bin` and `ciphertext3.bin` even share their first four bytes, so plaintexts 2 and 3 start with the same four characters.

### Recovering the plaintexts

I used the XOR relations as a many-time-pad puzzle: guess a short word at one position in one ciphertext, derive the key bytes for that span, decrypt the other two ciphertexts at the same positions, and keep the guesses that make all three plaintexts readable English.

Some of the recovered text:

- Plaintext 1: "...tion methods, the one-time pad (OTP) provides perfect secrecy when used correctly. It works by converting a readable message, known as plaintext, into an encrypted message called ciphertext. Before communicating, the sender and recipient must share a secret key consisting of randomly generated characters or bits. Each element of the key through a mathematical operation, such as modular addition ..."
- Plaintext 2: "... the one-time pad depends on four requirements: the key must be at least as long as the original message, generated through a truly random process, used only once, and kept secret. When these conditions are satisfied, an intercepted message reveals no information about its original contents. Although governments have used this method to protect sensitive military and diplomatic communications, securely distributing and storing large quantities of random keys limits ..."
- Plaintext 3: "... back to 1882, when Frank Miller first described it. In 1917, the method was independently reinvented, and Gilbert Vernam received a patent in 1919 for an encryption operation associated with it. Joseph Mauborgne later recognized the importance of random, single-use keys. Some pads were printed on flammable material for easy destruction. The one-time pad makes it impossible for you to decrypt this flag: idk{y0U_mU57_bE_a_m4G1c14n!_64338b18f209d89603607deeab0020ea894}"

The flag is at byte offset 424 of plaintext 3 and is 64 bytes long. The recovered key slice for that region (bytes 424..487) is:

```
c8d099aaed084d5761acf8ff2556327fce5bcce3aa4d602a67e0f6cd853ee15e329bc9140579f25cc6815164fc3d2ba6563297ece7fe8af0c0690ab06e2cb750
```

The same slice decrypts ciphertext 1 and ciphertext 2 to readable English at the same positions:

- Plaintext 1: "through a mathematical operation, such as modular addition or ex"
- Plaintext 2: "ibuting and storing large quantities of random keys limits its p"

### Running the solver

The solver reads the three ciphertexts, shows the XOR cancellation, and decrypts the flag region with the recovered key slice:

```
$ python3 solve/vernamvernamvernam/solve.py
C1 xor C2 (first 32 bytes): 01060949180043181d1a00594501055218501b070a4354040811481f05170c44
C1 xor C2 cancels the shared key; only P1 xor P2 remains.

P3 flag region: idk{y0U_mU57_bE_a_m4G1c14n!_64338b18f209d89603607deeab0020ea894}

P1 same region: through a mathematical operation, such as modular addition or ex
P2 same region: ibuting and storing large quantities of random keys limits its p

flag: idk{y0U_mU57_bE_a_m4G1c14n!_64338b18f209d89603607deeab0020ea894}
```

### Decrypting the flag region in CyberChef

The flag slice also comes out in CyberChef once the 64 key bytes are known. Take bytes 424 to 487 of `ciphertext3.bin` as hex (`a1b4f2d1...15832d`), paste them as the Input, and add:

1. `From Hex` with delimiter `Auto`.
2. `XOR` with key type `Hex` and the key slice `c8d099aaed084d57...e2cb750`, scheme `Standard`.

The Output pane reads `idk{y0U_mU57_bE_a_m4G1c14n!_64338b18f209d89603607deeab0020ea894}`. The same recipe with `ciphertext1.bin` or `ciphertext2.bin` at the same offsets gives the English fragments quoted above, which is the quick cross-check without running the script.

![CyberChef: From Hex then XOR with the recovered key slice decrypts the flag region](assets/03-cyberchef.png)

### Solver and verification

I wrote `solve/vernamvernamvernam/solve.py` to repeat the solve (attached): it reads the three ciphertexts, shows that `C1 xor C2` cancels the shared key, decrypts the flag region with the recovered key slice, and checks the same slice against plaintexts 1 and 2. My working notes are in `notes.md`.

![terminal: C1 xor C2 cancels the key, P3 shows the flag region, and the flag is printed](assets/02-solver.png)

## Why it worked

- Reusing a one-time pad is fatal: the key cancels in pairs and the plaintexts become a solvable XOR puzzle.
- English text XOR has a recognisable shape: small values for letter-letter pairs, `0x40`-`0x5f` for space-letter pairs.
- A single recovered word gives key bytes for its span, which immediately decrypts the other ciphertexts at the same positions; that cross-check makes crib dragging fast.
- The flag is in plaintext 3, but the key slice is confirmed by the readable English it produces in plaintexts 1 and 2.
- My first read of the flag stopped at offset 483 because I guessed the next plaintext letters as `s` and `u` (from `such` / `using`); that gave a plausible-looking `}` but cut off the last five hex characters. The correct continuation is `or ex...` / `its p...`, which moves the closing brace to offset 487 and adds `a894` to the suffix. Lesson: check the closing brace against the whole plaintext continuation, not just the flag format.

## Flag

```
idk{y0U_mU57_bE_a_m4G1c14n!_64338b18f209d89603607deeab0020ea894}
```
