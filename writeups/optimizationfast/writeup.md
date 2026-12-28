# optimizationfast

**Category:** Rev
**Author or team:** zham (0xZen)
**Tools:** Python 3, objdump, NumPy

## Challenge

> This challenge is about a marvelous, animated, revolutionary, gargantuan, obscure, legendary, unforgettable, and spectacular neighborhood.

Rev, 500 points, 128 solves, created by pork_roast/Highest-Climber. Two files: `optimizationfast`, an 18,592-byte stripped x86-64 PIE ELF, and `output.txt`, 128 hex characters (64 bytes).

The adjectives are an acrostic: M-A-R-G-O-L-U-S. Margolus, as in the Margolus neighborhood of block cellular automata, and the "neighborhood" the description talks about. The rule in the binary turns out to be Critters.

![the optimizationfast challenge dialog](assets/01-challenge.png)

## What I tried

Read the binary and the description; the adjectives spell MARGOLUS. Reversed the block CA and the bit-LFSRs to get the input back.

## Solution

### The binary

Stripped PIE, imports `printf`, `fgets`, `memmove`, `sprintf`, `stdin`, and `.rodata` with `Enter flag: `, `%s`, `%02x`. `_start` passes `main` at 0x1169, the same wrapper as the rest of the series: `fgets(buf, 0x41, stdin)`, `scramble` at 0x14b0, `printf("%s", out)`. The code is 0x160f bytes, a good part of it SSE vectorization (the "fast" of the title).

Following the calls from `scramble`:

| Address | Role |
|---|---|
| 0x1169 | `main` |
| 0x1400 | `F(bits)`, the boolean feedback of the bit-LFSR |
| 0x14b0 | `scramble` |

The small functions at 0x1370 to 0x13e0 are partial variants of the same feedback formula and are never called.

`scramble` has three stages.

Part A, seven overlapping 64-bit bit-LFSRs. For b = 0 to 6 it loads the little-endian qword at state[3 + 8b], splits it into 64 bits MSB first, and repeats n_b times: `fb = F(bits)`, shift the bit array right by one (`memmove(bits + 1, bits, 63)`), `bits[0] = fb`. Then it packs the bits back and stores the qword. The counts are `n_b = ((2b ^ b ^ 0x51) * 0xfa6e) ^ 0x7b8`: 5192566, 5255300, 5577946, 5385120, 5963342, 6026204, 5833378.

Part B, the same bit-LFSR on the qword made of bytes [0, 1, 2, 0x3b, 0x3c, 0x3d, 0x3e, 0x3f], for 0x561268 = 5,640,808 steps.

Part C, the neighborhood. The 64 state bytes are unpacked into a 64 x 8 grid of bits (row r holds the bits of state[r], MSB first), and Critters runs for 0x15100 = 86,272 steps with the Margolus neighborhood: step t uses offset `cl = t & 1`, and the 2 x 2 blocks sit at rows (2i + cl, 2i + cl + 1) mod 64 and columns (2j + cl, 2j + cl + 1) mod 8. For a block (a, b, c, d) with s = a + b + c + d: if s = 2 nothing happens; otherwise all four cells flip, and if s = 3 the block is also rotated 180 degrees (a and d swap, b and c swap). After the steps the SSE code packs each row back into a byte and the state is printed as hex.

![disassembly of the feedback function F at 0x1400](assets/03-feedback.png)

![disassembly of part A and part B](assets/04-partab.png)

![disassembly of the Critters block update](assets/05-ca.png)

### Inverting

All three stages are bijections.

- The LFSR step is invertible because bit 63 enters F only as the final XOR: old bits 0..62 are the new bits 1..63, and old bit 63 = new bit 0 ^ F(old bits with bit 63 = 0).
- Critters is reversible: the inverse block rule is "if s = 2 nothing; else swap first if s = 1, then flip all four", applied with the steps in reverse order and the same alternating partitions.
- The inverse of `scramble` is therefore: undo the CA, undo part B, undo part A from b = 6 down to 0.

The work is dominated by the LFSRs: 39,233,856 steps in part A and 5,640,808 in part B, 44,874,664 in total. `solve/optimizationfast/solve.py` does the CA in numpy (86,272 steps of 128 blocks, about 12 seconds) and the LFSR inverses in an inlined Python loop at about 7 microseconds per step, 313 seconds in all.

![running the solver](assets/02-solver.png)

### Checking against the binary

The binary was emulated with unicorn (`work/optimizationfast/scr/emu*.py`): the translation of F matches the emulated 0x1400 on random bit arrays, the forward model matches the emulated `scramble` for patched counts (1, 1, 1), (2, 1, 1), (1, 2, 1), (1, 1, 2) and (3, 5, 7), and the real counts read from the emulated loop match the formula. As a final check the forward model maps the recovered flag to `output.txt` byte for byte.

![forward model of the flag equals output.txt](assets/06-verify.png)

### Solver and verification

The decoded 64 bytes are the flag:

I wrote `solve/optimizationfast/solve.py` to repeat the solve (attached): it builds the inverse of the Critters CA, runs it backwards, then inverts the two bit-LFSR stages and verifies the LFSR step inverse. My working notes are in `notes.md`.

## Why it worked

- The description was an acrostic: Margolus. The Margolus neighborhood alternates two block partitions (offset 0 and offset 1) and makes block cellular automata reversible when the block rule is a bijection.
- Critters' rule is its own inverse once swap and flip are done in the right order, so the CA can be run backwards with the same partition schedule.
- A nonlinear feedback shift register is still invertible when the new bit depends on the oldest bit only linearly, which is the case here.
- Vectorized code is tedious to read, but the structure (counts, loops, memory accesses) is still visible; emulating the binary was the quickest way to confirm the model and the counts.

## Flag

```
idk{Th15_1s_T00_f4St_F0r_m3_8ut_h0W_Ab0ut_Y0u_cd1a8ee7fcae02f53}
```
