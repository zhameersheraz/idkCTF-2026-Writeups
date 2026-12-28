# Personal_Bombe - crypto, 200 - working ledger

## 2026-12-28 - intake

- Event: idktheCTF 2026.
- Challenge: **Personal_Bombe**, crypto, 200 points, 67 solves, author pork_roast/Highest-Climber.
- Handout: `ciphertext.txt` (3,137 bytes), 5 paragraphs, 2,608 letters, 30 digits.
- Description: "I just got my hands on a beautiful Enigma machine from a German army veteran. Unfortunately, half of the plugboard cables were lost over the years."
- Flag recovered locally: `idk{m0dern_c0mput3r5_4r3_b3t73r_7h4n_b0mbe5_f46eb5bd4bf1dc1d3ce}`.

## Statistics

- 2,608 letters in 5 paragraphs; 30 digits; spaces, punctuation, digits and case preserved; only letters are encrypted.
- Ciphertext IC 0.03858 (flat, essentially 1/26).
- Enigma no-self-encryption holds: zero positions where plaintext letter equals ciphertext letter.
- Tail cribs: `pfi` -> `idk`; `wqv vro xlmitdupg` -> `and all lowercase`; `ul wqx 20sf fxgqmka` -> `in the 20th century`; `mv xcigoxfek xmrkafkr, pxnbqkhamx, isk shulryg vlaxfhwrsrjjay` -> `to safeguard business, diplomatic, and defense correspondence`.

## Solution (settings provided by the player, verified here)

- Enigma I, rotor order II, V, I (left to right); reflector C.
- Core offsets (left, middle, right) = 2, 5, 13 (C, F, N).
- Window positions (left, middle, right) = 0, 17, 0 (A, R, A); the left window is a gauge choice.
- Ring settings = window - core offset mod 26 = 24, 12, 13 (Y, M, N).
- Plugboard: HI CL BM ST EG (5 cables = 10 letters swapped; half of the original 10 cables).
- IC: ciphertext 0.0386; unsteckered decryption with the true rotors 0.0474; final plaintext 0.0654.
- Random IC for 2,608 letters: mean 0.03846, std 0.000104; the initial hit 0.0407 is about 21 sigma above noise.
- Re-encrypting the plaintext with the key reproduces the exact 2,608-letter ciphertext.

## Failed attempts before the flag

- Guessed a crib at letters 78-103 as `THEFIRSTUSEDINTHETHCENTURY` (actual text: `during the first half of the 20th century`) and ran bombe/menu scans over rotor orders I-V and reflectors B/C (with and without double-stepping); zero consistent configs. The wording was wrong, not the Enigma model.
- Guessed the phrase at letters 104-156 as `TOSAFEGUARDMILITARYDIPLOMATICANDWARTIMECOMMUNICATIONS` (actual: `to safeguard business, diplomatic, and defense correspondence`); again zero consistent configs. The exact wording mattered for the menu.
- The successful path was the player's IC-based brute force over rotor orders/reflectors/starting positions, ignoring the plugboard; then ring/position refinement and a greedy 5-cable plugboard search.

## Plaintext

- First paragraph: "operating as an electromechanical encryption tool, the enigma device was engineered during the first half of the 20th century to safeguard business, diplomatic, and defense correspondence. throughout world war ii, every division of the german armed forces relied heavily on this technology. because its security was widely trusted, nazi germany used the device to encode its highest level of classified intelligence."
- Last paragraph: "you don't have your own personal bombe, do you? if you did, you'd know the flag is idk{m0dern_c0mput3r5_4r3_b3t73r_7h4n_b0mbe5_f46eb5bd4bf1dc1d3ce} and all lowercase."

## Artifacts

- `solve/personal-bombe/solve.py`: self-contained Enigma I solver, prints key, IC values, plaintext and flag, verifies re-encryption.
- `work/personal-bombe/scr/enigma_ref.py`, `enigma_fast.py`, `scan_crib.py`, `bombe_scan.py`, `bombe_scan_nodouble.py`, `verify_candidates.py`, `run_bombe_*.py`: Enigma simulator and attempted crib scans.
- `work/personal-bombe/scr/make_figs.py`: draws `02-enigma.png` and `03-ic.png`.
- `work/personal-bombe/out/run.log`, `solve_run.txt`, `plaintext.txt`.
- `writeups/personal-bombe/assets/`: `01-challenge.png`, `02-enigma.png`, `03-ic.png`, `04-solver.png`, `raw/`.

## Status

- [x] settings verified, full plaintext decrypted, flag verified
- [x] solver, figures, write-up, README/CONTEXT/challenges.json updated
