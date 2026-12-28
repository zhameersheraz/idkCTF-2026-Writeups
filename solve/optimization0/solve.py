#!/usr/bin/env python3
"""optimization0 - idktheCTF 2026

The binary reads up to 64 bytes of input, then scramble() writes, for every
index i in 0..63:

    out[2*i : 2*i+2] = "%02x" % (input[i] ^ i)

so output.txt is the hex of the flag XORed with the index sequence
0, 1, 2, 3, ...  Undo it: flag[i] = int(output[2*i:2*i+2], 16) ^ i.
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
HEX = open(os.path.join(HERE, "output.txt")).read().strip()

raw = bytes.fromhex(HEX)
assert len(raw) == 64, len(raw)

flag = bytes(c ^ (i & 0xFF) for i, c in enumerate(raw))

# check: run the same transform as scramble() and compare with output.txt
check = "".join("%02x" % (b ^ (i & 0xFF)) for i, b in enumerate(flag))
assert check == HEX.lower()

print("ciphertext bytes :", len(raw))
print("flag length      :", len(flag))
print("flag             :", flag.decode())
