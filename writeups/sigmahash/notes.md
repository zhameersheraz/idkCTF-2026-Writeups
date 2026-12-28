# SigmaHash - rev, 500 - working ledger

## 2026-12-27 - intake

- Event: idktheCTF 2026.
- Challenge: **SigmaHash**, rev, 500 points, 109 solves, author Qu1ck5h0t.
- Link: https://scratch.mit.edu/projects/1169326692/
- Player supplied the confirmed flag: `idk{d4mn_5cr4tch_R3_1s_he11_o7!}`.

## Project

- API metadata from https://api.scratch.mit.edu/projects/1169326692 gives project_token; project.json fetched from https://projects.scratch.mit.edu/1169326692?token=... (234,596 bytes, 9 targets).
- Costumes: Information ("password is in 4 parts ... part1_part2_part3_part4"), Flag ("Your AES encrypted flag is: 967A749C3A81A180D27C9A238543263AC3A670FC264BBB702C30724D324B7524. The four parts are hashed key bits.").
- cancel sprite block comment decoy: idk{1f_y0u_5ubm1t_th1s_u_BANNED}.
- GetFlag sprite: keyboard input list, max 16 chars, '-' deletes.
- NewHash: sigmahash -> todec (decimal ASCII of each char concatenated) -> broadcast hash.
- Funcs: decode decimal ASCII, initialize and absorb, mix 25, finish hex.
  - h1=608135816 (0x243F6A88), h2=2654435769 (0x9E3779B9)
  - absorb: h1 = (h1^byte)*2246822507 mod 2^32; h2 = rotl(h2^h1,11)*3266489909 mod 2^32; after loop h1 ^= len
  - mix x25: h1 = ((h1^h2)*2246822507 + k) mod 2^32; h2 = (rotl(h2^h1,13)*3266489909 + 0x9E3779B9) mod 2^32
  - finish: v = ((h1 ^ rotl(h2,17)) << 16) | (h2 & 0xffff), 12 hex digits (48 bits).
- Saved state: bytes list = [102,110,100,122,105,117,116,51] = "fndziut3", decimal string 10211010012210511711651.
- Four 48-bit part hashes = 192 bits = AES-192 key for the 32-byte ciphertext.

## Flag

- `idk{d4mn_5cr4tch_R3_1s_he11_o7!}`

## Status

- [x] project fetched and parsed, costumes read, hash reconstructed from blocks
- [x] write-up and notes
