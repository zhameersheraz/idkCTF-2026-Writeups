# optimization1 - rev, 100 - working ledger

## 2026-12-27 - intake

- Event: idktheCTF 2026.
- Challenge: **optimization1**, rev, 100 points, 219 solves, created by pork_roast/Highest-Climber.
- Description (verbatim): "Time for some... pie? PIE? Pi? I forgot."
- Handouts: `optimization1` (16232 bytes, x86-64 ELF, PIE, dynamically linked, not stripped)
  and `output.txt` (128 hex chars = 64 bytes).
- Copies: `work/optimization1/art/{optimization1,output.txt}`, `solve/optimization1/{optimization1,output.txt}`.

## Binary

- `.symtab` functions: `main` @ 0x1169 (182 B), `scramble` @ 0x1297 (166 B), `create_bitarray` @ 0x1220 (55 B),
  `convert_bitarray` @ 0x1257 (64 B). Imports: printf, fgets, sprintf. `.rodata`: `Enter flag: `, `%s`, `%02x`.
- `main`: same wrapper as optimization0: fgets(buf, 0x41, stdin) -> scramble(buf, out) -> printf("%s", out).
- `create_bitarray(c, bits)`: bits[k] = (c >> (7-k)) & 1 for k=0..7 (MSB first).
- `convert_bitarray(bits)`: sum(bits[k] << (7-k)) (MSB first).
- `scramble(in, out)`: for each of the 64 input bytes: create_bitarray(in[i], bits); then
  new[0]=bits[7], new[1]=bits[1], new[2]=bits[4], new[3]=bits[0], new[4]=bits[2], new[5]=bits[3],
  new[6]=bits[5], new[7]=bits[6]; sprintf(out+2i, "%02x", convert_bitarray(new)).
- Permutation P (output bit position k, 0 = MSB, takes input bit P[k]): [7, 1, 4, 0, 2, 3, 5, 6].

## Solve

- Inverse: for each ciphertext byte y: bits c = bits_of(y); build b with b[P[k]] = c[k]; flag byte = byte_of(b).
  (In the solver: INV[in_pos] = out_pos, then permute(bits_of(y), INV).)
- Solver `solve/optimization1/solve.py`: reads its own output.txt copy, decodes, checks 64 bytes, re-encodes with P
  and asserts it equals output.txt.
- Result (64 chars): `idk{D1d_y0U_n0t1C3_pi_1n_th3_p3rMu7A7i0n?_77d1989bea50162ae46b3}`

## Status

- [x] flag recovered (solver self-check: forward permutation reproduces output.txt)
- [ ] player submission confirmation pending
- [x] writeup: writeups/optimization1/Optimization1.md
- [x] evidence: 01-challenge.png (annotated dialog), 02-solver.png (terminal render), 03-disasm.png (capstone render)
