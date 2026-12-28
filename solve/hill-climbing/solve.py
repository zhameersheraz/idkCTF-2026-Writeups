#!/usr/bin/env python3
"""Hill_Climbing - idktheCTF 2026

The handout is a 9x9 Hill cipher over A-Z.  Letters are encrypted in blocks of
nine (A=0, ..., Z=25), the same key matrix is used for every block, and every
non-letter (spaces, punctuation, digits, braces) is copied through untouched.

Recovery is a known-plaintext attack, the weakness the plaintext article itself
describes: a dimension-9 Hill cipher has 9*9 = 81 key entries, so enough known
plaintext/ciphertext letters give a linear system over Z_26.  The cribs below
are the opening sentence (blocks 0-8, with the unknown 10-letter word left out),
plus two phrases that occur later in the article:

    "American mathematician Lester S. Hill"  at letter 146
    "Advanced Encryption Standard (AES)"     at letter 2566

For each row of the decryption matrix D (P = D * C mod 26) the known letters
give a linear system.  Z_26 is not a field, so it is solved modulo 2 and
modulo 13 (both fields) and the two solutions are combined with CRT.

Usage:
    python3 solve.py [ciphertext.txt]
"""

import os
import re
import sys
import textwrap

# (letter position in the ciphertext stream, plaintext letters at that position)
CRIBS = [
    (0, "THEHILLCIPHERISAPOLYGRAPHICSUBSTITUTIONCIPHERTHATUSESM"),
    (54, "ATRIX"),          # block 6 coords 0-4 (the unknown word starts at 59)
    (69, "TOE"),            # block 7 coords 6-8 ("to e...")
    (72, "NCRYPTGRO"),      # block 8 ("...encrypt gro...", see notes: GRO not BLO)
    (146, "AMERICANMATHEMATICIANLESTERSHILL"),
    (2566, "ADVANCEDENCRYPTIONSTANDARDAES"),
]

EXPECTED = "idk{y0u_c4nt_u53_h1l1_c1imb1ng_f0r_h11l_c1ph3r_dd76d36d84555c79}"


def solve_mod(A, b, p):
    """Solve A x = b over GF(p); return (x, rank) or None if inconsistent."""
    m, n = len(A), len(A[0])
    M = [[A[i][j] % p for j in range(n)] + [b[i] % p] for i in range(m)]
    row, pivots = 0, []
    for col in range(n):
        sel = next((r for r in range(row, m) if M[r][col] % p), None)
        if sel is None:
            continue
        M[row], M[sel] = M[sel], M[row]
        inv = pow(M[row][col], -1, p)
        M[row] = [(v * inv) % p for v in M[row]]
        for r in range(m):
            if r != row and M[r][col] % p:
                f = M[r][col]
                M[r] = [(M[r][c] - f * M[row][c]) % p for c in range(n + 1)]
        pivots.append(col)
        row += 1
        if row == m:
            break
    for r in range(row, m):
        if all(M[r][c] % p == 0 for c in range(n)) and M[r][n] % p:
            return None
    x = [0] * n
    for r, col in enumerate(pivots):
        x[col] = M[r][n] % p
    return x, len(pivots)


def crt26(a2, a13):
    """x mod 26 with x = a2 (mod 2), x = a13 (mod 13)."""
    return next(x for x in range(26) if x % 2 == a2 % 2 and x % 13 == a13 % 13)


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "ciphertext.txt")
    text = open(path, encoding="utf-8").read()
    letters = "".join(c.upper() for c in text if c.isalpha())
    n_blocks = len(letters) // 9
    assert len(letters) == n_blocks * 9, "letter count is not a multiple of 9"
    blocks = [[ord(c) - 65 for c in letters[9 * j:9 * j + 9]] for j in range(n_blocks)]
    print(f"ciphertext: {len(letters)} letters = {n_blocks} blocks of 9")

    # The repeated 9-letter block is the clue for the dimension.
    seen = {}
    for j, b in enumerate(blocks):
        seen.setdefault("".join(chr(65 + v) for v in b), []).append(j)
    reps = {k: v for k, v in seen.items() if len(v) > 1}
    for k, v in sorted(reps.items(), key=lambda kv: kv[1][0]):
        print(f"  repeated block {k} at blocks {v}")

    known = {}
    for pos, phrase in CRIBS:
        for i, ch in enumerate(phrase):
            if pos + i in known:
                assert known[pos + i] == ch
            known[pos + i] = ch
    print(f"known plaintext letters: {len(known)} (need at least 9*9 = 81)")

    D2, D13 = [], []
    for p, rows in ((2, D2), (13, D13)):
        for i in range(9):
            A, b = [], []
            for pos, ch in sorted(known.items()):
                if pos % 9 == i:
                    A.append(blocks[pos // 9])
                    b.append(ord(ch) - 65)
            res = solve_mod(A, b, p)
            assert res is not None, f"inconsistent cribs mod {p}, row {i}"
            x, rank = res
            assert rank == 9, f"rank {rank} mod {p}, row {i} (need 9)"
            rows.append(x)
    D = [[crt26(D2[i][k], D13[i][k]) for k in range(9)] for i in range(9)]

    for pos, ch in known.items():
        vec = blocks[pos // 9]
        val = sum(D[pos % 9][k] * vec[k] for k in range(9)) % 26
        assert val == ord(ch) - 65, "recovered matrix fails a crib"
    print("decryption matrix D = K^-1 mod 26 (all cribs check):")
    for row in D:
        print("  [" + ", ".join(f"{v:2d}" for v in row) + "]")

    plain = []
    for vec in blocks:
        plain.append("".join(chr(65 + sum(D[i][k] * vec[k] for k in range(9)) % 26)
                             for i in range(9)))
    pt = "".join(plain)

    out, idx = [], 0
    for ch in text:
        if ch.isalpha():
            c = pt[idx]
            idx += 1
            out.append(c if ch.isupper() else c.lower())
        else:
            out.append(ch)
    plaintext = "".join(out)
    open(os.path.join(here, "plaintext.txt"), "w", encoding="utf-8").write(plaintext)

    paras = [p.strip() for p in re.split(r"\n\s*\n", plaintext) if p.strip()]
    print("plaintext starts:")
    for line in textwrap.wrap(paras[0].split(". ")[0] + ".", 84):
        print("  " + line)
    print("plaintext ends:")
    for line in textwrap.wrap(paras[-1], 84):
        print("  " + line)
    flag = re.search(r"idk\{[^}]+\}", plaintext).group(0)
    print("flag:", flag)
    print("check:", "matches expected" if flag == EXPECTED else "MISMATCH")


if __name__ == "__main__":
    main()
