# optimization0 - rev, 100 - working ledger

## 2026-12-27 - intake

- Event: idktheCTF 2026.
- Challenge: **optimization0**, rev, 100 points, 265 solves, created by pork_roast/Highest-Climber.
- Description (verbatim): "Reversing this is as simple as 0, 1, 2, 3!"
- Handouts: `optimization0` (16152 bytes, x86-64 ELF, PIE, dynamically linked, not stripped, GCC 14.2.0 Debian)
  and `output.txt` (128 hex chars = 64 bytes).
- Copies: `work/optimization0/art/{optimization0,output.txt}`, `solve/optimization0/{optimization0,output.txt}`.

## Binary

- `.symtab` functions: `main` @ 0x1159 (182 bytes), `scramble` @ 0x120f (111 bytes). Imports: printf, fgets, sprintf.
- `.rodata` @ 0x2000: `\x01\x00\x02\x00Enter flag: \x00%s\x00%02x\x00`; strings `main.c`, `scrambler0.c`.
- `main`: zeroes 65 bytes at rbp-0x50; printf("Enter flag: "); fgets(buf, 0x41, stdin); scramble(buf, out @ rbp-0xe0); printf("%s", out).
- `scramble(in, out)`: for i = 0..63: c = in[i] ^ (uint8)i; sprintf(out + 2*i, "%02x", c).
- So output.txt = hex(flag[i] XOR i), i = 0..63. Key = index sequence 0, 1, 2, 3, ... (the description).
- "optimization0" = -O0 build: all locals on the stack, straightforward loop.

## Solve

- Inverse: raw = bytes.fromhex(output.txt); flag = bytes(c ^ i for i, c in enumerate(raw)).
- Solver `solve/optimization0/solve.py`: reads its own output.txt copy, decodes, checks 64 bytes, re-encodes to verify.
- Result (64 chars): `idk{7H47_W45_C0mP13731y_uN0P7!M!z3d_097c3079732b0815c032eae8fb4}`

## Status

- [x] flag recovered (solver self-check: re-encoded output equals output.txt)
- [ ] player submission confirmation pending
- [x] writeup: writeups/optimization0/Optimization0.md
- [x] evidence: 01-challenge.png (annotated dialog), 02-solver.png (terminal render), 03-disasm.png (capstone disasm render)
