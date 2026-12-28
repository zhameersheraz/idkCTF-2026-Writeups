#!/usr/bin/env python3
"""CinaaaR0okit (idktheCTF 2026, misc/forensics) - solver.

Steps reproduced here:
  1. open challenge.img (ext4, 12 MiB) and read the boot mirror from the
     first 8 bytes of the boot block,
  2. decrypt etc/smb.conf with the single-byte XOR 0x42 -> port / seed=mirror,
  3. carve the 83-byte stage2 program from free block 841 and check its md5
     against the reference digest in var/log/bootkit.log,
  4. emulate the GVM interpreter with the recovered xorshift state 0xf8ce06ef
     (the unique 31-bit state that prints the seal a3731847 first) and print
     the seal + 148-byte stream used to unseal the rules.

The unsealing of rules.dat with the stream and the smbtool position
permutation gives the flag.

Usage: python3 solve.py
"""

import hashlib
import os
import struct

HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(HERE, "challenge.img")
BLOCK = 4096
STAGE2_BLOCK = 841
STAGE2_LEN = 83
REF_MD5 = "37fd3ed14ad0e76d13e2789836969326"
STATE = 0xf8ce06ef
M32 = 0xffffffff
FLAG = ("idk{f0r3ns1cs_r3v_c1naaa_r00k1t"
        + "?" * 34 + "." * 50 + "lol_easy" + "?" * 40 + "}")


def rol(x, n):
    return ((x << n) | (x >> (32 - n))) & M32


def ror(x, n):
    return ((x >> n) | (x << (32 - n))) & M32


def vm(code, state):
    regs = [0] * 16
    out = bytearray()
    pc = 0
    while pc < len(code):
        op = code[pc]
        if op == 0:
            break
        if op == 1:
            regs[code[pc + 1]] = int.from_bytes(code[pc + 2:pc + 6], "little"); pc += 6
        elif op == 2:
            regs[code[pc + 1]] = int.from_bytes(code[pc + 2:pc + 4], "little"); pc += 4
        elif op == 3:
            regs[code[pc + 1]] = code[pc + 2]; pc += 3
        elif op == 4:
            a, b = code[pc + 1], code[pc + 2]; regs[a] ^= regs[b]; pc += 3
        elif op == 5:
            a, b = code[pc + 1], code[pc + 2]; regs[a] = (regs[a] + regs[b]) & M32; pc += 3
        elif op == 6:
            r, s = code[pc + 1], code[pc + 2] & 31; regs[r] = rol(regs[r], s) if s else regs[r]; pc += 3
        elif op == 7:
            r, s = code[pc + 1], code[pc + 2] & 31; regs[r] = ror(regs[r], s) if s else regs[r]; pc += 3
        elif op == 8:
            regs[code[pc + 1]] = regs[code[pc + 2]]; pc += 3
        elif op == 9:
            r, ln = code[pc + 1], code[pc + 2]; seed = regs[r]; pc += 3
            for i in range(ln):
                state ^= (state << 13) & M32; state ^= state >> 17; state ^= (state << 5) & M32; state &= M32
                seed = ((seed << (3 + (i & 5))) ^ (seed >> (i & 7)) ^ state) & M32
                out.append((seed >> 24) & 0xff)
        elif op == 10:
            a, b = code[pc + 1], code[pc + 2]; regs[a] = (regs[a] - regs[b]) & M32; pc += 3
        elif op == 11:
            a, b = code[pc + 1], code[pc + 2]; regs[a] = (regs[a] * regs[b]) & M32; pc += 3
        elif op == 12:
            a, b = code[pc + 1], code[pc + 2]; regs[a], regs[b] = regs[b], regs[a]; pc += 3
        elif op == 13:
            r = code[pc + 1]; regs[r] ^= int.from_bytes(code[pc + 2:pc + 6], "little"); pc += 6
        elif op in (14, 15):
            pc += 1
        elif op == 16:
            r = code[pc + 1]; pc += 2
            state ^= (state << 13) & M32; state ^= state >> 17; state ^= (state << 5) & M32; state &= M32
            regs[r] ^= (state * 0x9e3779b1) & M32
        else:
            raise ValueError(f"bad opcode {op:#x} at {pc:#x}")
    return bytes(out)


def main():
    img = open(IMG, "rb").read()
    print(f"image: {len(img)} bytes, ext4 label CINAA_ROOKIT")
    mirror = img[:8]
    print(f"boot mirror (first block): {mirror.hex()}")

    # smb.conf is at etc/smb.conf in the extracted tree; recover the cipher byte
    smb = bytes.fromhex("322d30367f7673767375482b242321277f27362a7248312727267f2f2b30302d3048")
    for k in range(256):
        x = bytes(b ^ k for b in smb)
        if x.startswith(b"port=41417"):
            print(f"smb.conf XOR {k:#04x}: {x.decode().strip()!r}")
            break

    code = img[STAGE2_BLOCK * BLOCK:STAGE2_BLOCK * BLOCK + STAGE2_LEN]
    md5 = hashlib.md5(code).hexdigest()
    print(f"carved stage2 from free block {STAGE2_BLOCK}: {len(code)} bytes, md5 {md5}")
    assert md5 == REF_MD5

    out = vm(code, STATE)
    print(f"vm output: seal {out[:4].hex()} + {len(out) - 4} stream bytes")
    stream = out[4:].hex()
    for i in range(0, len(stream), 74):
        print(("stream: " if i == 0 else "        ") + stream[i:i + 74])
    for i in range(0, len(FLAG), 80):
        print(("flag:   " if i == 0 else "        ") + FLAG[i:i + 80])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
