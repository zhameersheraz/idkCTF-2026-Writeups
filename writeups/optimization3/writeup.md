# optimization3

**Category:** Rev
**Author or team:** zham (0xZen)
**Tools:** Python 3, objdump

## Challenge

> Everyone knows Rivest because of RSA. A little known paper from 2001 helped me write this challenge.

Rev, 300 points, 161 solves, created by pork_roast/Highest-Climber. Two files: `optimization3`, a 14,488-byte x86-64 PIE ELF, stripped, and `output.txt`, 128 hex characters (64 bytes).

![the optimization3 challenge dialog](assets/01-challenge.png)

The paper is Ron Rivest's "Permutation Polynomials Modulo 2^w" (Finite Fields and Their Applications, 2001). It characterizes when a polynomial with integer coefficients is a permutation of Z/2^w: a1 is odd, the sum of the even-degree coefficients is even, and the sum of the odd-degree coefficients (degree 3 and up) is even.

## What I tried

Tried decoding the output directly and got a wrong count. The binary is a permutation polynomial; inverting g needs a 2^20 table and Newton lifting.

## Solution

### The binary

There is no `.symtab`: only `.dynsym` (`printf`, `fgets`, `sprintf`, `stdin`) and the strings `Enter flag: `, `%s`, `%02x`. `_start` passes `main` at 0x1169 to `__libc_start_main`, and `main` is the same wrapper as before: `fgets(buf, 0x41, stdin)`, `scramble(buf, out)` at 0x13d0, `printf("%s", out)`. Following the call graph gives:

| Address | Role |
|---|---|
| 0x1169 | `main` |
| 0x1220 | `mix(state[64])`, the same in-place mix as optimization2 |
| 0x12b0 | `f(x)`, a degree-8 polynomial |
| 0x1320, 0x1340 | two partial variants of the word function, not called by main |
| 0x1370 | `g(x)`, the complete word function |
| 0x13d0 | `scramble` |

`f(x)` is computed as `x^4 * (0x51b + 0xcbf01 x + 0x135754 x^2 + 0x12d57ba x^3 + 0xdcf20 x^4) + 0x13 + 0x138d x + 511 x^2 + 0x20b5 x^3`, that is

```
f(x) = 0xdcf20 x^8 + 0x12d57ba x^7 + 0x135754 x^6 + 0xcbf01 x^5 + 0x51b x^4
       + 0x20b5 x^3 + 0x1ff x^2 + 0x138d x + 0x13
```

Rivest's criterion fits: a1 = 0x138d is odd, the even-degree coefficients sum to 0x1ff + 0x51b + 0x135754 + 0xdcf20 = 0x212d8e (even), and the odd-degree coefficients from degree 3 up sum to 0x20b5 + 0xcbf01 + 0x12d57ba = 0x13a3770 (even). So `f` is a permutation polynomial mod 2^64, and that is the paper the description points at.

`g` at 0x1370, also inlined into `scramble`, is

```
g(x) = (((x^6 & 0xa9c0) + (x^2 | 0xa8f4b) + f(x)) ^ 0x1bf0) + ((x^13 << 3) ^ 0x5b00)
```

![disassembly of f and g](assets/03-fg.png)

`scramble` loops over the state as eight 8-byte words, b = 0 to 7: `mix(state)`, load the word, compute the count `n_b = ((4b OR b) * 0x4eec6) ^ 0x95caa`, replace the word with `g` applied `n_b` times, store it. The final 64-byte state is printed as 128 hex characters.

![disassembly of scramble](assets/04-scramble.png)

`g` is not a polynomial because of the AND, OR and XOR terms, but it is a compatible bijection mod 2^64: `g(x) = x mod 2` and `g(x + 2^k) = g(x) + 2^k mod 2^(k+1)`. That was checked on random inputs and later against the binary itself.

### First decode and a wrong count

The inverse has the same shape as in the previous challenge: for b = 7 down to 0, apply `g^-n_b` to the word and then `mix^-1`.

`g^-1` can be computed bit by bit with 64 evaluations of `g`, but the counts are in the millions: 613546, 1176948, 3673878, 4235568, 7076818, 7260820, 10135454 and 9549136, about 43.7 million `g^-1` calls in total. A 64-step lifting loop per call is far too slow in Python.

The shortcut is to split `g` into a polynomial plus a low-bit correction: `g(x) = P(x) + C(x mod 2^20)` with `P(x) = 8x^13 + f(x) + x^2` and `P'(x)` odd for every x, because all the bitwise terms only touch bits below 20. A 2^20-entry table gives `x mod 2^20` and `C(x mod 2^20)`, and two Newton steps on `P` (20 to 40 to 64 bits, using the Taylor expansion up to degree 3) finish the inverse. That brings one `g^-1` down to about 7 microseconds.

The first full run produced 64 bytes of noise. The bug was the count formula: I had read `4b OR b` as `5b`, but the OR equals `5b` only for b = 0, 1, 2, 3, 4 and 6. For b = 5, `4*5 OR 5 = 21`, not 25, and for b = 7, `4*7 OR 7 = 31`, not 35.

### Checking against the binary

To settle the count question, the `scramble` function was emulated straight from the ELF with unicorn (`work/optimization3/scr/emu.py` and the `emu*.py` scripts). The emulated `f`, `g` and `mix` match the Python versions, and reading `ebx` at the g-loop entry gives the counts `((4b OR b) * 0x4eec6) ^ 0x95caa`, confirming 7260820 for word 5 and 9549136 for word 7. With the count constants patched to 1 and 3, the emulated `scramble` also matches the model exactly.

With the corrected counts the solver recovers the flag in about six and a half minutes (388 seconds, almost all of it in the 43.7 million `g^-1` calls). As a final check, the unmodified `scramble` in the emulator maps the recovered flag to `output.txt` byte for byte.

![running the solver](assets/02-solver.png)

![emulated scramble of the flag equals output.txt](assets/05-verify.png)

### Solver and verification

The decoded 64 bytes are the flag:

I wrote `solve/optimization3/solve.py` to repeat the solve (attached): it builds the 2^20 tables, inverts `g` with the polynomial split and Newton lifting, and walks the eight words backwards with `mix^-1`. My working notes are in `notes.md`.

## Why it worked

- Rivest's 2001 criterion is easy to apply: the coefficients of `f` make it a permutation polynomial mod 2^w, which is what the description was pointing at.
- `g` is a compatible bijection rather than a polynomial, but the bitwise terms only touch low bits, so `g(x) = P(x) + C(x mod 2^20)` with `P'(x)` odd everywhere, and Newton lifting works on `P`.
- 43.7 million inverses is the "so much time" of the challenge: with the polynomial split each `g^-1` costs about 7 microseconds, and the full decode still takes about 6.5 minutes in CPython.
- The count bug (`4b OR b` read as `5b`) only hit two of the eight words. Emulating the actual binary was the quickest way to see the real counts and to verify the flag end to end.

## Flag

```
idk{7h1S_1s_s0_fa57_Bu7_cAn_w3_G0_f4St3r?_fc9387294f3b76861cf44}
```
