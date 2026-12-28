#!/usr/bin/env python3
"""Polyleak - idktheCTF 2026

We are given three polynomial equations modulo a 1025-bit prime p, plus an RSA
ciphertext x^65537 mod N:

    leak1 = a*x^4 + b*y^4 + c*x^3*y                  (mod p)
    leak2 = d*x^3 + e*y^3 + f*x^2*z                  (mod p)
    leak3 = g*z^2 + h*x*y + i*y^2                    (mod p)

The unknowns are x (the flag padded to 128 bytes), y and z.  Three equations in
three unknowns should have finitely many solutions, and x is pinned down by the
RSA ciphertext.

Eliminate z from leak2:

    z = (leak2 - d*x^3 - e*y^3) / (f*x^2)           (mod p)

Substitute that into leak3 and clear (f*x^2)^2:

    E1(x,y) = a*x^4 + b*y^4 + c*x^3*y - leak1
    E2(x,y) = g*(leak2 - d*x^3 - e*y^3)^2
              + (h*x*y + i*y^2 - leak3)*(f*x^2)^2

Both are polynomials in y over GF(p).  Their resultant with respect to y is a
univariate polynomial R(x) of degree 24.  R is recovered by evaluating the
resultant at 60 small x values, interpolating through the first 25 (degree 24),
and checking the other 35.  R has only three roots in GF(p); exactly one of them
satisfies x^65537 = ciphertext (mod N).

Usage:
    python3 solve.py [output.txt]
"""

import os
import random
import re
import sys
import time

EXPECTED_FLAG = "idk{7h3S3_tHR33_L3ak5_4rE_En0u6h!?_385690a87949f27c407b51827a9e}"

# ---------------------------------------------------------------------------
# Polynomial arithmetic over GF(p), coefficients low-to-high
# ---------------------------------------------------------------------------

P = 0  # modulus, set in main()


def ptrim(a):
    while a and a[-1] % P == 0:
        a.pop()
    return a


def psub(a, b):
    n = max(len(a), len(b))
    r = [0] * n
    for j in range(n):
        r[j] = ((a[j] if j < len(a) else 0) - (b[j] if j < len(b) else 0)) % P
    return ptrim(r)


def pmul(a, b):
    if not a or not b:
        return []
    r = [0] * (len(a) + len(b) - 1)
    for j, av in enumerate(a):
        if av:
            for k, bv in enumerate(b):
                if bv:
                    r[j + k] = (r[j + k] + av * bv) % P
    return ptrim(r)


def pdivmod(a, b):
    a = a[:]
    b = ptrim(b[:])
    inv = pow(b[-1], -1, P)
    q = [0] * max(0, len(a) - len(b) + 1)
    while len(a) >= len(b):
        d = len(a) - len(b)
        coef = a[-1] * inv % P
        q[d] = coef
        for j, bv in enumerate(b):
            a[d + j] = (a[d + j] - coef * bv) % P
        ptrim(a)
    return ptrim(q), a


def pgcd(a, b):
    a = ptrim(a[:])
    b = ptrim(b[:])
    while b:
        _, r = pdivmod(a, b)
        a, b = b, r
    if a:
        inv = pow(a[-1], -1, P)
        a = [v * inv % P for v in a]
    return a


def ppowmod(base, exp, mod):
    res = [1]
    base = pdivmod(base, mod)[1]
    while exp:
        if exp & 1:
            res = pdivmod(pmul(res, base), mod)[1]
        base = pdivmod(pmul(base, base), mod)[1]
        exp >>= 1
    return res


def roots_mod(f, seed=12345):
    """All distinct roots of f in GF(p), via gcd(f, x^p-x) and Cantor-Zassenhaus."""
    f = ptrim(f[:])
    if len(f) <= 1:
        return []
    xp = ppowmod([0, 1], P, f)
    g = pgcd(f, psub(xp, [0, 1]))
    roots = []
    stack = [g] if len(g) > 1 else []
    rng = random.Random(seed)
    while stack:
        h = stack.pop()
        deg = len(h) - 1
        if deg <= 0:
            continue
        if deg == 1:
            roots.append((-h[0] * pow(h[1], -1, P)) % P)
            continue
        while True:
            a0 = rng.randrange(P)
            t = ppowmod([a0, 1], (P - 1) // 2, h)
            d = pgcd(h, psub(t, [1]))
            if 0 < len(d) - 1 < deg:
                q, _ = pdivmod(h, d)
                stack.append(d)
                stack.append(q)
                break
    return sorted(roots)


# ---------------------------------------------------------------------------
# Resultant by a 10x10 Sylvester determinant over GF(p)
# ---------------------------------------------------------------------------

def det_mod(M):
    M = [row[:] for row in M]
    n = len(M)
    det = 1
    for col in range(n):
        piv = next((r for r in range(col, n) if M[r][col] % P), None)
        if piv is None:
            return 0
        if piv != col:
            M[col], M[piv] = M[piv], M[col]
            det = (-det) % P
        pv = M[col][col] % P
        det = det * pv % P
        inv = pow(pv, -1, P)
        Mc = M[col]
        for r in range(col + 1, n):
            if M[r][col] % P:
                fac = M[r][col] * inv % P
                Mr = M[r]
                for cc in range(col, n):
                    Mr[cc] = (Mr[cc] - fac * Mc[cc]) % P
    return det


def resultant_at(x0, a, b, c, d, e, f, g, h, i, L1, L2, L3):
    # P(y) = b*y^4 + c*x^3*y + a*x^4 - L1
    P_y = [(a * pow(x0, 4, P) - L1) % P, c * pow(x0, 3, P) % P, 0, 0, b % P]
    # Q(y) = g*(L2 - d*x^3 - e*y^3)^2 + (h*x*y + i*y^2 - L3)*(f*x^2)^2
    T = (L2 - d * pow(x0, 3, P)) % P
    F2 = pow(f * pow(x0, 2, P) % P, 2, P)
    Q_y = [0] * 7
    Q_y[0] = (g * T * T - F2 * L3) % P
    Q_y[1] = F2 * h * x0 % P
    Q_y[2] = F2 * i % P
    Q_y[3] = (-2 * g * T * e) % P
    Q_y[6] = g * e * e % P
    m, n = 4, 6
    size = m + n
    M = [[0] * size for _ in range(size)]
    for k in range(n):
        for j in range(m + 1):
            M[k][k + j] = P_y[m - j] % P
    for k in range(m):
        for j in range(n + 1):
            M[n + k][k + j] = Q_y[n - j] % P
    return det_mod(M)


def interpolate_newton(ys):
    """Monomial coefficients (low-to-high) of the degree < len(ys) polynomial
    through x = 0, 1, ..., len(ys)-1, over GF(p)."""
    k = len(ys)
    diff = ys[:]
    newton = []
    for _ in range(k):
        newton.append(diff[0])
        diff = [(diff[j + 1] - diff[j]) % P for j in range(len(diff) - 1)]
    mono = [0] * k
    fall = [1]
    fact = 1
    for j, cf in enumerate(newton):
        if j > 0:
            nf = [0] * (len(fall) + 1)
            for t, v in enumerate(fall):
                nf[t] = (nf[t] - (j - 1) * v) % P
                nf[t + 1] = (nf[t + 1] + v) % P
            fall = nf
            fact = fact * j % P
        scale = cf * pow(fact, -1, P) % P
        for t, v in enumerate(fall):
            mono[t] = (mono[t] + scale * v) % P
    return ptrim(mono)


def eval_poly(coeffs, x0):
    acc = 0
    for coef in reversed(coeffs):
        acc = (acc * x0 + coef) % P
    return acc


def parse_output(path):
    vals = {}
    for line in open(path, encoding="utf-8"):
        m = re.match(r"(\w+) = (\d+)", line.strip())
        if m:
            vals[m.group(1)] = int(m.group(2))
    return vals


def main():
    global P
    here = os.path.dirname(os.path.abspath(__file__))
    path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "output.txt")
    v = parse_output(path)
    P = v["modulus"]
    N, ct = v["N"], v["ciphertext"]
    a, b, c, d, e, f, g, h, i = [v[k] for k in "abcdefghi"]
    L1, L2, L3 = v["leak1"], v["leak2"], v["leak3"]

    t0 = time.time()
    print("Polyleak - three polynomial leaks and one RSA ciphertext")
    print(f"[*] p is {P.bit_length()} bits, N is {N.bit_length()} bits")
    print("[*] leak2 is linear in z; substitute z into leak3")

    xs = list(range(60))
    vals = [resultant_at(x0, a, b, c, d, e, f, g, h, i, L1, L2, L3) for x0 in xs]
    coeffs = interpolate_newton(vals[:25])
    deg = len(coeffs) - 1
    extra_ok = sum(eval_poly(coeffs, x0) == y0 for x0, y0 in zip(xs[25:], vals[25:]))
    print(f"[1] Res_y(E1, E2) has degree {deg}; 25 points interpolate, {extra_ok}/35 extra match")

    roots = roots_mod(coeffs)
    print(f"[2] roots of R(x) in GF(p): {len(roots)}")
    winner = None
    for r in roots:
        ok = pow(r, 65537, N) == ct
        print(f"    x = {hex(r)[:18]}...  ({r.bit_length():4d} bits)  rsa={'YES' if ok else 'no'}")
        if ok:
            winner = r
    if winner is None:
        raise SystemExit("no root matches the RSA ciphertext")

    # Recover a matching (y, z) and check all three leaks explicitly.
    x = winner
    P_y = [(a * pow(x, 4, P) - L1) % P, c * pow(x, 3, P) % P, 0, 0, b % P]
    ys = roots_mod(P_y)
    pair = None
    for y in ys:
        z = (L2 - d * pow(x, 3, P) - e * pow(y, 3, P)) % P
        z = z * pow(f * pow(x, 2, P) % P, -1, P) % P
        if (g * z * z + h * x * y + i * y * y - L3) % P == 0:
            pair = (y, z)
            break
    if pair is None:
        raise SystemExit("RSA root does not lift to (y, z)")
    y, z = pair
    ok1 = (a * pow(x, 4, P) + b * pow(y, 4, P) + c * pow(x, 3, P) * y - L1) % P == 0
    ok2 = (d * pow(x, 3, P) + e * pow(y, 3, P) + f * pow(x, 2, P) * z - L2) % P == 0
    ok3 = (g * z * z + h * x * y + i * y * y - L3) % P == 0
    print(f"[3] lifted y = {hex(y)[:18]}..., z = {hex(z)[:18]}...")
    print(f"    leak1={'OK' if ok1 else 'FAIL'}  leak2={'OK' if ok2 else 'FAIL'}  leak3={'OK' if ok3 else 'FAIL'}")

    raw = x.to_bytes(128, "big")
    end = raw.index(b"}") + 1
    flag = raw[:end].decode()
    pad = raw[end:]
    print(f"[4] x is 128 bytes: {end} flag bytes + {len(pad)} padding bytes")
    print(f"    padding starts {pad[:12].hex()}")
    print(f"[+] flag: {flag}")

    assert flag == EXPECTED_FLAG
    assert pow(x, 65537, N) == ct
    assert ok1 and ok2 and ok3
    print(f"[+] verified: RSA root, all three leaks, expected flag ({time.time()-t0:.1f}s)")


if __name__ == "__main__":
    main()
