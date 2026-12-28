# Hill_Climbing - idktheCTF 2026

| Player | Team | Category |
|---|---|---|
| zham | 0xZen | Crypto |

**Flag:** `idk{y0u_c4nt_u53_h1l1_c1imb1ng_f0r_h11l_c1ph3r_dd76d36d84555c79}`

---

## 1. What we got

> Will a hill climbing algorithm crack the Hill cipher? Go climb the hill to find out!

Crypto, 200 points, 84 solves, author pork_roast/Highest-Climber. One handout, `ciphertext.txt` (5,574 bytes): eleven paragraphs of English-looking text with the spaces, punctuation and case intact, and the last paragraph carries the flag in the form `cak{...}`.

![the Hill_Climbing challenge dialog](assets/01-challenge.png)

The file has 4,617 letters and 43 digits. The digits are unchanged from plaintext (the years `1929` and `1932`, the patent number `1,845,947`, and the digits inside `cak{p0j_s4my_...}`), and the braces and underscores are untouched too, so only letters go through the cipher. The index of coincidence over the 4,617 letters is 0.0384, essentially 1/26: single-letter frequencies are completely flattened, so this is a polygraphic cipher rather than a monoalphabetic substitution.

The flag part of the last paragraph is:

```
nn cak{p0j_s4my_c53_z1g1_u1bcx1gz_j0z_j11y_b1mm3d_sx76k36d84555l79} lsm
```

`cak` has to decrypt to `idk`, and the digits sit exactly where a leetspeak flag would have them, which confirms that digits and punctuation are not encrypted.

---

## 2. First attempt: 3x3 does not fit

The natural first guess is a 3x3 Hill cipher. The first sentence has word lengths

```
3 4 6 2 1 11 12 6 4 4 6 10 2 7 6 2 10 5 3 4 3 3 5 5
```

which reads as "The Hill cipher is a polygraphic substitution cipher that uses matrix operations to encrypt groups of characters using the same key for every block." Taking only the letters and cutting them into 3-letter blocks, the first three blocks `THE HIL LCI` should map to `WFL JXB ZYZ`. Those three blocks define a candidate decryption matrix, but it decrypts the fourth ciphertext block `ERF` to `FJY` instead of `PHE`.

I tried constant matrices of size 2 to 10, both vector conventions, affine variants (the A=1..26 convention turns the map affine), and CBC-style chaining on block differences. Every one of those tests failed on my initial word guesses, and none of the 3x3 variants fitted. The block size was not going to come from guessing words alone; the clue was in the ciphertext itself.

---

## 3. The block size is 9

The first real clue is repeated blocks. 4,617 letters divide evenly by 9 (513 blocks) and by 3 (1,539 blocks). Splitting the letters into 9-letter blocks and counting duplicates gives **9 duplicate groups, 10 extra blocks**:

- `WFLJXBZYZ` at blocks 0, 146 and 386
- `BHUGBRNFY` at blocks 54 and 121
- `PMTVJIGHV` at blocks 59 and 419
- `QQZBSSHON` at blocks 60 and 164
- `DXJEZCGTO` at blocks 63 and 183
- `ZNFQNCQAX` at blocks 142 and 260
- `PQVNNVNXQ` at blocks 151 and 170
- `KSPUVHZOP` at blocks 216 and 248
- `ROGJAPEIV` at blocks 399 and 494

For 513 random blocks over 26^9 = 5,429,503,678,976 values, a birthday collision is essentially impossible, so these are real repeated plaintext blocks. All three positions of `WFLJXBZYZ` are multiples of 9, and the context at each is "the Hill ci..." (the third occurrence is in the eighth paragraph, `... dl wfl Jxbz yzshci.`, which reads "of the Hill cipher"). Blocks of 3 give 84 duplicate groups, close to the birthday expectation of about 67 for 1,539 blocks over 26^3 = 17,576 values, so the 3-letter count is just chance. The 9-letter count is far outside chance. The cipher is a **9x9 Hill cipher** with **81 key entries**.

![block size 9: the repeated 9-letter block WFLJXBZYZ at blocks 0, 146 and 386](assets/02-blocks.png)

---

## 4. Known-plaintext attack: nine full blocks

The plaintext article itself describes the weakness being used here: a dimension-n Hill cipher has n^2 key entries, and a known-plaintext attack needs about n^2 corresponding plaintext and ciphertext characters to set up linear equations. For n = 9 that is 81 known letters. The "hill climbing" in the title and description is a red herring; the flag text makes the joke explicit ("you can't use hill climbing for Hill cipher").

Write each 9-letter block as a column vector over Z_26 with A=0, ..., Z=25. Encryption is C_j = K P_j and decryption is P_j = D C_j mod 26, where D = K^-1. Put nine known blocks side by side as the columns of two 9x9 matrices C (ciphertext) and P (plaintext). Then C = K P mod 26, so

```
K = C * P^{-1}   (mod 26)
```

provided P is invertible modulo 26. I used the **nine fully known blocks** below; blocks 0-5 and 8 come from the opening sentence, and blocks 17 and 18 come from "American mathematician Lester S. Hill" (positions 146-177).

![known plaintext: nine full blocks give C and P, K = C P^-1 mod 26](assets/03-recovery.png)

The opening sentence also had two guesses to correct. The ten-letter word at letters 59-68 (blocks 6-7) was left out at first; the name and AES cribs then exposed a conflict at block 8, where the guessed `NCRYPTBLO` did not fit but `NCRYPTGRO` did, so the word is "groups", not "blocks". The omitted word later decrypted to `OPERATIONS`.

The two matrices, with rows shown and columns corresponding to blocks 0, 1, 2, 3, 4, 5, 8, 17, 18, are:

```
C =
22   4   6  16   9  19   6   0   5
 5  17  17   3  22  20   8  11  15
11   5  11   6  15  25  12   6  13
 9   0   7  10   9  14   9  14  22
23  14  13  12  21  14   2  12  18
 1  13  12   0  13  11  24  10  21
25  10  14  16  11  12  15  14  23
24  11   1  19  10  12   6  21  12
25  24   2   7  15   9  18  14  22
```

The plaintext block matrix P is:

```
P =
19  15  11  18   8  19  13  13   8
 7   7  24  20  14   7   2  12   2
 4   4   6   1  13   0  17   0   8
 7  17  17  18   2  19  24  19   0
 8   8   0  19   8  20  15   7  13
11  18  15   8  15  18  19   4  11
11   0   7  19   7   4   6  12   4
 2  15   8  20   4  18  17   0  18
 8  14   2  19  17  12  14  19  19
```

Both matrices are invertible modulo 26: **det(C) = 1 mod 26 and det(P) = 25 mod 26**. Blocks 0-8 alone were not enough, because their ciphertext block matrix has rank 7 modulo 2 (it is invertible mod 13 but not mod 2); adding blocks 17 and 18 from the name phrase fixes that. The rest of this write-up computes K = C P^-1 mod 26 with CyberChef and dCode, then decrypts the whole file with dCode's Hill decoder; the local script is kept as a cross-check and for the row-by-row mod 2 / mod 13 alternative.

---

## 5. Doing the linear algebra online

CyberChef has no Hill cipher operation. dCode has a Hill cipher tool that decrypts with a known NxN matrix, and it also has a "Matrix Calculation from Known Plaintext" form, but that form did not accept a 3x3 test (it returned "No result"), so for the 9x9 case the key recovery is split into a modular inverse and a matrix product on dCode. The steps below are all point-and-click.

### 5.1 Strip the digits in CyberChef

dCode's Hill decoder preserves spaces, punctuation, braces and underscores and keeps the 9-letter block alignment across them, but it rejects digits because they are not in the 26-letter alphabet. Removing the 43 digits with CyberChef's `Find / Replace` (regex `[0-9]`, replace with nothing) leaves a **5,531-character** ciphertext with exactly the same letter stream. The screenshot shows **5,574 bytes in and 5,531 bytes out**.

![CyberChef: Find / Replace with a regex for digits removes the 43 digits, 5,574 to 5,531 bytes](assets/04-cyberchef.png)

### 5.2 Invert P modulo 26 with dCode

In dCode's "Matrix Modular Inverse Calculator", resize the grid to 9x9, paste the 81 entries of P, set the modulus to 26, and calculate. The result panel shows P (mod 26) and its inverse P^-1, whose rows are:

```
13 15 25  0  3 13  6 22  0
 3  0  2  9  2  6  4  1 20
 4  1 16  1  7  3 17  4 20
10 18 17 24 11  4 10 24 15
15  8  0 21  3  8 10  8 23
16 20  3  3  1  1 12  9 20
25 24 24 25 18  6  2  4  2
22  2  6  0  7 15 21 10 14
11 10 19 15  3  1 19  0  3
```

![dCode Matrix Modular Inverse: P (9x9) mod 26 gives P^-1](assets/05-dcode-inverse.png)

### 5.3 Multiply C by P^-1 with dCode

In dCode's Matrix Product tool, put C in M1 and P^-1 in M2, then click "Calculate M1.M2". The product is an integer matrix **M = C * P^-1** with entries between **461 and 2058**. Since each entry is taken modulo 26 by the Hill cipher, **M mod 26 is K**. The screenshot shows C, P^-1 and the resulting product in the result panel.

![dCode Matrix Product: M = C * P^-1, entries 461 to 2058](assets/06-dcode-product.png)

Reducing the 81 entries of M mod 26 gives the encryption matrix K:

```
 8 22  0 13 19  4  3 19 14
15 20 19 19  7  4  5 11  0
 6  8 13 19  7  4 10  4 24
 1 20 19 19  7  4 13  8 17
 4  0 11  8 25  4  3  8 19
14 13 11 24  0 11 11 14 22
18 11  4 19 19  4 17 18  0
13  3 13 14 19  2 20 17 11
24  1 17  0  2 10  4 19 18
```

The reduction does not even have to be done by hand: dCode's Hill decoder reduces matrix entries modulo 26 itself (adding 26 to an entry leaves the decryption unchanged; adding 100 changes it because 102 is 24 mod 26), so the large-entry product matrix M can be pasted straight into the decoder.

### 5.4 Decrypt with dCode's Hill decoder

In dCode's Hill Decoder, paste the 5,531-character ciphertext from CyberChef, choose "I know the NxN matrix numbers/values", resize the matrix grid to 9x9 and paste M, select the 26-letter A=0 alphabet, and click "Decrypt". The result panel shows the whole plaintext with its spaces, punctuation, braces and underscores intact, except for the digits. The flag line reads **`idk{yu_cnt_u_hl_cimbng_fr_hl_cphr_ddddc}`**.

> Did you use hill climbing to solve this? If you did, you probably wouldn't know that the flag is idk{yu_cnt_u_hl_cimbng_fr_hl_cphr_ddddc} and all lowercase.

![dCode Hill Decoder: M + 5,531-character ciphertext gives the plaintext with the flag, digits missing](assets/07-dcode-hill.png)

### 5.5 Put the digits back

The digits were never encrypted, so they are identical in the ciphertext and the plaintext. The dCode output kept the braces and underscores, so inserting the digits from the ciphertext flag at the same positions gives the final flag:

```
dCode output:  idk{yu_cnt_u_hl_cimbng_fr_hl_cphr_ddddc}
ciphertext:    cak{p0j_s4my_c53_z1g1_u1bcx1gz_j0z_j11y_b1mm3d_sx76k36d84555l79}
final flag:    idk{y0u_c4nt_u53_h1l1_c1imb1ng_f0r_h11l_c1ph3r_dd76d36d84555c79}
```

![online solve path and flag reconstruction: the digits in orange are copied from the ciphertext](assets/08-online-flow.png)

Overlaying the letters of the dCode output onto the original ciphertext positions reproduces the complete plaintext, with all 43 digits, and matches the output of the attached script exactly.

---

## 6. Flag

The last paragraph decrypts to:

> Did you use hill climbing to solve this? If you did, you probably wouldn't know that the flag is idk{y0u_c4nt_u53_h1l1_c1imb1ng_f0r_h11l_c1ph3r_dd76d36d84555c79} and all lowercase.

The decrypted flag is the following 64-character string:

```
idk{y0u_c4nt_u53_h1l1_c1imb1ng_f0r_h11l_c1ph3r_dd76d36d84555c79}
```

It reads "you can't use hill climbing for Hill cipher", which matches the "all lowercase" note: every letter in the flag is lowercase, with digits and underscores.

As a cross-check, the attached script `solve/hill-climbing/solve.py` does the same attack a different way: it uses 132 known letters (the opening sentence, `AMERICANMATHEMATICIANLESTERSHILL` at letter 146 and `ADVANCEDENCRYPTIONSTANDARDAES` at letter 2566), solves each row of D = K^-1 modulo 2 and modulo 13 and combines the results with CRT. It recovers the same K, decrypts all 513 blocks, and re-encrypting the plaintext with K reproduces the 4,617-letter ciphertext exactly. The terminal capture below is that script's output; working notes are in `notes.md`.

![terminal: solver output with repeated blocks, decryption matrix, plaintext and flag](assets/09-solver.png)

---

## 7. Notes / what I learned

- CyberChef has no Hill cipher operation, but it is the right tool for the small preprocessing step: a `Find / Replace` with regex `[0-9]` removes the digits while leaving the letter stream and block alignment intact.
- dCode's "Matrix Calculation from Known Plaintext" handled a 2x2 example but returned "No result" for 3x3, so for a 9x9 Hill cipher the key recovery is done with dCode's Matrix Modular Inverse (P mod 26 -> P^-1) and Matrix Product (C * P^-1 -> M), then the Hill Decoder decrypts with M. The decoder reduces matrix entries mod 26 itself, so M does not need manual reduction.
- dCode's Hill decoder preserves spaces, punctuation, braces and underscores and keeps block alignment across them, but digits are not in the 26-letter alphabet and cause an error. That is why the digits are stripped in CyberChef and copied back from the ciphertext at the end.
- Nine full blocks are enough for the matrix route only if both C and P are invertible mod 26. Blocks 0-8 alone have rank 7 mod 2; adding blocks 17 and 18 from "American mathematician Lester S. Hill" makes det(C) = 1 and det(P) = 25 mod 26.
- The "hill climbing" wording is a decoy. The article and the flag both point at the real weakness: the map is linear, so enough known plaintext turns key recovery into linear algebra.
