# optimization2

**Category:** Rev
**Author or team:** zham (0xZen)
**Tools:** Python 3, objdump

## Challenge

> I've saved so much time through compiler optimization. I've saved so much memory through stripping. But you're going to spend so much time because of it.

Rev, 200 points, 187 solves, created by pork_roast/Highest-Climber. Two files: `optimization2`, a 14,496-byte x86-64 PIE ELF, and `output.txt`, one line of 128 hex characters.

![the optimization2 challenge dialog](assets/01-challenge.png)

## What I tried

The binary is stripped, so I read scramble from the disassembly. It is a mix, an affine multiply and an LFSR, all invertible word by word.

## Solution

### A stripped binary

There is no `.symtab` this time: only `.dynsym`, with `printf`, `fgets`, `memmove`, `sprintf` and `stdin`. `.rodata` still holds `Enter flag: `, `%s` and `%02x`, and the entry point 0x1080 loads `main` at 0x1169 before calling `__libc_start_main`. `main` is the same wrapper as in the first two challenges: `fgets(buf, 0x41, stdin)`, `scramble(buf, out)` at 0x12f0, `printf("%s", out)`.

What changed is the code itself. It is optimized: `scramble` keeps everything in registers, walks the input with pointer arithmetic and uses `memmove` from the PLT. The helper functions are still there, but with no names, so they were identified by reading the call graph:

| Address | Role |
|---|---|
| 0x1169 | `main` |
| 0x1220 | 64-bit bit array, MSB first (split a `uint64_t` into 64 bits) |
| 0x1260 | 64-bit bit array, MSB first (pack 64 bits into a `uint64_t`) |
| 0x12a0 | 64-byte state mix |
| 0x12f0 | `scramble` |

### Reading scramble

The mix at 0x12a0 is the simplest part. It updates the 64-byte state in place:

```c
for (int i = 0; i < 64; i++) {
    uint8_t d = 0;
    for (int j = 0; j < 64; j++)
        if (j != i) d ^= state[j];
    state[i] += rol8(d, 1);
}
```

![disassembly of the state mix](assets/03-mix.png)

`scramble` then walks the state in eight 8-byte words. For word `b` (0 to 7) it does four things:

1. `mix(state)`.
2. Load the word `w = u64_le(state[8b..8b+8])` and apply `w = w * 0xc5 + 0xa9` exactly `n1` times, then store it back.
3. `mix(state)` again.
4. Split the word into 64 bits (MSB first) and shift them `n2` times. Each shift computes one new bit as the XOR of bits 13, 21, 34, 35, 43, 45, 51 and 63, then shifts the array by one with `memmove(bits + 1, bits, 63)` and stores the new bit at `bits[0]`. The 64 bits are packed back into the word.

![disassembly of scramble](assets/04-scramble.png)

The two counters start at zero and are bumped at the end of every word (`r9 += 0x71edd`, `r10 += 0x38de82`), and each count is masked to 20 bits:

```
n1 = ((b * 0x71edd) ^ 0x30f9) & 0xfffff
n2 = ((b * 0x38de82) ^ 0x5bd1) & 0xfffff
```

After the eight words, the 64-byte state is printed as 128 hex characters, which is `output.txt`.

The bit shift is a 64-bit LFSR. With `bits[0]` as the MSB, the taps are bits 50, 42, 29, 28, 20, 18, 12 and 0 of the word, so one step is `w = (parity(w & FEED) << 63) OR (w >> 1)` with `FEED` holding those eight bits. The loop counts are large (up to about 10^6 per word, printed by the solver), which is the "spend so much time" part of the description.

### Inverting it

Every step is a bijection, so the whole thing is undone in reverse, word by word from 7 down to 0:

- The LFSR step backwards: `old[k] = new[k+1]` for k = 0..62, and bit 63 follows from the feedback parity. Instead of looping `n2` times, the step is a 64x64 linear map over GF(2) and is raised to the `n2`-th power by squaring.
- `mix` backwards: same loop with `i` from 63 down to 0 and subtraction instead of addition.
- The multiply backwards: `w = (w - c) * a^-1 mod 2^64`, where `a` and `c` are the `n1`-th composition of `x -> 0xc5*x + 0xa9`, computed by squaring, and `a^-1` is the modular inverse mod 2^64.

`solve/optimization2/solve.py` implements the forward transform and its inverse, decodes `output.txt`, and checks itself twice: the forward transform of the recovered flag must equal `output.txt`, and `inverse(forward(raw))` must equal `raw`.

![running the solver](assets/02-solver.png)

### Solver and verification

The decoded 64 bytes are the flag:

I wrote `solve/optimization2/solve.py` to repeat the solve (attached): it reverses the mix, the affine multiply and the LFSR word by word, with GF(2) matrix powers and affine squaring for the large iteration counts, and re-encodes the flag to verify. My working notes are in `notes.md`.

## Why it worked

- Stripping removes the names, not the structure: `_start` still passes `main` to `__libc_start_main`, and the two bit-array helpers and the mix are found from the calls inside `scramble`.
- Optimized code hides the intent: `memmove(bits + 1, bits, 63)` inside a loop is a 1-bit shift register, and eight XORs at fixed bit positions are an LFSR feedback polynomial. In the unoptimized versions the same loop would have been obvious array code.
- The iteration counts are masked to 20 bits and differ per word (up to about 10^6), so a naive loop over every step would be slow; affine composition and GF(2) matrix exponentiation do each word in microseconds.
- The inverse order matters: forward is mix, multiply, mix, LFSR per word, so backwards it is LFSR, mix, multiply, mix for word 7 first, then word 6, and so on.

## Flag

```
idk{G3tT1ng_f4stEr_f0R_m3_4nd_S10w3r_For_y0U_7cb495cd50e9082f15}
```
