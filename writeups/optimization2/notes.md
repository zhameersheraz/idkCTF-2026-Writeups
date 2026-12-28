# optimization2 - rev, 200 - working ledger

## 2026-12-27 - intake

- Event: idktheCTF 2026.
- Challenge: **optimization2**, rev, 200 points, 187 solves, created by pork_roast/Highest-Climber.
- Description (verbatim): "I've saved so much time through compiler optimization. I've saved so much memory through stripping. But you're going to spend so much time because of it."
- Handouts: `optimization2` (14496 bytes, x86-64 ELF, PIE, **stripped**, no .symtab) and `output.txt` (128 hex chars = 64 bytes).
- Copies: `work/optimization2/art/{optimization2,output.txt}`, `solve/optimization2/{optimization2,output.txt}`.

## Binary (stripped, optimized)

- `.dynsym`: printf (sym 3), fgets (4), memmove (6), sprintf (7), stdin (10), __libc_start_main (1), __cxa_finalize (9).
  PLT: 0x1030 printf, 0x1040 fgets, 0x1050 memmove, 0x1060 sprintf. `.rodata`: `Enter flag: `, `%s`, `%02x`.
- `_start` 0x1080 loads main = 0x1169; `main` (0x1169) = fgets(buf,0x41,stdin) -> scramble(buf,out) at 0x12f0 -> printf("%s",out).
- `0x1220` create_bitarray64: 64 bits MSB first into 8? no, 64 bytes (0x40).
- `0x1260` convert_bitarray64: pack 64 bits MSB first.
- `0x12a0` mix(state[64]): for i=0..63: d = XOR_{j!=i} state[j] (in place, current values); state[i] += rol8(d,1) (mod 256).
- `0x12f0` scramble: for word b = 0..7 (state[8b:8b+8], little-endian u64):
    1. mix(state)
    2. w = word; repeat n1: w = w*0xc5 + 0xa9 (mod 2^64); word = w
    3. mix(state)
    4. bits = 64 bits of word (MSB first); repeat n2: fb = XOR bits[13,21,34,35,43,45,51,63];
       memmove(bits+1, bits, 63); bits[0] = fb; word = pack(bits)
  counts: r9 starts 0 += 0x71edd, r10 starts 0 += 0x38de82 per word;
    n1 = ((r9) ^ 0x30f9) & 0xfffff; n2 = ((r10) ^ 0x5bd1) & 0xfffff
  counts per word: [(12537,23505),(470564,558419),(920899,124629),(355438,704599),(805773,205273),(240296,787291),(690647,355549),(125170,937567)]
  output = hex(state[64]).
- LFSR in word terms: w = (parity(w & FEED) << 63) | (w >> 1), FEED = bits {50,42,29,28,20,18,12,0} (taps counted from MSB).

## Solve

- Invert in reverse: for b = 7..0: undo LFSR (n2 steps, GF(2) matrix power of the inverse step), mix_inv, undo affine
  (n1-th power of x -> 0xc5 x + 0xa9, then inverse affine), mix_inv.
- mix_inv: i = 63..0, state[i] -= rol8(XOR_{j!=i} state[j], 1).
- Solver `solve/optimization2/solve.py`: self-checks forward(flag)==raw and inverse(forward(raw))==raw.
- Result (64 chars): `idk{G3tT1ng_f4stEr_f0R_m3_4nd_S10w3r_For_y0U_7cb495cd50e9082f15}`
- Disasm helper `work/optimization2/scr/disasm.py [mix scramble bitarray main]` (labels by address, stripped binary).

## Status

- [x] flag recovered (solver self-check passes)
- [ ] player submission confirmation pending
- [x] writeup: writeups/optimization2/Optimization2.md
- [x] evidence: 01-challenge.png (annotated dialog), 02-solver.png, 03-mix.png, 04-scramble.png (terminal renders)
