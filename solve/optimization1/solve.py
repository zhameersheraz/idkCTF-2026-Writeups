#!/usr/bin/env python3
"""optimization1 - idktheCTF 2026

For every input byte the binary splits it into 8 bits (MSB first), permutes
them and packs them back (MSB first), then prints the result as "%02x".

Bit numbering below: b[0] is the MSB (bit 7) and b[7] is the LSB (bit 0).
scramble() writes the output bits in this order:

    out[0] = in[7]   out[1] = in[1]   out[2] = in[4]   out[3] = in[0]
    out[4] = in[2]   out[5] = in[3]   out[6] = in[5]   out[7] = in[6]

So output.txt is 64 permuted bytes in hex.  Undo the permutation on every byte.
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
HEX = open(os.path.join(HERE, "output.txt")).read().strip()
raw = bytes.fromhex(HEX)
assert len(raw) == 64, len(raw)

# output bit position -> input bit position (0 = MSB)
P = [7, 1, 4, 0, 2, 3, 5, 6]
INV = [0] * 8
for out_pos, in_pos in enumerate(P):
    INV[in_pos] = out_pos


def permute(bits, order):
    """bits[0] is the MSB; order[k] is the source index for output bit k."""
    return [bits[order[k]] for k in range(8)]


def bits_of(x):
    return [(x >> (7 - k)) & 1 for k in range(8)]


def byte_of(bits):
    v = 0
    for b in bits:
        v = (v << 1) | b
    return v


flag = bytes(byte_of(permute(bits_of(y), INV)) for y in raw)

# check: apply the binary's forward permutation and compare with output.txt
check = "".join("%02x" % byte_of(permute(bits_of(b), P)) for b in flag)
assert check == HEX.lower()

print("ciphertext bytes :", len(raw))
print("flag length      :", len(flag))
print("permutation      :", P)
print("flag             :", flag.decode())
