# The Grass is not Green - misc/forensics, 200 - working ledger

## 2026-12-27 - intake

- Event: idktheCTF 2026.
- Challenge: **The Grass is not Green**, misc/forensics, 200 points, 65 solves, author Velta.
- Description: "All you need is a shift in perspective!" plus a Google Drive folder link.
- Player supplied the confirmed flag: `idk{Th3_sK7_15_N0t_8Lu3}` = "The sky is not blue".

## Handout

- Drive folder 1JvdYDV3DfKCK1WJncLFMy6cgNE962Ctk contains `IMG_1483.png` (1,956,124 bytes, 994x1317 RGB PNG).
- Image: suited figure with two CDs as head on a spindle, small running men in suits and yellow hard hats, grass hill, blue sky, space/nebula at the top.
- PNG chunks: 62, only IHDR/IDAT/IEND; no text chunks, no bytes after IEND, no unused zlib data, all scanline filters 0; 84,155 distinct colours.

## Attempts

- Channel views R/G/B, differences R-G, G-B, R-B and absolute values, HSV H/S/V: no text.
- Bit planes 0..7 and LSB streams in several channel orders: no flag prefix, ordinary dither.
- Channel swaps (RB, RG, GB), negative, hue rotations 60/90/120/180: no text.
- Anaglyph check: block-matching disparity R/B, R/G, G/B is 0 nearly everywhere.
- Autostereogram check: horizontal self-correlation has no secondary peak.
- Squash (vertical/horizontal), rotate 90/270, blur and downscale: no hidden lettering.
- Zoom on CD labels: only the DVD logo.

## Observation

- Sky pixel is `#3E8BD9` (blue) and grass is `#6E7F31` (green) in the file, which is what the title and the flag say they are not. Flag text reads "the sky is not blue".

## Flag

- `idk{Th3_sK7_15_N0t_8Lu3}`

## Status

- [x] handout fetched and inspected
- [x] container/channel/stereo/perspective checks
- [x] write-up and notes
