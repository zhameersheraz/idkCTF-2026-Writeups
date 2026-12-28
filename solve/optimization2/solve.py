#!/usr/bin/env python3
"""optimization2 - idktheCTF 2026

The binary is stripped, PIE and built with optimizations, but the algorithm is
still readable from .text.  It keeps the 64 flag bytes in a state array and,
for each of the eight 8-byte words, does:

    S(state)                       # state mix, see below
    w = u64_le(word)
    repeat n1 times: w = w * 0xc5 + 0xa9            (mod 2^64)
    word = u64_le(w)
    S(state)
    w = u64_le(word)
    repeat n2 times: w = (parity(w & FEED) << 63) | (w >> 1)   # 64-bit LFSR
    word = u64_le(w)

with the per-block counts (from the two running counters r9 and r10):

    n1 = ((b * 0x71edd) ^ 0x30f9) & 0xfffff
    n2 = ((b * 0x38de82) ^ 0x5bd1) & 0xfffff

and S, the in-place 64-byte mix:

    for i in 0..63:
        d = XOR of state[j] for all j != i     (using the current state)
        state[i] = (state[i] + rol8(d, 1)) & 0xff

The output is the hex of the final 64-byte state.  Everything above is
invertible: S backwards (i = 63..0, subtract), the affine map backwards, and
the LFSR step backwards, so the flag is recovered block by block in reverse.
"""
import os

MASK64 = (1 << 64) - 1
HERE = os.path.dirname(os.path.abspath(__file__))
HEX = open(os.path.join(HERE, "output.txt")).read().strip()
raw = bytes.fromhex(HEX)
assert len(raw) == 64, len(raw)

# LFSR feedback: bits of the 64-bit word (bit 63 = MSB) that are XORed together.
# The disassembly reads bits[13], [21], [34], [35], [43], [45], [51], [63]
# where bits[0] is the MSB, so in bit numbers (0 = LSB) these are 50, 42, 29,
# 28, 20, 18, 12 and 0.
TAPS = [13, 21, 34, 35, 43, 45, 51, 63]
FEED = 0
for t in TAPS:
    FEED |= 1 << (63 - t)


def rol8(x, n=1):
    return ((x << n) | (x >> (8 - n))) & 0xFF


def mix(state):
    st = list(state)
    for i in range(64):
        d = 0
        for j in range(64):
            if j != i:
                d ^= st[j]
        st[i] = (st[i] + rol8(d, 1)) & 0xFF
    return bytes(st)


def mix_inv(state):
    st = list(state)
    for i in range(63, -1, -1):
        d = 0
        for j in range(64):
            if j != i:
                d ^= st[j]
        st[i] = (st[i] - rol8(d, 1)) & 0xFF
    return bytes(st)


def affine_pow(a, c, n):
    """(a, c) for applying x -> a*x + c exactly n times, mod 2^64."""
    ra, rc = 1, 0
    ba, bc = a & MASK64, c & MASK64
    while n:
        if n & 1:
            ra, rc = (ra * ba) & MASK64, (ra * bc + rc) & MASK64
        ba, bc = (ba * ba) & MASK64, (ba * bc + bc) & MASK64
        n >>= 1
    return ra, rc


def lfsr_step(w):
    fb = bin(w & FEED).count("1") & 1
    return (fb << 63) | (w >> 1)


def lfsr_step_inv(nw):
    fb = nw >> 63
    high = nw & ((1 << 63) - 1)          # old >> 1
    rest = bin(high & (FEED >> 1)).count("1") & 1
    old0 = fb ^ rest
    return (high << 1) | old0


# GF(2) linear maps are lists of 64 images of the basis vectors e_i = 1 << i.
def apply_mat(mat, v):
    r = 0
    while v:
        b = v & -v
        r ^= mat[b.bit_length() - 1]
        v ^= b
    return r


def compose(A, B):
    return [apply_mat(A, B[i]) for i in range(64)]


def mat_pow(mat, n):
    R = [1 << i for i in range(64)]
    while n:
        if n & 1:
            R = compose(mat, R)
        mat = compose(mat, mat)
        n >>= 1
    return R


def block_counts():
    out, r9, r10 = [], 0, 0
    for _ in range(8):
        out.append(((r9 ^ 0x30F9) & 0xFFFFF, (r10 ^ 0x5BD1) & 0xFFFFF))
        r9 = (r9 + 0x71EDD) & 0xFFFFFFFF
        r10 = (r10 + 0x38DE82) & 0xFFFFFFFF
    return out


COUNTS = block_counts()
LFSR = [lfsr_step(1 << i) for i in range(64)]
LFSR_INV = [lfsr_step_inv(1 << i) for i in range(64)]


def forward(state):
    st = bytearray(state)
    for b, (n1, n2) in enumerate(COUNTS):
        st = bytearray(mix(st))
        w = int.from_bytes(st[8 * b:8 * b + 8], "little")
        a, c = affine_pow(0xC5, 0xA9, n1)
        w = (a * w + c) & MASK64
        st[8 * b:8 * b + 8] = w.to_bytes(8, "little")
        st = bytearray(mix(st))
        w = int.from_bytes(st[8 * b:8 * b + 8], "little")
        w = apply_mat(mat_pow(LFSR, n2), w)
        st[8 * b:8 * b + 8] = w.to_bytes(8, "little")
    return bytes(st)


def inverse(state):
    st = bytearray(state)
    for b in range(7, -1, -1):
        n1, n2 = COUNTS[b]
        w = int.from_bytes(st[8 * b:8 * b + 8], "little")
        w = apply_mat(mat_pow(LFSR_INV, n2), w)
        st[8 * b:8 * b + 8] = w.to_bytes(8, "little")
        st = bytearray(mix_inv(st))
        a, c = affine_pow(0xC5, 0xA9, n1)
        ainv = pow(a, -1, 1 << 64)
        w = int.from_bytes(st[8 * b:8 * b + 8], "little")
        w = ((w - c) * ainv) & MASK64
        st[8 * b:8 * b + 8] = w.to_bytes(8, "little")
        st = bytearray(mix_inv(st))
    return bytes(st)


flag = inverse(raw)

# self-check: the forward transform of the recovered flag must give output.txt
assert forward(flag) == raw
# and the round trip on the ciphertext must be the identity
assert inverse(forward(raw)) == raw

print("ciphertext bytes :", len(raw))
print("flag length      :", len(flag))
print("blocks 0-3 (n1, n2):", " ".join(f"({a},{b})" for a, b in COUNTS[:4]))
print("blocks 4-7 (n1, n2):", " ".join(f"({a},{b})" for a, b in COUNTS[4:]))
print("flag             :", flag.decode())
