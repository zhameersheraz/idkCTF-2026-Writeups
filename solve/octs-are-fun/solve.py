#!/usr/bin/env python3
"""Octs are fun! (idktheCTF, crypto 200) - octonion Diffie-Hellman.

A = g^a, B = g^b, shared = g^(ab), ct = flag XOR shake_256(sha256(shared)).

The octonions are non-associative, but the powers of a single element g lie in
the associative subalgebra F_p[g] = F_p[x]/(x^2 - t x + 1) with t = 2*g[0]
(here norm(g) = 1, and x^2 - t x + 1 is irreducible mod p, so F_p[g] = F_p^2).
The order of g divides p^2 - 1; computing it gives ord(g) = p + 1, which is
B-smooth (largest prime factor 1018091), so Pohlig-Hellman with baby-step
giant-step in F_p[g] recovers a and b, and shared = B^a = A^b decrypts the flag.

Run:  python3 solve.py
"""

import hashlib
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
FACTORS = [2, 372871, 688531, 118171, 667549, 216641, 108947, 765659, 119699,
           1018091, 276323, 862219, 644257, 883577, 670379]


def load_output() -> dict:
    ns = {}
    exec((HERE / "output.txt").read_text(encoding="utf-8"), {}, ns)
    return ns


def q_mul(x, y, p):
    a1, b1, c1, d1 = x
    a2, b2, c2, d2 = y
    return [
        (a1 * a2 - b1 * b2 - c1 * c2 - d1 * d2) % p,
        (a1 * b2 + b1 * a2 + c1 * d2 - d1 * c2) % p,
        (a1 * c2 - b1 * d2 + c1 * a2 + d1 * b2) % p,
        (a1 * d2 + b1 * c2 - c1 * b2 + d1 * a2) % p,
    ]


def q_conj(x, p):
    return [x[0] % p] + [-t % p for t in x[1:]]


def o_mul(x, y, p):
    a, b = x[:4], x[4:]
    c, d = y[:4], y[4:]
    left = [(s - t) % p for s, t in zip(q_mul(a, c, p), q_mul(q_conj(d, p), b, p))]
    right = [(s + t) % p for s, t in zip(q_mul(d, a, p), q_mul(b, q_conj(c, p), p))]
    return left + right


def o_pow(x, e, p):
    result = [1, 0, 0, 0, 0, 0, 0, 0]
    while e:
        if e & 1:
            result = o_mul(result, x, p)
        x = o_mul(x, x, p)
        e >>= 1
    return result


def main() -> None:
    d = load_output()
    p, g, A, B = d["p"], d["g"], d["A"], d["B"]
    ct = bytes.fromhex(d["ct"])

    # g^2 = t*g - 1, so powers of g live in F_p[g] as pairs (a, b) = a + b*g.
    t = (2 * g[0]) % p

    def to_pair(X):
        beta = X[1] * pow(g[1], -1, p) % p
        alpha = (X[0] - beta * g[0]) % p
        assert all((alpha * (1 if i == 0 else 0) + beta * g[i]) % p == X[i] for i in range(8))
        return alpha, beta

    def mul(x, y):
        a, b = x
        c, d = y
        return ((a * c - b * d) % p, (a * d + b * c + b * d * t) % p)

    def pw(x, e):
        r = (1, 0)
        while e:
            if e & 1:
                r = mul(r, x)
            x = mul(x, x)
            e >>= 1
        return r

    def bsgs(base, target, order):
        m = math.isqrt(order) + 1
        table = {}
        cur = (1, 0)
        for j in range(m):
            table.setdefault(cur, j)
            cur = mul(cur, base)
        step = pw(base, (-m) % order)
        cur = target
        for i in range(m + 1):
            if cur in table:
                return (i * m + table[cur]) % order
            cur = mul(cur, step)
        raise ValueError("dlog not found")

    order = p + 1
    G = (0, 1)
    pa, pb = to_pair(A), to_pair(B)

    def dlog(target):
        # Pohlig-Hellman over the small prime factors of p + 1, then CRT.
        residues, mods = [], []
        for q in FACTORS:
            h = pw(G, order // q)
            residues.append(bsgs(h, pw(target, order // q), q))
            mods.append(q)
        x, mod = 0, 1
        for r, m in zip(residues, mods):
            k = ((r - x) * pow(mod, -1, m)) % m
            x += mod * k
            mod *= m
        x %= order
        assert pw(G, x) == target
        return x

    a = dlog(pa)
    b = dlog(pb)
    print("a =", a)
    print("b =", b)
    assert o_pow(g, a, p) == A and o_pow(g, b, p) == B

    shared = o_pow(B, a, p)
    assert shared == o_pow(A, b, p), "shared secrets differ"
    print("shared[0] =", shared[0])
    print("shared[1] =", shared[1])
    print("(shared has 8 coefficients; the rest are omitted)")

    seed = hashlib.sha256(",".join(map(str, shared)).encode()).digest()
    keystream = hashlib.shake_256(seed).digest(len(ct))
    flag = bytes(x ^ y for x, y in zip(ct, keystream))
    print("flag:", flag.decode())


if __name__ == "__main__":
    main()
