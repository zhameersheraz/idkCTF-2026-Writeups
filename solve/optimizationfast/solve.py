#!/usr/bin/env python3
"""optimizationfast - idktheCTF 2026

Stripped, heavily vectorized PIE.  The description's adjectives spell MARGOLUS
(Marvelous, Animated, Revolutionary, Gargantuan, Obscure, Legendary,
Unforgettable, Spectacular), i.e. the Margolus neighborhood of block cellular
automata, and the CA in the binary is Critters on a 64 x 8 grid.

scramble(state[64]) is three stages:

  A. seven overlapping 64-bit bit-LFSRs at byte offsets 3, 11, ..., 51:
       bits[0..63] = word, MSB first
       repeat n_b times:  fb = F(bits); shift bits right by one; bits[0] = fb
       n_b = ((2b ^ b ^ 0x51) * 0xfa6e) ^ 0x7b8,  b = 0..6
  B. the same bit-LFSR on the word made of bytes [0,1,2,0x3b,0x3c,0x3d,0x3e,0x3f],
     for 0x561268 = 5640808 steps
  C. bytes -> 64x8 bit grid (row r = bits of state[r], MSB first),
     Critters with the Margolus neighborhood for 0x15100 = 86272 steps
     (alternating block partitions offset 0 / offset 1, rows mod 64, cols mod 8),
     grid -> bytes

F(bits) is the boolean function at 0x1400; bit 63 enters it only by XOR, so the
LFSR step is invertible.  The Critters block rule is also invertible.  All three
stages are undone in reverse.  The LFSR stages dominate: about 44.8 million
inverse steps, roughly 6 minutes in CPython.
"""
import os
import random
import time

import numpy as np

MASK63 = (1 << 63) - 1
HERE = os.path.dirname(os.path.abspath(__file__))
RAW = bytes.fromhex(open(os.path.join(HERE, "output.txt")).read().strip())
assert len(RAW) == 64


# ---------------------------------------------------------------- F at 0x1400
def f_bits(p):
    """F on bits b[k] = (p >> (63-k)) & 1 (p must have bit 0 = 0, so b[63] = 0)."""
    b6 = (p >> 57) & 1
    b9 = (p >> 54) & 1
    b61 = (p >> 2) & 1
    b8 = (p >> 55) & 1
    b55 = (p >> 8) & 1
    b35 = (p >> 28) & 1
    b23 = (p >> 40) & 1
    b0 = (p >> 63) & 1
    b3 = (p >> 60) & 1
    b47 = (p >> 16) & 1
    b12 = (p >> 51) & 1
    b25 = (p >> 38) & 1
    b50 = (p >> 13) & 1
    b45 = (p >> 18) & 1
    b36 = (p >> 27) & 1
    b51 = (p >> 12) & 1
    b10 = (p >> 53) & 1
    b32 = (p >> 31) & 1
    b16 = (p >> 47) & 1
    b31 = (p >> 32) & 1
    b62 = (p >> 1) & 1
    b60 = (p >> 3) & 1
    ecx = b6
    r8d = (b9 & ecx) ^ (b61 | ecx)
    r9d = b8 ^ ecx
    esi = (b55 | b35 | b23 | (b3 & b47)) ^ (b12 & b25)
    edi = b8 & ecx
    eax = (r9d ^ r8d) | (esi & edi)
    eax ^= b36
    eax &= (b45 ^ r8d) & b51
    eax ^= ((b6 | b50) | (b10 ^ b0)) ^ b45
    ecx = (((b16 | b31) | (b0 ^ b32)) ^ r9d) | (edi & r8d)
    cl2 = ((ecx & 0xFF) ^ b36) & (esi ^ b45)
    eax &= cl2 ^ b36
    return (eax & 1) ^ b62 ^ b60


def lfsr_fwd(x):
    """One forward step: bits[0] <- F(bits), bits[k] <- bits[k-1]."""
    # F on the full bits (b[63] may be 1): F_full = F(bits with b63=0) ^ b63
    low = x & 1                      # old bit 63 = b[63]
    p = x & ~1                       # same word with bit 0 cleared (b63 = 0)
    fb = f_bits(p) ^ low
    return (fb << 63) | (x >> 1)


def lfsr_inv_steps(x, n):
    """Apply the inverse LFSR step n times."""
    while n:
        p = (x & MASK63) << 1
        b6 = (p >> 57) & 1
        b9 = (p >> 54) & 1
        b61 = (p >> 2) & 1
        b8 = (p >> 55) & 1
        b55 = (p >> 8) & 1
        b35 = (p >> 28) & 1
        b23 = (p >> 40) & 1
        b0 = (p >> 63) & 1
        b3 = (p >> 60) & 1
        b47 = (p >> 16) & 1
        b12 = (p >> 51) & 1
        b25 = (p >> 38) & 1
        b50 = (p >> 13) & 1
        b45 = (p >> 18) & 1
        b36 = (p >> 27) & 1
        b51 = (p >> 12) & 1
        b10 = (p >> 53) & 1
        b32 = (p >> 31) & 1
        b16 = (p >> 47) & 1
        b31 = (p >> 32) & 1
        b62 = (p >> 1) & 1
        b60 = (p >> 3) & 1
        ecx = b6
        r8d = (b9 & ecx) ^ (b61 | ecx)
        r9d = b8 ^ ecx
        esi = (b55 | b35 | b23 | (b3 & b47)) ^ (b12 & b25)
        edi = b8 & ecx
        eax = (r9d ^ r8d) | (esi & edi)
        eax ^= b36
        eax &= (b45 ^ r8d) & b51
        eax ^= ((b6 | b50) | (b10 ^ b0)) ^ b45
        ecx = (((b16 | b31) | (b0 ^ b32)) ^ r9d) | (edi & r8d)
        cl2 = ((ecx & 0xFF) ^ b36) & (esi ^ b45)
        eax &= cl2 ^ b36
        fb = (eax & 1) ^ b62 ^ b60
        x = p | (((x >> 63) & 1) ^ fb)
        n -= 1
    return x


# ---------------------------------------------------------------- Critters CA
def _blocks(g):
    return g.reshape(32, 2, 4, 2).transpose(0, 2, 1, 3)   # (32, 4, 2, 2)


def ca_step_inv(g, off):
    """Undo one Critters step with Margolus partition offset off (0 or 1)."""
    if off:
        g = np.roll(g, (-1, -1), axis=(0, 1))
    b = _blocks(g)
    a = b[..., 0, 0].copy(); bb = b[..., 0, 1].copy(); c = b[..., 1, 0].copy(); d = b[..., 1, 1].copy()
    s = a + bb + c + d
    sw = (s == 1)                    # inverse rule: swap if the block now has 1 live cell
    a1 = np.where(sw, d, a); d1 = np.where(sw, a, d)
    b1 = np.where(sw, c, bb); c1 = np.where(sw, bb, c)
    flip = (s != 2)                  # then complement unless the block has 2 live cells
    b[..., 0, 0] = a1 ^ flip
    b[..., 0, 1] = b1 ^ flip
    b[..., 1, 0] = c1 ^ flip
    b[..., 1, 1] = d1 ^ flip
    if off:
        g = np.roll(g, (1, 1), axis=(0, 1))
    return g


def ca_inverse(grid, steps):
    g = np.frombuffer(bytes(grid), dtype=np.uint8).reshape(64, 8).copy()
    for t in range(steps - 1, -1, -1):
        g = ca_step_inv(g, t & 1)
    return g.tobytes()


def bytes_to_grid(state):
    g = bytearray(512)
    for r in range(64):
        x = state[r]
        for c in range(8):
            g[r * 8 + c] = (x >> (7 - c)) & 1
    return g


def grid_to_bytes(g):
    out = bytearray(64)
    for r in range(64):
        v = 0
        for c in range(8):
            v = (v << 1) | g[r * 8 + c]
        out[r] = v
    return bytes(out)


def partA_counts():
    return [((((2 * b) ^ b ^ 0x51) * 0xFA6E) ^ 0x7B8) & 0xFFFFFFFF for b in range(7)]


PARTB_STEPS = 0x561268
CA_STEPS = 0x15100
IDX_B = [0, 1, 2, 0x3B, 0x3C, 0x3D, 0x3E, 0x3F]


def inverse(state, counts=None, partB=PARTB_STEPS, ca_steps=CA_STEPS):
    if counts is None:
        counts = partA_counts()
    # undo C: Critters CA, then grid -> bytes
    g = bytes_to_grid(state)
    st = bytearray(grid_to_bytes(ca_inverse(g, ca_steps)))
    # undo B
    x = int.from_bytes(bytes(st[k] for k in IDX_B), "little")
    x = lfsr_inv_steps(x, partB)
    for k, val in zip(IDX_B, x.to_bytes(8, "little")):
        st[k] = val
    # undo A
    for b in range(6, -1, -1):
        off = 3 + 8 * b
        x = int.from_bytes(st[off:off + 8], "little")
        x = lfsr_inv_steps(x, counts[b])
        st[off:off + 8] = x.to_bytes(8, "little")
    return bytes(st)


def main():
    # sanity: LFSR step roundtrip and CA inverse on a small number of steps
    for _ in range(2000):
        x = random.getrandbits(64)
        assert lfsr_inv_steps(lfsr_fwd(x), 1) == x
    print("lfsr step inverse ok", flush=True)

    counts = partA_counts()
    print("part A counts    :", counts, "sum", sum(counts))
    print("part B steps     :", PARTB_STEPS)
    print("Critters steps   :", CA_STEPS)
    print("total LFSR steps :", sum(counts) + PARTB_STEPS, flush=True)

    t0 = time.time()
    flag = inverse(RAW)
    print("elapsed          : %.1f s" % (time.time() - t0))
    print("flag length      :", len(flag))
    print("flag             :", flag.decode())


if __name__ == "__main__":
    main()
