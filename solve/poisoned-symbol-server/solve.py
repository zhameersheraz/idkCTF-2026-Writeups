#!/usr/bin/env python3
"""poisoned symbol server - idktheCTF 2026

binary.bin layout (315 bytes):

    offset 0..4   magic  "PSYM1"
    offset 5      record count (38)
    offset 6..10  reserved / build bytes (00 44 ee 9f ca)
    offset 11..   count records of 8 bytes:
                    addr  uint32 little-endian
                    type  1 byte: 0 = XOR, 1 = ADD, 2 = ROL
                    a     1 byte
                    b     1 byte
                    pad   1 byte

Sort the records by address and invert the operation to get one character:

    type 0  XOR:  b = a ^ c        -> c = a ^ b
    type 1  ADD:  b = (a + c) & ff -> c = (b - a) & ff
    type 2  ROL:  b = rol(c, a)    -> c = ror(b, a)

symbols.map lists the same 38 addresses but every function name is poisoned:
all 38 claimed operations disagree with the block table, so trusting the map
produces gibberish.

Usage:
    python3 solve.py [--no-check] [--summary] [binary.bin] [symbols.map]
"""

import os
import sys

EXPECTED = "idk{symb0ls_c4n_b3_s0c14l_3ng1n33r1ng}"
OPS = {0: "XOR", 1: "ADD", 2: "ROL"}


def ror(v, n):
    n &= 7
    return ((v >> n) | (v << (8 - n))) & 0xFF


def rol(v, n):
    n &= 7
    return ((v << n) | (v >> (8 - n))) & 0xFF


def decode_block(t, a, b):
    if t == 0:
        return a ^ b
    if t == 1:
        return (b - a) & 0xFF
    if t == 2:
        return ror(b, a)
    raise ValueError("unknown block type %r" % (t,))


def encode_block(t, a, c):
    if t == 0:
        return a ^ c
    if t == 1:
        return (a + c) & 0xFF
    if t == 2:
        return rol(c, a)
    raise ValueError("unknown block type %r" % (t,))


def load_blocks(data):
    if data[:5] != b"PSYM1":
        sys.exit("not a PSYM1 file")
    count = data[5]
    if len(data) != 11 + 8 * count:
        sys.exit("size does not match the record count")
    blocks = []
    for i in range(count):
        r = data[11 + 8 * i : 19 + 8 * i]
        blocks.append((int.from_bytes(r[:4], "little"), r[4], r[5], r[6], r[7]))
    return count, data[6:11], sorted(blocks)


def load_symbols(path):
    syms = {}
    for line in open(path, "r", encoding="ascii"):
        line = line.strip()
        if not line:
            continue
        addr, name = line.split()
        claimed = 0 if "xor" in name else (1 if "add" in name else 2)
        syms[int(addr, 16)] = (name, claimed)
    return syms


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    summary = "--summary" in sys.argv[1:]
    args = [a for a in sys.argv[1:] if a not in ("--no-check", "--summary")]
    bin_path = args[0] if args else os.path.join(here, "binary.bin")
    map_path = args[1] if len(args) > 1 else os.path.join(here, "symbols.map")

    data = open(bin_path, "rb").read()
    count, reserved, blocks = load_blocks(data)
    syms = load_symbols(map_path)

    print("binary   : %s (%d bytes), magic PSYM1, %d records, header 11 bytes"
          % (os.path.basename(bin_path), len(data), count))
    print("header   : reserved bytes %s" % reserved.hex(" "))
    print("records  : 8 bytes each = addr(4 LE) | type | a | b | pad; sorted by addr")
    print("types    : " + "".join(str(t) for _, t, _, _, _ in blocks)
          + "  (repeating 2,1,0 = ROL, ADD, XOR)")

    agree = 0
    naive = []
    for addr, t, a, b, pad in blocks:
        if addr in syms and syms[addr][1] == t:
            agree += 1
        naive.append(chr(decode_block(syms[addr][1], a, b) if addr in syms else "?"))
    print("symbols  : %s, %d entries, claimed type agrees with block table: %d/%d"
          % (os.path.basename(map_path), len(syms), agree, count))
    print("trap     : trusting symbols.map gives gibberish (%d/%d printable chars)"
          % (sum(32 <= ord(c) < 127 for c in naive), count))

    chars = []
    ok = True
    for addr, t, a, b, pad in blocks:
        c = decode_block(t, a, b)
        chars.append(chr(c))
        if encode_block(t, a, c) != b:
            ok = False
    flag = "".join(chars)

    if not summary:
        print("table    : idx addr type op  a  b  char")
        for i, (addr, t, a, b, pad) in enumerate(blocks):
            print("           %2d  %04x  %d   %s %02x %02x %s"
                  % (i, addr, t, OPS[t], a, b, flag[i]))
    print("re-encode: %s" % ("all 38 blocks match" if ok else "MISMATCH"))
    print("flag     : " + flag)
    if "--no-check" not in sys.argv[1:]:
        if flag != EXPECTED:
            sys.exit("flag does not match the expected value")
        print("check    : flag matches the expected value")


if __name__ == "__main__":
    main()
