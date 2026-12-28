#!/usr/bin/env python3
"""Stonkfish - idktheCTF 2026

The handout page embeds 100 chess broadcasts (SFG2) and a C chess engine.
For every non-forced Stonkfish move the engine computes its top two moves and
calls prng_next_bit(): 0 chooses top-1, 1 chooses top-2.

PRNG:
    h      = SHA256(opponent)[:16]             (big-endian 128-bit)
    S0     = gf2_mul(seed, h)                  in GF(2^128), x^128+x^7+x^2+x+1
    bit    = msb(S) & msb(step(S))             (two LFSR steps per choice)

For a choice bit c=1, both msb terms are 1, which gives two linear equations
over GF(2) in the 128 seed bits.  With 496 choice-1 moves there are 992
equations; the rank is 128/128, so the seed is unique.  A c=0 choice is the
2-CNF clause (msb1=0 OR msb2=0), checked during replay.

The seed is the AES-128-GCM key for FLAG_CT_B64, with FLAG_IV_B64 as the IV.

Usage:
    python3 solve.py [stonkfish.html] [engine_moves.json]
"""
import base64
import hashlib
import json
import re
import sys
from pathlib import Path

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

EXPECTED_FLAG = "idk{1_h0p3_y0u_3nj0y3d_my_f1n4l_f1shy_ch4l1}"
MASK = (1 << 128) - 1
POLY = 0x87


def xtime(a):
    msb = (a >> 127) & 1
    a = (a << 1) & MASK
    if msb:
        a ^= POLY
    return a


def gf_mul(a, b):
    r = 0
    while b:
        if b & 1:
            r ^= a
        b >>= 1
        a = xtime(a)
    return r


def h_opponent(name):
    digest = hashlib.sha256(name.encode("utf-8")).digest()
    return int.from_bytes(digest[:16], "big")


def game_masks(h, max_t):
    """masks[t] bit i = msb(x^t * h * x^i), i=0..127."""
    states = [gf_mul(h, 1 << i) for i in range(128)]
    masks = []
    for _ in range(max_t):
        m = 0
        for i, st in enumerate(states):
            if (st >> 127) & 1:
                m |= 1 << i
            states[i] = xtime(st)
        masks.append(m)
    return masks


def add_equation(basis, mask, rhs):
    while mask:
        p = mask.bit_length() - 1
        if p in basis:
            bm, br = basis[p]
            mask ^= bm
            rhs ^= br
        else:
            basis[p] = (mask, rhs)
            return True
    if rhs:
        raise SystemExit("inconsistent linear system")
    return False


def solve_basis(basis):
    x = 0
    for p in sorted(basis):
        mask, rhs = basis[p]
        val = rhs ^ ((mask & x).bit_count() & 1)
        if val:
            x |= 1 << p
    return x


def verify(seed, records):
    by_game = {}
    for r in records:
        if not r["forced"]:
            by_game.setdefault((r["game"], r["opp"]), []).append(r)
    ok = bad = 0
    for (g, opp), recs in by_game.items():
        st = gf_mul(seed, h_opponent(opp))
        for r in sorted(recs, key=lambda z: z["ply"]):
            b1 = st >> 127
            st = xtime(st)
            b2 = st >> 127
            st = xtime(st)
            bit = b1 & b2
            top = r["top"]
            if len(top) < 2:
                bad += 1
                continue
            want = 0 if r["played"] == top[0] else (1 if r["played"] == top[1] else -1)
            if want != bit:
                bad += 1
            else:
                ok += 1
    return ok, bad


def parse_sfg_counts(html):
    m = re.search(r'const SFG_B64 = "([^"]*)"', html)
    b = base64.b64decode(m.group(1))
    assert b[:4] in (b"SFG1", b"SFG2")
    num = b[4] | (b[5] << 8)
    off = 6
    opps = set()
    plies = 0
    for _ in range(num):
        flags = b[off]; off += 1
        n = b[off]; off += 1
        opps.add(b[off:off + n].decode("utf-8")); off += n
        p = b[off] | (b[off + 1] << 8); off += 2
        plies += p
        off += p * (3 if b[:4] == b"SFG2" else 1)
    assert off == len(b)
    return num, len(opps), plies


def main():
    here = Path(__file__).resolve().parent
    html_path = Path(sys.argv[1]) if len(sys.argv) > 1 else here / "stonkfish.html"
    moves_path = Path(sys.argv[2]) if len(sys.argv) > 2 else here / "engine_moves.json"
    html = html_path.read_text(encoding="utf-8", errors="replace")
    records = json.loads(moves_path.read_text())

    num_games, num_opps, plies = parse_sfg_counts(html)
    forced = sum(r["forced"] for r in records)
    nonforced = [r for r in records if not r["forced"]]
    print("Stonkfish seed recovery")
    print(f"[*] SFG2 handout: {num_games} games, {num_opps} opponents, {plies} plies")
    print(f"[*] Stonkfish moves: {len(records)} ({forced} forced, {len(nonforced)} PRNG choices)")

    by_game = {}
    for r in nonforced:
        by_game.setdefault((r["game"], r["opp"]), []).append(r)
    basis = {}
    ones = zeros = 0
    for (g, opp), recs in sorted(by_game.items()):
        recs = sorted(recs, key=lambda z: z["ply"])
        masks = game_masks(h_opponent(opp), 2 * len(recs))
        for j, r in enumerate(recs):
            top = r["top"]
            if len(top) < 2:
                raise SystemExit(f"non-forced move without top2: {r}")
            if r["played"] == top[0]:
                c = 0
            elif r["played"] == top[1]:
                c = 1
            else:
                raise SystemExit(f"played move not in top2: {r}")
            if c == 1:
                ones += 1
                add_equation(basis, masks[2 * j], 1)
                add_equation(basis, masks[2 * j + 1], 1)
            else:
                zeros += 1
    print(f"[*] choices: top1={zeros}, top2={ones}; linear rank={len(basis)}/128")
    if len(basis) != 128:
        raise SystemExit("linear system is not full rank; need the clause solver")
    seed = solve_basis(basis)
    print(f"[+] seed = {seed:032x}")
    ok, bad = verify(seed, records)
    print(f"[*] replay: {ok}/{len(nonforced)} choices match, {bad} mismatches")
    if bad:
        raise SystemExit("seed failed replay")

    iv = base64.b64decode(re.search(r'const FLAG_IV_B64 = "([^"]*)"', html).group(1))
    ct = base64.b64decode(re.search(r'const FLAG_CT_B64 = "([^"]*)"', html).group(1))
    key = seed.to_bytes(16, "big")
    flag = AESGCM(key).decrypt(iv, ct, None).decode()
    print(f"[*] AES-128-GCM: key=seed, iv={iv.hex()}, ct+tag={len(ct)} bytes")
    print(f"[+] flag: {flag}")
    assert flag == EXPECTED_FLAG


if __name__ == "__main__":
    main()
