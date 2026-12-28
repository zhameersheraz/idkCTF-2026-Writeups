# Mystical Magic Number - misc, 100 - working ledger

## 2026-12-26 - intake

- Event: idktheCTF 2026.
- Challenge: **Mystical Magic Number**, category `crypto`, 100 points, author `Anna`, 200 solves.
- Description (verbatim):

      I made an application for certain powers to a certain Mason. He told me he accepted my
      application but wanted to test me, and sent this strange file.

      No clue what to do with it!

      ...huh? What's this? Another file? Maybe I could use it in decoding his message

- Files: `glevwix.txt` (67 bytes), `secret.txt` (311 bytes). Saved in `art/` and in
  `solve/mystical-magic-number/`.

## Observations

- `secret.txt` uses 66 distinct characters; `glevwix.txt` uses 67 distinct characters and every
  character in it appears exactly once (IC = 0.0). It is a permutation, not a message: a custom
  digit alphabet of size 67.
- The two files share the same 67-character set; the only character missing from `secret.txt`
  is `E`.
- `=` and `~` appear in the middle of the strings and at arbitrary positions mod 4, so they are
  alphabet characters, not base64 padding.

## Hypotheses and tests

- Base64 / base85: rejected. 66-67 symbols do not fit a 64- or 85-character alphabet; base85 of
  `secret[1:]` gave 248 high-entropy bytes.
- Vigenère / XOR with `glevwix.txt` as a repeating key: rejected (gibberish).
- Base-67 with the ASCII-sorted alphabet: rejected (high-entropy bytes).
- **Base-67 with `glevwix.txt` as the digit table (kept):** number the characters of `glevwix.txt`
  0..66 in order; each character of `secret.txt` is a digit. `n = n*67 + digit` over all 311
  digits, then big-endian bytes -> 236 bytes of ASCII text (see `out/run.log`).

## Decoded message

    You thought I'd actually accept your pathetic application? Think again! I'd be surprised if
    you even managed to decode this; you don't seem like the type who knows much. Even if you
    did, I don't want you. idk{cuSt0m_ch4r53t_n_b4s3_ftw!}

## Decision

- Flag: `idk{cuSt0m_ch4r53t_n_b4s3_ftw!}`. Verified locally: the decoded bytes are readable UTF-8
  text and the flag sits inside the `idk{...}` wrapper.

## Status

- [x] derived and locally verified
- [ ] player submission confirmed
