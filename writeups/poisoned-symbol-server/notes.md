# poisoned symbol server - rev, 300 - working ledger

## 2026-12-27 - intake

- Event: idktheCTF 2026.
- Challenge: **poisoned symbol server**, rev, 300 points, 23 solves, author zemi.
- Handouts: `binary.bin` (315 bytes), `symbols.map` (1,292 bytes, 38 lines).
- Description: "The symbol map is helpful in exactly the way a malicious symbol server would be helpful. Hints: - "Parse the block table before trusting the function names.""
- Player supplied the confirmed flag and path: `idk{symb0ls_c4n_b3_s0c14l_3ng1n33r1ng}`.

## symbols.map (the trap)

- 38 lines: `<addr> validate_<xor|add|rol>_block_h<4 hex>`; addresses 0x1000..0x14a0 step 0x20.
- The `_h` suffix is unique per line but is not a CRC32 or MD5 prefix of the name or address (tested): red herring.
- Every name is wrong: compared with the block table in binary.bin, claimed type agrees 0/38.
- Trusting the map (xor: a^b, add: b-a, rol: ror(b,a)) gives gibberish, 11/38 printable chars.

## binary.bin layout

- 315 bytes = 11-byte header + 38 x 8-byte records.
- Header: `50 53 59 4d 31` = `PSYM1`; byte 5 = 0x26 = 38 records; bytes 6..10 = `00 44 ee 9f ca` (reserved).
- Record: addr uint32 LE | type (0 XOR, 1 ADD, 2 ROL) | a | b | pad (always 0x00).
- Sorted by address 0x1000..0x14a0 step 0x20; types cycle 2,1,0 (13 ROL, 13 ADD, 12 XOR).

## Decode

- type 0 XOR: c = a ^ b
- type 1 ADD: b = (a + c) & ff -> c = (b - a) & ff
- type 2 ROL: b = rol(c, a) -> c = ror(b, a)
- First blocks: 0x1000 ROL a=01 b=d2 -> ror(d2,1)=69 'i'; 0x1020 ADD a=cb b=2f -> 64 'd'; 0x1040 XOR a=f5 b=9e -> 6b 'k'.
- All 38 blocks decoded -> `idk{symb0ls_c4n_b3_s0c14l_3ng1n33r1ng}`; re-encoding each char with the same table reproduces b for all 38.

## Artifacts

- `solve/poisoned-symbol-server/solve.py`: parses binary.bin, compares symbols.map, decodes the 38 blocks, prints the table, re-encode check and flag. `binary.bin` and `symbols.map` copies next to it.
- `work/poisoned-symbol-server/scr/make_figs.py`: draws `02-format.png` and `03-table.png`.
- `work/poisoned-symbol-server/out/`: `solve_run.txt`, `run.log`, `solver_raw.png`.
- `writeups/poisoned-symbol-server/assets/`: `01-challenge.png`, `02-format.png`, `03-table.png`, `04-solver.png`, `raw/`.

## Status

- [x] block table parsed, symbol map confirmed poisoned (0/38 agree)
- [x] all 38 blocks decoded, re-encode check passes, flag verified
- [x] write-up, notes, solver, figures
