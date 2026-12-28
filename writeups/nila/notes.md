# nila - misc, 100 - working ledger

## 2026-12-26 - intake

- Event: idktheCTF 2026.
- Challenge: **nila**, category `crypto`, 100 points, author `nila`, 209 solves.
- Description (verbatim): "This is one of my favorite foods, but can you figure out what it is? flag format idk{original_text}"
- Files: `chall.png` (716x656 PNG screenshot, 189490 bytes).

## Image inspection

- PNG is a macOS screenshot (iTXt XMP UserComment "Screenshot", Apple ICC profile, iDOT chunk).
- Alpha is 255 everywhere; no trailing data after IEND; image is pure grayscale.
- Visible content: caption "My favorite breakfast that I look forward to every week", a stock plate
  with fork and knife (Dreamstime watermark), and four lines of hex on the plate:
  5eb67f9f8409b9c3f / 739735633cbdf921 / 21393d0e13bd0f46 / 4b1b2a6a15ad2dc
- The four lines are one 64-character string wrapped by a proportional text box:
  5eb67f9f8409b9c3f739735633cbdf92121393d0e13bd0f464b1b2a6a15ad2dc
- 64 hex characters = 32 bytes = SHA-256 digest.

## Crack

- SHA-256 of the caption text (several case/punctuation/newline variants): no match.
- Wordlist crack over dwyl/english-words `words_alpha.txt` (370,105 words, plus capitalized
  forms): match on **brown**.
- `sha256("brown") = 5eb67f9f8409b9c3f739735633cbdf92121393d0e13bd0f464b1b2a6a15ad2dc`.
- The plate holds a hash; its original text is brown; hash + brown = hash browns (the breakfast
  from the caption).
- Online check: CrackStation (crackstation.net) lookup of the digest returns sha256 -> brown, exact
  match (screenshot: writeups/nila/assets/03-crackstation.png).

## Decision

- Flag: `idk{brown}` (the dialog asks for the original text of the hash).
- Fallback candidates if the platform rejects it: `idk{hashbrowns}`, `idk{hash_browns}`,
  `idk{hash browns}`.

## Status

- [x] derived and locally verified (SHA-256 match)
- [ ] player submission confirmed
