# Laurel_Wreath - crypto, 100 - working ledger

## 2026-12-26 - intake

- Event: idktheCTF 2026.
- Challenge: **Laurel_Wreath**, category `crypto`, 100 points, author `pork_roast/Highest-Climber`, 146 solves.
- Description (verbatim): "I remember seeing a laurel wreath somewhere. Who wore it?"
- Files: `ciphertext.txt` (65 bytes):

      lgn{1_V4z_Mxo1x5_F4h5du_z1Wk_7kH_o4xu31_zu3d7k!_2d1i96hegd3g4f6}

## Solve

- Laurel wreath -> Julius Caesar -> Caesar cipher.
- `lgn` -> `idk` is a shift of -3, so decrypt with Caesar shift -3.
- Plaintext: `idk{1_S4w_Jul1u5_C4e5ar_w1Th_7hE_l4ur31_wr3a7h!_2a1f96ebda3d4c6}`
- Verified in CyberChef: `ROT13` operation with Amount -3 (lower and upper case on), output is the flag.

## Decision

- Flag: `idk{1_S4w_Jul1u5_C4e5ar_w1Th_7hE_l4ur31_wr3a7h!_2a1f96ebda3d4c6}`

## Status

- [x] derived and locally verified
- [ ] player submission confirmed
