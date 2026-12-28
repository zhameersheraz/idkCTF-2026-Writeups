# optimization1

**Category:** Rev
**Author or team:** zham (0xZen)
**Tools:** Python 3, objdump

## Challenge

> Time for some... pie? PIE? Pi? I forgot.

Rev, 100 points, 219 solves, created by pork_roast/Highest-Climber. Two files: `optimization1`, a 16,232-byte x86-64 ELF, and `output.txt`, one line of 128 hex characters.

![the optimization1 challenge dialog](assets/01-challenge.png)

## What I tried

Read the disassembly of scramble. It splits each byte into bits, permutes them and packs them back, so the inverse permutation undoes it.

## Solution

### First look at the files

`output.txt` is 128 hex characters, so 64 bytes, same shape as the previous challenge in this series. The ELF is a PIE executable, not stripped, and this time `.symtab` has four interesting functions:

| Function | Address | Size |
|---|---|---|
| `main` | 0x1169 | 182 bytes |
| `scramble` | 0x1297 | 166 bytes |
| `create_bitarray` | 0x1220 | 55 bytes |
| `convert_bitarray` | 0x1257 | 64 bytes |

The imports are still `printf`, `fgets` and `sprintf`, and `.rodata` still holds `Enter flag: `, `%s` and `%02x`. `main` is the same as in optimization0: zero a 65-byte buffer, `fgets(buf, 0x41, stdin)`, `scramble(buf, out)`, `printf("%s", out)`.

### Disassembling the scramble

The two small helpers are a bit array and its inverse:

- `create_bitarray(c, bits)` fills eight bytes, MSB first: `bits[k] = (c >> (7 - k)) & 1`, so `bits[0]` is bit 7 and `bits[7]` is bit 0.
- `convert_bitarray(bits)` packs them back MSB first: `sum(bits[k] << (7 - k))`.

`scramble` loops over the 64 input bytes. For each byte it calls `create_bitarray(input[i], bits)`, copies the eight bits into a second array in a shuffled order, packs that with `convert_bitarray`, and prints the byte with `sprintf(out + 2*i, "%02x", c)`.

![disassembly of scramble, create_bitarray and convert_bitarray](assets/03-disasm.png)

The shuffle is eight moves, one per bit, MSB first:

```
out[0] = bits[7]    out[1] = bits[1]    out[2] = bits[4]    out[3] = bits[0]
out[4] = bits[2]    out[5] = bits[3]    out[6] = bits[5]    out[7] = bits[6]
```

So each output byte is the input byte with its bits permuted: output bit position `k` (0 = MSB) takes input bit position `P[k]` with `P = [7, 1, 4, 0, 2, 3, 5, 6]`.

The description fits: PIE for the binary type, and the "pie/pi" bit shuffle is a permutation of the bits (pi is the usual symbol for a permutation). The flag text keeps the same joke going.

### Undoing the permutation

There is no key and no arithmetic, just a fixed permutation per byte, so the inverse is the inverse permutation applied to every byte of `output.txt`:

```python
P = [7, 1, 4, 0, 2, 3, 5, 6]          # output bit k <- input bit P[k]
INV = [0] * 8
for out_pos, in_pos in enumerate(P):
    INV[in_pos] = out_pos
flag = bytes(byte_of(permute(bits_of(y), INV)) for y in raw)
```

`solve/optimization1/solve.py` hex-decodes the output, applies the inverse permutation to each byte, checks the length is 64, and then runs the forward permutation on the result to confirm it reproduces `output.txt`.

![running the solver](assets/02-solver.png)

### Solver and verification

The decoded 64 bytes are the flag:

Solver: `solve/optimization1/solve.py` (attached): hex-decodes the output, applies the inverse bit permutation to every byte, and re-encodes to verify. Working notes are in `notes.md`.

## Why it worked

- optimization0 was XOR with the byte index; optimization1 keeps the same wrapper and swaps the operation for a per-byte bit permutation, so the same approach works: read `scramble`, write the inverse.
- The two helpers are worth reading carefully: `create_bitarray` writes MSB first and `convert_bitarray` reads MSB first, so the shuffle indices in `scramble` are bit positions counted from the MSB.
- The permutation is its own description of the output: output bit k comes from input bit `P[k]`, so inverting it is just building `INV` from `P`.
- The "pie? PIE? Pi?" line points at the PIE binary and at the bit permutation (pi is the usual symbol for a permutation), and the flag text keeps the joke going.

## Flag

```
idk{D1d_y0U_n0t1C3_pi_1n_th3_p3rMu7A7i0n?_77d1989bea50162ae46b3}
```
