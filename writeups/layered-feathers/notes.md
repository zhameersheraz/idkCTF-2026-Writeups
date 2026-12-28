# Layered Feathers - crypto, 200 - working ledger

## 2026-12-26 - intake

- Event: idktheCTF 2026.
- Challenge: **Layered Feathers**, category `crypto`, 200 points, author `Burd`, 161 solves.
- Description (verbatim): "Some feathers got lost in the sauce can you find them?"
- Files: `chall.txt` (416 bytes): one long base64 line, no newline at the end.

## Peeling the layers

- Layer 1, base64 decode -> space-separated decimal ASCII codes:
  `51 65 32 51 53 32 51 67 32 52 70 ...`
- Layer 2, decimal -> characters -> a hex string:
  `3A 35 3C 4F 33 60 46 35 5F 37 72 ...`
- Layer 3, hex -> 35 bytes of text:
  `:5<O3`F5_7r07e2H96F07`@4<0H@86H96FQ`
- Layer 4, ROT47 on that text:
  `idk~b1ud0fC_f6awheu_f1ock_wogewheu"`
  Almost readable leet: "bird of a feather flock together". The braces are `~` and `"`, and a few letters are off by +3.

## Failed attempts before the answer

- Global printable-ASCII shift: only +47 gives `idk`, and +47 is exactly the ROT47 output above, with bad braces.
- Reduced-alphabet rotations ("some feathers/letters missing"): tried removing 1 to 4 printable characters and rotating; got flag-shaped strings like `idk{b.rd-fC_f3ather_f.lck_tlgether}`, never a clean flag. Also tested contiguous ASCII ranges and common Python alphabet orderings, no match.
- XOR / addition / subtraction with themed keys (`feather`, `sauce`, `burd`, `caesar`, ...) on the hex bytes: nothing readable.
- Keyboard-layout and Atbash/ROT-N experiments on the ROT47 text: nothing.

## The sauce is Caesar dressing

- "Lost in the sauce" = lost in the Caesar (dressing). The extra layer is a Caesar shift of +3 on letters only.
- Encryption order: flag -> ROT47 -> Caesar +3 on letters.
- ROT47 is `+47 mod 94`, so it commutes with `+3 mod 94`. That is why ROT47 alone shows the flag with +3 on exactly the characters whose ROT47 image is a letter (the braces and the r/t/@/3 positions), making it look almost right.
- Decryption: shift the letters of `:5<O3`F5_7r07e2H96F07`@4<0H@86H96FQ` back by 3 -> `:5<L3`C5_7o07b2E96C07`@4<0E@86E96CN`, then ROT47 -> `idk{b1rd0f@_f3ather_f1ock_together}`.
- Forward check: `caesar_letters(rot47(flag), 3) == raw` passes.

## Decision

- Flag: `idk{b1rd0f@_f3ather_f1ock_together}`

## Status

- [x] derived and locally verified
- [ ] player submission confirmed
