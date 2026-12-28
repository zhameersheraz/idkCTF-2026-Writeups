#!/usr/bin/env python3
"""optimization3 - idktheCTF 2026

Stripped PIE, built around a permutation polynomial mod 2^64 (Rivest 2001,
"Permutation Polynomials Modulo 2^w").

scramble(state[64]) for each 8-byte word b = 0..7 does:

    mix(state)                                   # in-place 64-byte mix
    w = u64_le(state[8b:8b+8])
    w = g(w) repeated n_b times                  # n_b = ((4b | b) * 0x4eec6) ^ 0x95caa
    state[8b:8b+8] = w

with

    f(x) = 0xdcf20 x^8 + 0x12d57ba x^7 + 0x135754 x^6 + 0xcbf01 x^5 + 0x51b x^4
           + 0x20b5 x^3 + 0x1ff x^2 + 0x138d x + 0x13          (a permutation polynomial)
    g(x) = (((x^6 & 0xa9c0) + (x^2 | 0xa8f4b) + f(x)) ^ 0x1bf0) + ((x^13 << 3) ^ 0x5b00)

g is a compatible bijection mod 2^64 (g(x + 2^k) = g(x) + 2^k mod 2^(k+1)), so the
cipher is inverted word by word from b = 7 down to 0 with g^-1 and mix^-1.

To make g^-1 fast, note that g(x) = P(x) + C(x mod 2^20) with the polynomial
P(x) = 8x^13 + f(x) + x^2 and P'(x) odd for every x.  A 2^20 table gives x mod 2^20
and the correction C; two Newton lifting steps (20 -> 40 -> 64 bits) finish the inverse.
The total is about 44 million g^-1 calls, so this takes a few minutes in CPython.
"""
import array
import os
import random
import time

M = (1 << 64) - 1
MASK20 = (1 << 20) - 1
MASK24 = (1 << 24) - 1
MASK40 = (1 << 40) - 1

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = bytes.fromhex(open(os.path.join(HERE, "output.txt")).read().strip())
assert len(RAW) == 64


# ---------------------------------------------------------------- f, g, P
def f(x):
    x &= M
    return (0xdcf20 * pow(x, 8, 1 << 64) + 0x12d57ba * pow(x, 7, 1 << 64)
            + 0x135754 * pow(x, 6, 1 << 64) + 0xcbf01 * pow(x, 5, 1 << 64)
            + 0x51b * pow(x, 4, 1 << 64) + 0x20b5 * pow(x, 3, 1 << 64)
            + 0x1ff * pow(x, 2, 1 << 64) + 0x138d * x + 0x13) & M


def g(x):
    x &= M
    a = ((pow(x, 6, 1 << 64) & 0xa9c0) + ((x * x) & M | 0xa8f4b) + f(x)) & M
    a ^= 0x1bf0
    b = ((pow(x, 13, 1 << 64) << 3) & M) ^ 0x5b00
    return (a + b) & M


# P(x) = g(x) - C(x mod 2^20) = 8x^13 + f(x) + x^2, coefficients a_d for d = 0..13
A = [0] * 14
A[0] = 0x13; A[1] = 0x138d; A[2] = 0x200; A[3] = 0x20b5; A[4] = 0x51b
A[5] = 0xcbf01; A[6] = 0x135754; A[7] = 0x12d57ba; A[8] = 0xdcf20; A[13] = 8
D1 = [d * A[d] for d in range(1, 14)]                       # P'
D2 = [d * (d - 1) // 2 * A[d] for d in range(2, 14)]        # P'' / 2
D3 = [d * (d - 1) * (d - 2) // 6 * A[d] for d in range(3, 14)]  # P''' / 6


def evalpoly(coeffs, x, mod):
    r = 0
    for c in reversed(coeffs):
        r = (r * x + c) % mod
    return r


# ---------------------------------------------------------------- tables
def build_tables():
    n = 1 << 20
    T = array.array("I", [0]) * n          # inverse of g mod 2^20
    Ctab = array.array("Q", [0]) * n       # C(x0) = g(x0) - P(x0)
    Pf = array.array("Q", [0]) * n         # P(x0) mod 2^64
    P1 = array.array("Q", [0]) * n         # P'(x0) mod 2^64
    P2 = array.array("I", [0]) * n         # P''(x0)/2 mod 2^24
    P3 = array.array("B", [0]) * n         # P'''(x0)/6 mod 16
    IP0 = array.array("I", [0]) * n        # 1 / P'(x0) mod 2^20
    for x in range(n):
        gx = g(x)
        T[gx & MASK20] = x
        px = evalpoly(A, x, 1 << 64)
        Ctab[x] = (gx - px) & M
        Pf[x] = px
        p1 = evalpoly(D1, x, 1 << 64)
        P1[x] = p1
        P2[x] = evalpoly(D2, x, 1 << 24)
        P3[x] = evalpoly(D3, x, 16)
        IP0[x] = pow(p1 & MASK20, -1, 1 << 20)
    return T, Ctab, Pf, P1, P2, P3, IP0


T, Ctab, Pf, P1, P2, P3, IP0 = build_tables()


def g_inv(y, T=T, Ctab=Ctab, Pf=Pf, P1=P1, P2=P2, P3=P3, IP0=IP0):
    x0 = T[y & MASK20]                              # x mod 2^20
    Y = (y - Ctab[x0]) & M                          # target for P(x)
    # Newton step 1: 20 -> 40 bits
    t1 = (((Y - Pf[x0]) & MASK40) >> 20) * IP0[x0] & MASK20
    # P(x0 + 2^20 t1) by Taylor (terms of degree >= 4 vanish mod 2^64)
    px1 = (Pf[x0] + (t1 << 20) * P1[x0]
           + ((((t1 * t1) & MASK24) * P2[x0]) & MASK24) * (1 << 40)
           + ((((t1 * t1 * t1) & 15) * P3[x0]) & 15) * (1 << 60)) & M
    # Newton step 2: 40 -> 64 bits
    d2 = (Y - px1) & M
    dp1 = (P1[x0] + (t1 << 20) * (P2[x0] << 1)) & MASK24   # P'(x0 + 2^20 t1) mod 2^24
    t2 = ((d2 >> 40) * pow(dp1, -1, 1 << 24)) & MASK24
    return x0 | (t1 << 20) | (t2 << 40)


# ---------------------------------------------------------------- 64-byte mix
def rol8(d):
    return ((d << 1) | (d >> 7)) & 0xFF


def mix(state):
    st = list(state)
    for i in range(64):
        d = 0
        for j in range(64):
            if j != i:
                d ^= st[j]
        st[i] = (st[i] + rol8(d)) & 0xFF
    return bytes(st)


def mix_inv(state):
    st = list(state)
    for i in range(63, -1, -1):
        d = 0
        for j in range(64):
            if j != i:
                d ^= st[j]
        st[i] = (st[i] - rol8(d)) & 0xFF
    return bytes(st)


def counts():
    # ebx = 4*b; ebx |= b; ebx *= 0x4eec6; ebx ^= 0x95caa
    return [(((4 * b) | b) * 0x4EEC6) ^ 0x95CAA for b in range(8)]


def main():
    # sanity checks
    for _ in range(2000):
        y = random.getrandbits(64)
        assert g(g_inv(y)) == y
    for _ in range(20):
        s = bytes(random.getrandbits(8) for _ in range(64))
        assert mix_inv(mix(s)) == s

    cnt = counts()
    print("ciphertext bytes :", len(RAW))
    print("word counts      :", cnt, "total", sum(cnt), flush=True)

    state = bytearray(RAW)
    t0 = time.time()
    for b in range(7, -1, -1):
        n = cnt[b]
        w = int.from_bytes(state[8 * b:8 * b + 8], "little")
        while n:
            w = g_inv(w)
            n -= 1
        state[8 * b:8 * b + 8] = w.to_bytes(8, "little")
        state = bytearray(mix_inv(state))
        print("word", b, "done, %.1f s elapsed" % (time.time() - t0), flush=True)

    flag = bytes(state)
    print("flag length      :", len(flag))
    print("flag             :", flag.decode())


if __name__ == "__main__":
    main()
