# unlucky sevens - crypto, 400 - working ledger

## 2026-12-27 - intake

- Event: idktheCTF 2026.
- Challenge: **unlucky sevens**, crypto, 400 points, 160 solves, author zemi.
- Handout: `message.txt` (448 bytes): 8 lines x 7 space-separated groups x 7 digits, only `6` and `7`.
- Description: "Some sevens were never meant to be trusted. Good thing luck corrects itself. But bad luck always leaves a trail."
- Player supplied the confirmed flag and path: `idk{h4mm1ng_7s_ar3_lucky_6s}`.

## Handout facts

- 56 groups of 7 digits = 392 bits. Mapping `6 -> 0`, `7 -> 1` gives 56 seven-bit words.
- First line: 1000000 0001100 0001000 0010101 1100001 1110001 1001000 = 64 12 8 21 97 113 72.
- Not ASCII: low weights, control characters, 36 distinct values, no 0 or 127.
- 392 = 56 x 7 and 56 x 4 = 224 bits = 28 bytes = flag length; flag hint `h4mm1ng_7s_ar3_lucky_6s` names Hamming(7,4).

## Dead ends before the solution

- Direct readings as 7/8-bit ASCII at all offsets, orders and matrix shapes: no text.
- 7-segment display, classical ciphers, repeating-key XOR with thematic keys, base-6/7/8/10/16 readings: no.
- Hamming(7,4) decoding assuming the decoded nibbles are the flag text: tried all 30 distinct Hamming(7,4) codes, both polarities, both nibble packings and natural block orders against the known `idk{` prefix, and minimised total distance over all 20,160 linear nibble maps per code. No signal, because the decoded data is XOR ciphertext, not plaintext.

## Solution

- Standard Hamming(7,4): positions 1..7 from the MSB, parity at 1, 2, 4, data at 3, 5, 6, 7.
- Syndrome = XOR of the positions of all 1 bits. All 56 words have a nonzero syndrome: exactly one flipped bit per word. Flip the bit at position `syndrome`.
- Data nibble = bits at positions 3, 5, 6, 7 (MSB first).
- First four words: 7666666 -> syn 1 -> 0000000 -> 0; 6667766 -> syn 1 -> 1001100 -> 4; 6667666 -> syn 4 -> 0000000 -> 0; 6676767 -> syn 1 -> 1010101 -> d.
- 56 nibbles MSB-first -> 28 bytes: `040d184c1c460c045d1d46325e00681500523600064206102c01070f`.
- Syndrome trail (56 error positions): `11414755613277516255566112176166411652611112435424642434`; histogram {1: 15, 2: 7, 3: 3, 4: 9, 5: 8, 6: 10, 7: 4}.
- XOR layer: repeating key `mis7trails!` (11 bytes). Recovered from known plaintext: `ct[0:4] ^ "idk{"` = `mis7`; `ct[4:11] ^ "h4mm1ng"` = `trails!`. The key repeats as `mis7trails!mis7trails!mis7tr`.
- XOR -> `idk{h4mm1ng_7s_ar3_lucky_6s}`. The key was not derived from the error positions, though the "trail" hint probably intends that.

## Artifacts

- `solve/unlucky-sevens/solve.py`: decodes all 56 words, prints the syndrome trail, ciphertext, key and flag, checks the flag. `message.txt` copy next to it.
- `work/unlucky-sevens/scr/make_figs.py`: draws `02-words.png`, `03-hamming.png`, `05-chain.png`.
- `work/unlucky-sevens/out/`: `solve_run.txt`, `run.log`, `solver_raw.png`, earlier exploratory grids.
- `writeups/unlucky-sevens/assets/`: `01-challenge.png`, `02-words.png`, `03-hamming.png`, `04-solver.png`, `05-chain.png`, `raw/`.

## Status

- [x] Hamming(7,4) decode of all 56 words (56/56 single-bit errors corrected)
- [x] ciphertext -> XOR with mis7trails! -> flag, verified
- [x] write-up, notes, solver, figures
