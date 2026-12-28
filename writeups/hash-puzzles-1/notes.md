# Hash Puzzles 1 - hash puzzles, 300 - working ledger

## 2026-12-27 - intake

- Event: idktheCTF 2026.
- Challenge: **Hash Puzzles 1**, category hash puzzles, 300 points, 95 solves, author Zemi.
- No handout files: the whole challenge is the dialog text.
- Target SHA-256: `5e90e15538b1c1985c83f6122e0452e9d4227474c2c7114a96c60c3131ad4e9c`.
- Format: `idktheCTF-2026:<nonce>`, hash over the complete ASCII string.
- Description: "I've got a hash. You've got a computer. Find the string that produces the exact SHA-256 digest below."
- Flag recovered locally: `idktheCTF-2026:19382417`.

## Dialog text (raw screenshot 485x912, card x 33..448, y 13..900)

- `idktheCTF-2026:<nonce>`
- `<nonce>` is a decimal integer between 0 and 20000000, inclusive.
- No leading zeroes are allowed, except for 0 itself.
- The hash is calculated over the complete ASCII string.
- The SHA-256 digest must match the target exactly.
- Example candidate: `idktheCTF-2026:12345` (explicitly not the solution).
- "Submit the complete string, not the hash or the program used to discover it."

## Attempts

1. First read of the small phone screenshot took the upper bound as 2,000,000.
   Sweep 0..2,000,000 with prefix `idktheCTF-2026:` -> 2,000,001 hashes, no match
   (`out/narrow_run.txt`, `out/narrow.log`).
2. Tried prefix variants over the same short range (`idkthectf-2026:`, `IDKTHECTF-2026:`,
   `idktheCTF_2026:`, `idktheCTF2026:`, `idktheCTF-2026` ...): all empty.
3. Zoomed the dialog: the bound is `20000000` (20 million, not 2 million). Format and
   example candidate confirmed at high zoom.
4. Full sweep 0..20,000,000 in Python hashlib -> match at nonce **19382417**
   (19,382,418 hashes, 74.5 s; `out/solve_run.txt`, `out/run.log`).
5. Re-check: sha256("idktheCTF-2026:19382417") = target; nonce is canonical decimal,
   0 <= n <= 20,000,000.
6. Independent check in CyberChef (SHA2, Size 256, input `idktheCTF-2026:19382417`) ->
   same digest (`out/cc_hash.png`).

## Notes

- Search space: 20,000,001 candidates (0..20000000 inclusive).
- Hit at 19,382,417 = 96.9% of the range, just below the bound, so the 2,000,000 sweep
  (first 10%) could not see it.
- SHA-256 avalanche, sample digests:
  - n=0         c6f2e5b0281ca553808c0eccd3a613f88e3915c14ba220e574fc74a5cb868952
  - n=12345     ec2d4c37ac02057df40b1618859e8e9df8fa73e2a2643bba7c750e2917bd4b33 (dialog example)
  - n=19382416  d075da28c1abc83b57ec05d96ee32dfa2f5375e39fff7c6b70753b8dc3e03058
  - n=19382417  5e90e15538b1c1985c83f6122e0452e9d4227474c2c7114a96c60c3131ad4e9c (target)
  - n=19382418  6b4faafb0c77ac14e139beab1af20803ccc50bde8e1b252c5871278cdf9b87ab
  - neighbours share 0 leading hex characters with the target.
- The answer is the preimage string, not the digest and not the script; no `idk{...}` wrapper.
- CyberChef URL quirk: the `input=` param must be unpadded base64 (CyberChef rewrites the
  URL and strips `=`); a padded/plain value can load the page with an empty input and
  show e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 (SHA-256 of "").

## Artifacts

- `solve/hash-puzzles-1/solve.py`: sweep + rule re-check; `--max N` for a shorter sweep.
- `work/hash-puzzles-1/scr/make_dialog.py`: crops/upscales the dialog, yellow box, title bar.
- `work/hash-puzzles-1/scr/make_figs.py`: draws `03-search-space.png` and `04-avalanche.png`.
- `work/hash-puzzles-1/scr/annotate_terminals.py`: yellow boxes + right-margin labels on
  `02-narrow-search.png` and `05-solver.png` (same helper as work/annotate_rest.py).
- `work/hash-puzzles-1/scr/cc_shot_hash.mjs`: CyberChef capture that waits for the 64-hex digest.
- `work/hash-puzzles-1/scr/annotate_cyberchef.py`: yellow boxes + right-margin labels on
  `06-cyberchef.png` (input string, SHA2/Size 256 recipe card, output digest).
- `work/hash-puzzles-1/out/`: `narrow_run.txt`, `narrow.log`, `narrow_raw.png`,
  `solve_run.txt`, `run.log`, `solver_raw.png`, `cc_hash.png`.
- `writeups/hash-puzzles-1/assets/`: `01-challenge.png`, `02-narrow-search.png`,
  `03-search-space.png`, `04-avalanche.png`, `05-solver.png`, `06-cyberchef.png`, `raw/`.

## Status

- [x] dialog parsed, target digest and rules confirmed at high zoom
- [x] too-short 2,000,000 sweep recorded as the failed attempt
- [x] full sweep -> nonce 19382417, digest matches
- [x] rule re-checks in solver + CyberChef verification
- [x] write-up, notes, solver, figures
- [x] 06-cyberchef.png annotated with yellow boxes + labels (input, SHA2 recipe, output)
- [x] write-up revised: loop-counter explanation of where 19382417 comes from (04-avalanche.png
      has an iteration column), highlighted terminal renders, clearer section 4
