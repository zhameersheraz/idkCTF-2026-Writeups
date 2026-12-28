# optimization3 - rev, 300 - working ledger

## 2026-12-27 - intake

- Event: idktheCTF 2026.
- Challenge: **optimization3**, rev, 300 points, 161 solves, created by pork_roast/Highest-Climber.
- Description (verbatim): "Everyone knows Rivest because of RSA. A little known paper from 2001 helped me write this challenge."
- Paper: R. L. Rivest, "Permutation Polynomials Modulo 2^w", Finite Fields and Their Applications 7(2), 2001:
  P(x) = a0 + a1 x + ... + ad x^d is a permutation mod 2^w (w >= 2) iff a1 odd, sum of even-degree coeffs even,
  sum of odd-degree (>= 3) coeffs even.
- Handouts: `optimization3` (14488 bytes, x86-64 ELF PIE, stripped) and `output.txt` (128 hex chars = 64 bytes).
- Copies: `work/optimization3/art/`, `solve/optimization3/`.

## Binary (stripped)

- `.dynsym`: printf, fgets, sprintf, stdin. `.rodata`: `Enter flag: `, `%s`, `%02x`.
- `_start` 0x1080 -> main 0x1169 (same wrapper: fgets(buf,0x41,stdin) -> scramble 0x13d0 -> printf("%s",out)).
- 0x1220 mix(state[64]): for i=0..63: d = XOR_{j!=i} state[j]; state[i] += rol8(d,1). (same as optimization2)
- 0x12b0 f(x) = 0xdcf20 x^8 + 0x12d57ba x^7 + 0x135754 x^6 + 0xcbf01 x^5 + 0x51b x^4 + 0x20b5 x^3 + 0x1ff x^2 + 0x138d x + 0x13
  (x^4*(0x51b + 0xcbf01 x + 0x135754 x^2 + 0x12d57ba x^3 + 0xdcf20 x^4) + 0x13 + 0x138d x + 511 x^2 + 0x20b5 x^3).
  Rivest criterion: a1=0x138d odd; even sum 0x1ff+0x51b+0x135754+0xdcf20 = 0x212d8e even; odd>=3 sum 0x20b5+0xcbf01+0x12d57ba = 0x13a3770 even -> permutation polynomial mod 2^w.
- 0x1320 / 0x1340: partial variants (unused); 0x1370 g(x) = (((x^6 & 0xa9c0) + (x^2 | 0xa8f4b) + f(x)) ^ 0x1bf0) + ((x^13 << 3) ^ 0x5b00).
- 0x13d0 scramble: for b = 0..7: mix(state); w = u64_le(state[8b:8b+8]); n_b = ((4b | b) * 0x4eec6) ^ 0x95caa; w = g^n_b(w); store; output = hex(state).
- g is not a polynomial (bit ops) but is a compatible bijection mod 2^64: g(x) = x mod 2 and g(x + 2^k) = g(x) + 2^k mod 2^(k+1).

## Solve

- counts n_b: [613546, 1176948, 3673878, 4235568, 7076818, 7260820, 10135454, 9549136], total 43,722,168.
  NB first attempt used 5b instead of (4b | b): b=5 -> 21 not 25, b=7 -> 31 not 35, giving two wrong counts and a garbage decode.
- Inverse: for b = 7..0: w = g^-n_b(w); mix_inv(state).
- g^-1 fast: g(x) = P(x) + C(x mod 2^20), P(x) = 8x^13 + f(x) + x^2, P'(x) odd everywhere.
  Table (2^20) for x mod 2^20 and C; Newton lifting 20 -> 40 -> 64 bits on P (Taylor up to degree 3 for P(x0 + 2^20 t)).
  ~7.5 us per g^-1 in CPython; total run ~6.5 min.
- Cross-check: unicorn emulation of the binary (work/optimization3/scr/emu*.py): f, g, mix match; count computation matches
  ((4b|b) * 0x4eec6 ^ 0x95caa); scramble with patched counts (1 and 3) matches the model; full emulated scramble(flag) == output.txt.
- Solver `solve/optimization3/solve.py` (self-contained: builds tables, self-tests g(g^-1(y))=y and mix roundtrip).
- Result (64 chars): `idk{7h1S_1s_s0_fa57_Bu7_cAn_w3_G0_f4St3r?_fc9387294f3b76861cf44}`

## Status

- [x] flag recovered; verified by emulating the binary's scramble on the flag (output matches output.txt)
- [ ] player submission confirmation pending
- [x] writeup: writeups/optimization3/Optimization3.md
- [x] evidence: 01-challenge.png, 02-solver.png, 03-fg.png, 04-scramble.png
