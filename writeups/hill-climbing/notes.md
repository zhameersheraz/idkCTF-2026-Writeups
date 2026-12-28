# Hill_Climbing - crypto, 200 - working ledger

## 2026-12-28 - intake

- Event: idktheCTF 2026.
- Challenge: **Hill_Climbing**, crypto, 200 points, 84 solves, author pork_roast/Highest-Climber.
- Handout: `ciphertext.txt` (5,574 bytes), 11 paragraphs, 4,617 letters, 43 digits.
- Description: "Will a hill climbing algorithm crack the Hill cipher? Go climb the hill to find out!"
- Flag recovered locally: `idk{y0u_c4nt_u53_h1l1_c1imb1ng_f0r_h11l_c1ph3r_dd76d36d84555c79}`.

## Statistics

- 4,617 letters = 513 * 9 = 1,539 * 3. Index of coincidence 0.03841, essentially 1/26.
- Spaces, punctuation, digits and case are preserved; only letters are encrypted.
- Flag ciphertext part: `cak{p0j_s4my_c53_z1g1_u1bcx1gz_j0z_j11y_b1mm3d_sx76k36d84555l79}`.
  Braces, underscores and digits are unchanged; `cak` -> `idk`.

## Failed attempts before the solution

- 3x3 Hill on the first sentence: first three blocks THE/HIL/LCI -> WFL/JXB/ZYZ define a candidate D, but it decrypts block 3 ERF to FJY instead of PHE. No 3x3 matrix fits the sentence.
- Constant matrices of size 2..10, row and column conventions, affine variants (A=1..26) and CBC-style chaining on differences all failed on the first-sentence guesses.
- First-sentence word guesses: "arithmetic" failed the mod-2 system; "operations" fitted blocks 0-9, then block 10 rejected "PLAINTEXTS" and "CHARACTERS" mod 13.
- Name/AES cribs were consistent with each other but conflicted with the prefix at rows 6,7; adding prefix blocks one at a time pinned the conflict to block 8 `NCRYPTBLO` (positions 78,79, the "BL" of "BLO"). `NCRYPTGRO` made every row consistent, so the word is "groups".

## Block size

- 9-letter block duplicates: 9 groups, 10 extra blocks (random collisions among 513 blocks over 26^9 are ~0).
  - WFLJXBZYZ: [0, 146, 386] -> plaintext THEHILLCI ("the Hill ci...")
  - BHUGBRNFY: [54, 121]
  - PMTVJIGHV: [59, 419]
  - QQZBSSHON: [60, 164]
  - DXJEZCGTO: [63, 183]
  - ZNFQNCQAX: [142, 260]
  - PQVNNVNXQ: [151, 170]
  - KSPUVHZOP: [216, 248]
  - ROGJAPEIV: [399, 494]
- 3-letter blocks: 84 duplicate groups, near the birthday expectation (~67 for 1,539 blocks over 17,576), so not a signal.

## Key recovery

- Model P = D C mod 26, 9x9 blocks.
- Cribs (132 known letters):
  - blocks 0-5: `THEHILLCIPHERISAPOLYGRAPHICSUBSTITUTIONCIPHERTHATUSESM` (54 letters)
  - block 6 coords 0-4: `ATRIX` (5 letters; the 10-letter word at 59-68 is omitted)
  - block 7 coords 6-8: `TOE` (3 letters)
  - block 8: `NCRYPTGRO` (9 letters)
  - pos 146: `AMERICANMATHEMATICIANLESTERSHILL` (32 letters)
  - pos 2566: `ADVANCEDENCRYPTIONSTANDARDAES` (29 letters)
- Solve each row of D mod 2 and mod 13 (rank 9 in both), combine with CRT.
- D = [[6,1,24,0,4,22,13,18,5],[6,15,7,6,1,12,6,7,8],[13,22,8,14,24,6,1,18,9],
  [8,23,12,21,9,0,17,24,19],[15,15,13,7,19,4,12,16,12],[6,6,23,6,20,3,11,12,2],
  [25,21,18,18,25,2,24,7,9],[9,19,11,6,9,16,17,19,10],[7,8,1,11,13,20,7,21,20]]
- K = D^-1 mod 26, det(K) = 25. Re-encrypting the recovered plaintext reproduces the exact ciphertext.

## Plaintext

- First sentence: "The Hill cipher is a polygraphic substitution cipher that uses matrix operations to encrypt groups of characters using the same key for every block."
- Unknown 10-letter word at 59-68 decrypts to OPERATIONS.
- Last paragraph: "Did you use hill climbing to solve this? If you did, you probably wouldn't know that the flag is idk{y0u_c4nt_u53_h1l1_c1imb1ng_f0r_h11l_c1ph3r_dd76d36d84555c79} and all lowercase."

## Artifacts

- `solve/hill-climbing/solve.py`: self-contained known-plaintext solver, prints repeated blocks, D, plaintext and flag.
- `work/hill-climbing/scr/make_figs.py`: draws `02-blocks.png` and `03-recovery.png`.
- `work/hill-climbing/scr/decrypted_exact.txt`: full plaintext with original spacing.
- `work/hill-climbing/out/run.log`: solver transcript for the terminal render.

## Status

- [x] block size 9 identified from repeated 9-letter blocks
- [x] 9x9 matrix recovered from 132 known letters, mod 2 and mod 13
- [x] full plaintext decrypted, re-encryption matches ciphertext, flag verified
- [x] solver, figures, write-up, README/CONTEXT/challenges.json updated

## Online tool path (CyberChef + dCode, added 2026-12-28)

- CyberChef has no Hill cipher operation. dCode's Hill cipher page has a Hill Decoder (known NxN matrix), a Hill Encoder, and "Matrix Calculation from Known Plaintext"; the latter worked for a 2x2 example but returned "No result" for 3x3.
- dCode's Hill decoder preserves spaces, punctuation, braces and underscores and keeps block alignment across them, but rejects digits (not in the 26-letter alphabet).
- Nine fully known blocks (0, 1, 2, 3, 4, 5, 8, 17, 18) give 9x9 matrices C and P (columns = blocks): det(C) = 1 mod 26, det(P) = 25 mod 26; K = C P^{-1} mod 26.
  - blocks 0-5: THEHILLCI PHERISAPO LYGRAPHIC SUBSTITUT IONCIPHER THATUSESM
  - block 8: NCRYPTGRO
  - block 17: NMATHEMAT, block 18: ICIANLEST (from AMERICANMATHEMATICIANLESTERSHILL at 146)
- CyberChef Find / Replace regex [0-9] -> empty: 5,574 -> 5,531 chars (43 digits removed).
- dCode Matrix Modular Inverse (mod 26) on P -> P^{-1} (verified P * P^{-1} = I mod 26).
- dCode Matrix Product C * P^{-1} -> M (entries 461..2058); M mod 26 = K (verified).
- dCode Hill Decoder: 5,531-char ciphertext, matrix M (unreduced; the decoder reduces entries mod 26), alphabet 26 let. A=0 -> plaintext with spaces/punctuation/braces/underscores, digits missing; matches plaintext minus digits exactly; flag line `idk{yu_cnt_u_hl_cimbng_fr_hl_cphr_ddddc}`.
- Overlay the unchanged digits from the ciphertext -> exact plaintext and flag `idk{y0u_c4nt_u53_h1l1_c1imb1ng_f0r_h11l_c1ph3r_dd76d36d84555c79}`.
- Evidence: `04-cyberchef.png`, `05-dcode-inverse.png`, `06-dcode-product.png`, `07-dcode-hill.png`, `08-online-flow.png`; dCode API responses in `work/hill-climbing/out/dcode_*.json`; browser scripts `work/hill-climbing/scr/dcode_*.mjs`, CyberChef URL in `cc_url.txt`.
- The solver script remains the row-wise mod 2/13 132-letter cross-check; both paths recover the same K.
