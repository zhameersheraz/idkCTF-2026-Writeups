#!/usr/bin/env python3
"""twenty-four bytes (idktheCTF, crypto 300) - ECDSA with 192-bit nonces.

sign() draws k = int.from_bytes(os.urandom(24), "big"), so every nonce has
64 leading zero bits: 0 <= k < B = 2^192, while the secp256k1 order n is
256 bits.  Each signature leaks 64 bits of the private key through

    s_i * k_i = z_i + r_i * d  (mod n)
    k_i = t_i * d + u_i - n * l_i,   t_i = r_i/s_i, u_i = z_i/s_i (mod n).

Nine signatures leak 9 * 64 = 576 bits about the 256-bit d.  This is a
Hidden Number Problem.  The lattice below is a Kannan embedding of the
corresponding CVP: its short vector is

    (n*k_1, ..., n*k_m, B*d, n*B),

with all coordinates around n*B = 2^448.  LLL recovers it; dividing the
d-coordinate by B gives d, and dividing the first m coordinates by n gives
the nine small nonces.  The flag is then decrypted with

    key = sha256(d.to_bytes(32, "big")),  stream = shake_256(key).

Requires sympy for Matrix.lll (pip install sympy).

Run:  python3 solve.py
"""

import ast
import hashlib
from pathlib import Path

from sympy import Matrix

HERE = Path(__file__).resolve().parent

p = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEFFFFFC2F
n = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
G = (
    0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798,
    0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8,
)
B = 1 << 192  # nonce bound: 24 bytes from os.urandom


def point_add(P, Q):
    if P is None:
        return Q
    if Q is None:
        return P
    if P[0] == Q[0] and (P[1] + Q[1]) % p == 0:
        return None
    if P == Q:
        lam = 3 * P[0] * P[0] * pow(2 * P[1], -1, p) % p
    else:
        lam = (Q[1] - P[1]) * pow(Q[0] - P[0], -1, p) % p
    x = (lam * lam - P[0] - Q[0]) % p
    return (x, (lam * (P[0] - x) - P[1]) % p)


def point_mul(k, P):
    R = None
    while k:
        if k & 1:
            R = point_add(R, P)
        P = point_add(P, P)
        k >>= 1
    return R


def h(msg: bytes) -> int:
    return int.from_bytes(hashlib.sha256(msg).digest(), "big") % n


def load_output():
    lines = (HERE / "output.txt").read_text(encoding="utf-8").splitlines()
    Q = ast.literal_eval(lines[0].split("=", 1)[1].strip())
    sigs, ct = [], None
    for line in lines[1:]:
        if line.startswith("sig = "):
            msg, r, s = ast.literal_eval(line.split("=", 1)[1].strip())
            sigs.append((msg, r, s))
        elif line.startswith("ct = "):
            ct = bytes.fromhex(ast.literal_eval(line.split("=", 1)[1].strip()))
    return Q, sigs, ct


def decrypt(d: int, ct: bytes) -> bytes:
    key = hashlib.sha256(d.to_bytes(32, "big")).digest()
    stream = hashlib.shake_256(key).digest(len(ct))
    return bytes(a ^ b for a, b in zip(ct, stream))


def main() -> None:
    Q, sigs, ct = load_output()
    m = len(sigs)

    # k_i = t_i*d + u_i - n*l_i, with 0 <= k_i < B.
    ts, us = [], []
    for msg, r, s in sigs:
        inv_s = pow(s, -1, n)
        ts.append(r * inv_s % n)
        us.append(h(msg) * inv_s % n)

    # Basis rows: m rows for the n*l_i terms, one row for d, one row for the
    # Kannan embedding (the constant u_i, plus n*B in the last coordinate).
    dim = m + 2
    M = [[0] * dim for _ in range(dim)]
    for i in range(m):
        M[i][i] = n * n
    for i in range(m):
        M[m][i] = ts[i] * n
    M[m][m] = B
    for i in range(m):
        M[m + 1][i] = us[i] * n
    M[m + 1][m + 1] = n * B

    print(f"loaded {m} ECDSA signatures on secp256k1")
    print(f"nonce bound: k < B = 2^192 (64 leading zero bits per signature)")
    print(f"lattice: {dim} x {dim}, LLL with delta = 0.99")

    reduced = Matrix(M).lll(delta=0.99)

    d = None
    ks = None
    for idx, row in enumerate(reduced.tolist()):
        row = [int(x) for x in row]
        # Target vector: (n*k_1, ..., n*k_m, B*d, n*B).
        if abs(row[-1]) != n * B:
            continue
        if row[-1] < 0:
            row = [-x for x in row]
        if any(x % n for x in row[:m]) or row[m] % B:
            continue
        candidate_ks = [x // n for x in row[:m]]
        if not all(0 <= k < B for k in candidate_ks):
            continue
        candidate_d = (row[m] // B) % n
        if point_mul(candidate_d, G) != Q:
            continue
        if not all(
            (s * k - h(msg) - r * candidate_d) % n == 0
            for (msg, r, s), k in zip(sigs, candidate_ks)
        ):
            continue
        print(f"target row {idx}: last coordinate = n*B")
        d, ks = candidate_d, candidate_ks
        break

    if d is None:
        raise SystemExit("LLL did not return the target vector")

    print(f"d = 0x{d:064x}")
    print("nonce bit lengths:", [k.bit_length() for k in ks])
    print("all nonces < 2^192:", all(0 <= k < B for k in ks))
    print("d*G == Q:", point_mul(d, G) == Q)

    flag = decrypt(d, ct)
    print("flag:", flag.decode())


if __name__ == "__main__":
    main()
