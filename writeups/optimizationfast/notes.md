# optimizationfast - rev, 500 - working ledger

## 2026-12-27 - intake

- Event: idktheCTF 2026.
- Challenge: **optimizationfast**, rev, 500 points, 128 solves, created by pork_roast/Highest-Climber.
- Description (verbatim): "This challenge is about a marvelous, animated, revolutionary, gargantuan, obscure, legendary, unforgettable, and spectacular neighborhood."
- Initials: M A R G O L U S -> Margolus neighborhood (block cellular automata, Critters).
- Handouts: `optimizationfast` (18592 bytes, x86-64 ELF PIE, stripped, heavy SSE) and `output.txt` (128 hex chars = 64 bytes).
- Copies: `work/optimizationfast/art/`, `solve/optimizationfast/`.

## Binary (stripped, vectorized)

- `.dynsym`: printf, fgets, memmove, sprintf, stdin. `.rodata`: `Enter flag: `, `%s`, `%02x`.
- `_start` 0x1080 -> main 0x1169 (same wrapper) -> scramble 0x14b0.
- 0x1400 F(bits): boolean function of the 64-bit shift register (taps at bit indices 0,3,6,8,9,10,12,16,23,25,31,32,35,36,45,47,50,51,55,60,61,62,63;
  bit 63 enters only as a final XOR -> LFSR step invertible).
- scramble:
  - Part A: b = 0..6: qword at state[3+8b : 11+8b] (little-endian), bits MSB-first;
    n_b = ((2b ^ b ^ 0x51) * 0xfa6e) ^ 0x7b8 = [5192566, 5255300, 5577946, 5385120, 5963342, 6026204, 5833378];
    repeat: fb = F(bits); shift bits right (memmove bits+1, bits, 63); bits[0] = fb; write qword back.
  - Part B: same bit-LFSR on the qword from bytes [0,1,2,0x3b,0x3c,0x3d,0x3e,0x3f], 0x561268 = 5640808 steps.
  - Part C: 64 bytes -> 64x8 grid of bits (row r = bits of state[r], MSB first);
    Critters with Margolus neighborhood for 0x15100 = 86272 steps:
    step t uses offset cl = t & 1; blocks at rows (2i+cl, 2i+cl+1) mod 64, cols (2j+cl, 2j+cl+1) mod 8;
    rule on (a,b,c,d): s=a+b+c+d; if s==2 nothing; else flip all four, and if s==3 also swap a<->d, b<->c;
    grid -> 64 bytes (SSE packing); output = hex(state).

## Solve

- Inverse: CA inverse (reverse steps, inverse rule: if s==2 nothing; else swap if s==1, then flip), then part B inverse,
  then part A inverse (b = 6..0).
- LFSR inverse step: old bits 0..62 = new bits 1..63; old bit 63 = new bit 0 ^ F(old with bit 63 = 0).
- Total LFSR inverse steps: 39,233,856 + 5,640,808 = 44,874,664; CA 86,272 steps x 128 blocks (numpy, ~12 s).
- Solver `solve/optimizationfast/solve.py`: ~313 s in CPython (LFSR loop ~7 us per step).
- Cross-checks (unicorn emulation, work/optimizationfast/scr/emu*.py):
  - F translation (f1400.py) matches emulated 0x1400 on random bit arrays;
  - model.forward == emulated scramble for patched small counts (1,1,1), (2,1,1), (1,2,1), (1,1,2), (3,5,7);
  - real part A counts read from the emulated binary match the formula;
  - forward model on the flag reproduces output.txt (verify_model.py).
- Result (64 chars): `idk{Th15_1s_T00_f4St_F0r_m3_8ut_h0W_Ab0ut_Y0u_cd1a8ee7fcae02f53}`

## Status

- [x] flag recovered and verified (forward model == output.txt; model validated against the binary)
- [ ] player submission confirmation pending
- [x] writeup: writeups/optimizationfast/Optimizationfast.md
- [x] evidence: 01-challenge.png, 02-solver.png, 03-feedback.png, 04-partab.png, 05-ca.png, 06-verify.png
