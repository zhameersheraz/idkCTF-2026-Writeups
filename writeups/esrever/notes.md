# esrever - misc, 100 - working ledger

## 2026-12-26 - intake

- Event: idktheCTF 2026.
- Challenge: **esrever**, category `crypto`, 100 points, author `pork_roast/Highest-Climber`, 228 solves.
- Description (verbatim): ".desrever fo dnik siht ton tub ,desrever s'ti"
- Files: `ciphertext.txt` (65 bytes, one line):

      rwp{Z_g0_A_4mw_a_G0_z_yu0wvu3u75yuzv9yzy3u738483y200wux71y30742}

## Solve

- The description reversed is: "it's reversed, but not this kind of reversed." So the ciphertext is
  not string-reversed; the other kind of reversed is a reversed alphabet (Atbash: a<->z, b<->y, ...).
- Atbash of the ciphertext gives:
  `idk{A_t0_Z_4nd_z_T0_a_bf0def3f75bfae9bab3f738483b200dfc71b30742}`
- The body starts with "A_t0_Z_4nd_z_T0_a" = "A to Z and z to a", which describes Atbash itself.
- Verified in CyberChef: recipe `Atbash Cipher`, input the ciphertext, output the flag (full window
  screenshot in `writeups/esrever/assets/02-cyberchef.png`, Operations panel visible).

## Decision

- Flag: `idk{A_t0_Z_4nd_z_T0_a_bf0def3f75bfae9bab3f738483b200dfc71b30742}`

## Status

- [x] derived and locally verified
- [ ] player submission confirmed
