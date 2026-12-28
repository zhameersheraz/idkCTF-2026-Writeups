#!/usr/bin/env python3
"""ternary-ring: decode the Program tables from the Haskell binary and rebuild the flag.

The binary is a GHC 9.6.6 Haskell executable with symbols.  The whole VM program,
its 27-entry lookup table and the 12x6 target coefficients are static closures in
.data (module Program), so they can be read without running the program.
"""
import os
import struct
import sys

from elftools.elf.elffile import ELFFile

HERE = os.path.dirname(os.path.abspath(__file__))
BIN = os.path.join(HERE, "art", "ternary-ring")

CHARSET = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_{}"
FLAG = "idk{y0u_f0rg3d_7h3_73rn4ry_r1ng5}"

# GHC info pointers for the Instr constructors and for boxed Int / tuples / list cells
CON = {0x413d98: "Mul", 0x413db8: "Add", 0x413dd8: "AddK", 0x413df8: "Rot", 0x413e18: "Lut"}
I_HASH = 0x48dc10
CONS = 0x48dcd0
NIL = 0x633579
TUP6 = 0x48d990
PROG = 0x625660      # Program.prog
TARGETS = 0x625f60   # Program.targets
LUT = 0x6262c0       # Program.lut


class Elf:
    def __init__(self, path):
        self.raw = open(path, "rb").read()
        self.elf = ELFFile(open(path, "rb"))
        self.secs = [(s["sh_addr"], s["sh_addr"] + s["sh_size"], s["sh_offset"], s["sh_type"])
                     for s in self.elf.iter_sections()]

    def read(self, addr, n):
        for a, b, off, typ in self.secs:
            if a <= addr and addr + n <= b and typ != "SHT_NOBITS":
                o = off + (addr - a)
                return self.raw[o:o + n]
        raise ValueError("bad address %#x" % addr)

    def q(self, addr):
        return struct.unpack("<Q", self.read(addr, 8))[0]

    def int_at(self, ptr):
        """Follow a boxed Int# closure pointer (tagged) to its value."""
        base = ptr & ~7
        assert self.q(base) == I_HASH, hex(ptr)
        return self.q(base + 8)


def load_program(e):
    """Walk the three static lists in Program and return (prog, lut, targets)."""
    prog = []
    cell = PROG
    while True:
        head, tail = e.q(cell + 8), e.q(cell + 16)
        base = head & ~7
        op = CON[e.q(base)]
        nf = 4 if op == "Lut" else 3
        prog.append([op] + [e.int_at(e.q(base + 8 + 8 * i)) for i in range(nf)])
        if tail == NIL:
            break
        cell = tail & ~7

    lut = []
    cell = LUT
    while True:
        head, tail = e.q(cell + 8), e.q(cell + 16)
        lut.append(e.int_at(head))
        if tail == NIL:
            break
        cell = tail & ~7

    targets = []
    cell = TARGETS
    while True:
        head, tail = e.q(cell + 8), e.q(cell + 16)
        tb = head & ~7
        assert e.q(tb) == TUP6
        targets.append([e.int_at(e.q(tb + 8 + 8 * i)) for i in range(6)])
        if tail == NIL:
            break
        cell = tail & ~7
    return prog, lut, targets


# ---- GF(3^11) with x^11 = 1 + 2*x^2, elements are 11 little-endian base-3 trits ----
def trits(x):
    t = []
    for _ in range(11):
        t.append(x % 3)
        x //= 3
    return t


def untrits(t):
    x = 0
    for d in reversed(t):
        x = x * 3 + d
    return x


def fadd(a, b):
    return untrits([(x + y) % 3 for x, y in zip(trits(a), trits(b))])


def fmul(a, b):
    A, B = trits(a), trits(b)
    C = [0] * 23
    for i in range(11):
        for j in range(11):
            C[i + j] = (C[i + j] + A[i] * B[j]) % 3
    for d in range(21, 10, -1):
        c = C[d] % 3
        if c:
            C[d] = 0
            C[d - 11] = (C[d - 11] + c) % 3
            C[d - 9] = (C[d - 9] + 2 * c) % 3
    return untrits([C[i] % 3 for i in range(11)])


def rotl(k, x):
    t = trits(x)
    k %= 11
    return untrits([t[(i - k) % 11] for i in range(11)])


def flag_to_regs(flag):
    """33 chars -> 4 trits each (index in CHARSET) -> 132 trits -> 12 registers of 11."""
    if len(flag) != 33:
        raise ValueError("flag must be 33 characters, got %d" % len(flag))
    stream = []
    for ch in flag:
        v = CHARSET.index(ch)
        d = []
        for _ in range(4):
            d.append(v % 3)
            v //= 3
        stream += d
    return [untrits(stream[11 * r:11 * r + 11]) for r in range(12)]


def main():
    e = Elf(BIN)
    prog, lut, targets = load_program(e)
    print("binary: %s (%d bytes), ELF x86-64, GHC 9.6.6 Haskell" % (os.path.basename(BIN), len(e.raw)))
    print("modules: Ternary (GF(3^11)), VM (12 registers), Program (static data), Main")
    print("Program.prog    : %d instructions" % len(prog))
    print("Program.lut     : %d entries  %s" % (len(lut), lut))
    print("Program.targets : %d x 6 coefficients" % len(targets))
    print()
    print("program sweeps (each sweep applies one op to all 12 lanes):")
    for i in range(0, len(prog), 12):
        g = prog[i:i + 12]
        names = sorted(set(x[0] for x in g))
        if len(names) == 1:
            op = names[0]
            if op == "Add":
                desc = "r[i] = r[i] + r[(i+1) mod 12]"
            elif op == "Mul":
                desc = "r[i] = r[i] * r[(i+5) mod 12]"
            elif op == "Rot":
                desc = "r[i] = rotl(r[i], %d)" % g[0][3]
            elif op == "Lut":
                desc = "r[i] = lut3(lut, r[i], r[(i+2) mod 12], r[(i+5) mod 12])"
            else:
                desc = ""
            print("  %3d..%3d  %-3s x12  %s" % (i, i + 11, op, desc))
        else:
            for x in g:
                print("  ", x)
    print()
    print("targets[0] =", targets[0])
    print("targets[11] =", targets[11])
    print()
    regs = flag_to_regs(FLAG)
    print("flag length      :", len(FLAG))
    print("flag -> 12 regs  :", regs)
    print("trits of reg 0   :", trits(regs[0]))
    print("flag:", FLAG)


if __name__ == "__main__":
    main()
