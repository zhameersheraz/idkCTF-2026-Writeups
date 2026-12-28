# JPEG Quantization Seance - forensics, 300 - working ledger

## 2026-12-27 - intake

- Event: idktheCTF 2026.
- Challenge: **JPEG Quantization Seance**, forensics, 300 points, 57 solves, author zemi.
- Handout: `portrait.jpg` (2,953 bytes, 1x1 grayscale, pixel value 0).
- Description: "The image previews cleanly, but its quantization tables have a second opinion."
- Flag recovered locally: `idk{qu4nt_t4bl3s_wh1sp3r_b3tw33n_sc4ns}`.

## JPEG structure

- No EXIF, no APPn, no COM, nothing after EOI.
- 2 + 39 * (69 + 6) + 13 + 10 + 1 + 2 = 2953 bytes.
- 39 pairs of DQT (FFDB, length 0x43 = 67, info 0x00 = 8-bit table 0, 64 copies of one byte) and DRI (FFDD, 0004, interval 0008).
- Then SOF0 (8-bit, 1x1, 1 component, sampling 0x11, quant table 0), SOS (1 component, tables 0/0, Ss=0, Se=0x3f, Ah/Al=0), 1 scan byte 0x00, EOI.
- Image decodes cleanly to a single black pixel; nothing in the scan data.

## Table bytes

- 39 DQT constant bytes: `69 0d 66 1d 6c 19 2d 43 37 68 1c 28 4a 26 15 66 39 4e 26 17 64 14 27 55 0a 68 5b 2f 58 6b 58 36 69 1a 79 4d 23 50 2d`.
- Not printable as text (control bytes), so not the flag directly.
- First byte 0x69 = 'i'; consecutive XOR: 0x0d ^ 0x69 = 'd', 0x66 ^ 0x0d = 'k', 0x1d ^ 0x66 = '{' -> differential XOR.
- Decode: flag[i] = v[i] ^ v[i-1] with v[-1] = 0. Equivalently v[i] = prefix XOR of flag[0..i].
- All 39 chars: `idk{qu4nt_t4bl3s_wh1sp3r_b3tw33n_sc4ns}`; prefix XOR re-encode matches all 39 table bytes.

## Artifacts

- `solve/jpeg-quantization-seance/solve.py`: parses markers, validates 39 DQT tables of 64 equal bytes, decodes differential XOR, checks re-encode and flag. `portrait.jpg` copy next to it.
- `work/jpeg-quantization-seance/scr/make_figs.py`: draws `02-structure.png` and `03-tables.png`.
- `work/jpeg-quantization-seance/out/`: `solve_run.txt`, `run.log`, `solver_raw.png`.
- `writeups/jpeg-quantization-seance/assets/`: `01-challenge.png`, `02-structure.png`, `03-tables.png`, `04-solver.png`, `raw/`.

## Status

- [x] JPEG markers parsed, 39 constant DQT tables extracted
- [x] differential XOR -> flag, re-encode check passes
- [x] write-up, notes, solver, figures
