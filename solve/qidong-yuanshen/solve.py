#!/usr/bin/env python3
"""Qidong Yuanshen (idktheCTF 2026, misc/forensics) solver.

usage: python solve.py <handout_dir> [--json out.json]

Reads irminsul_dump.raw.zst (or an already decompressed .raw) from the handout directory,
walks the page-table trees from the five candidate roots, decrypts the stream of the one
root whose map reduces to a spanning tree, rebuilds lam from the tree path-sum counts
(centroid decomposition, numba), and re-implements the checks of chall.sage in plain
Python (GF(2^8) linear algebra, Fermat factorization, CRT roots, core recovery).

Needs: numpy, numba, zstandard.
"""
import argparse
import hashlib
import json
import math
import os
import struct
import sys
import time
import zlib

import numpy as np
import zstandard
from numba import njit

PAGE = 4096
BODY = 4088
TARGET_MASK = (1 << 40) - 1
SENTINEL_KEY = 4000000000


# --------------------------------------------------------------------------- GF(2^8)
def _gf_tables():
    ex = [0] * 256
    lo = [0] * 256
    x = 1
    for i in range(255):
        ex[i] = x
        lo[x] = i
        x <<= 1
        if x & 256:
            x ^= 0x11D
    return ex, lo


EX, LO = _gf_tables()


def gmul(a, b):
    if a == 0 or b == 0:
        return 0
    return EX[(LO[a] + LO[b]) % 255]


def ginv(a):
    return EX[(255 - LO[a]) % 255]


def gdot(u, v):
    s = 0
    for i in range(len(u)):
        if u[i] and v[i]:
            s ^= gmul(u[i], v[i])
    return s


def matvec(M, v):
    return [gdot(row, v) for row in M]


def invert(M):
    n = len(M)
    A = [row[:] + [1 if i == j else 0 for j in range(n)] for i, row in enumerate(M)]
    for col in range(n):
        piv = None
        for r in range(col, n):
            if A[r][col]:
                piv = r
                break
        if piv is None:
            return None
        A[col], A[piv] = A[piv], A[col]
        iv = ginv(A[col][col])
        if iv != 1:
            A[col] = [gmul(x, iv) for x in A[col]]
        for r in range(n):
            if r != col and A[r][col]:
                f = A[r][col]
                Ar, Ac = A[r], A[col]
                for j in range(2 * n):
                    if Ac[j]:
                        Ar[j] ^= gmul(f, Ac[j])
    return [row[n:] for row in A]


# --------------------------------------------------------------------------- chall.sage helpers
def shk(seed, m):
    return hashlib.shake_256(seed).digest(m)


def ei(t):
    return str(t).encode("ascii") + b"\x00"


def divisors(m):
    ds = {1}
    d = 2
    while d * d <= m:
        while m % d == 0:
            m //= d
            ds |= {x * d for x in ds}
        d += 1
    if m > 1:
        ds |= {x * m for x in ds}
    return ds


def lvl2_roots(a, b, y):
    dd = a * a - 4 * (b - y)
    if dd <= 0:
        return []
    t = math.isqrt(dd)
    if t * t != dd or (t - a) % 2:
        return []
    return [(-a - t) // 2, (-a + t) // 2]


def gate_pair(lam):
    rho = int.from_bytes(lam[:8], "little") % (1 << 32)
    m = rho if rho >= 2 else rho + (1 << 32)
    while True:
        best = None
        for c in sorted(divisors(m)):
            d = m // c
            if c >= d:
                continue
            u = 4 * m
            p1 = 2 * (c + d)
            p2 = 2 * (d - c)
            r1 = (p1 * p1 - u * u) // 4
            r2 = (p2 * p2 - u * u) // 4
            a = -(r1 + r2)
            b = r1 * r2
            rts = lvl2_roots(a, b, 0)
            ok = len(rts) == 2
            if ok:
                l2 = []
                for rt in rts:
                    rr = lvl2_roots(a, b, rt)
                    ok = ok and len(rr) == 2
                    l2 += rr
                ok = ok and len(set(l2)) == 4
            if ok:
                key = (abs(a) + abs(b), a)
                if best is None or key < best[0]:
                    best = (key, (a, b))
        if best is not None:
            return best[1]
        m += 1 << 32


def fermat(n):
    a = math.isqrt(n)
    if a * a < n:
        a += 1
    d = a * a - n
    steps = 0
    while True:
        s = math.isqrt(d)
        if s * s == d:
            return a - s, a + s, steps
        a += 1
        d = a * a - n
        steps += 1


def roots_of_A(A, p, q):
    rp = pow(A % p, (p + 1) // 4, p)
    rq = pow(A % q, (q + 1) // 4, q)
    assert (rp * rp - A) % p == 0 and (rq * rq - A) % q == 0
    inv = pow(p, -1, q)
    n = p * q

    def crt(x, y):
        return (x + p * ((y - x) * inv % q)) % n

    roots = sorted({crt(x, y) for x in (rp, p - rp) for y in (rq, q - rq)})
    assert len(roots) == 4 and all(pow(r, 2, n) == A % n for r in roots)
    return roots


# --------------------------------------------------------------------------- centroid decomposition
@njit(cache=True)
def count_pairs(off, adj, aw, n, targets, maxT):
    removed = np.zeros(n, dtype=np.uint8)
    subsize = np.zeros(n, dtype=np.int32)
    maxchild = np.zeros(n, dtype=np.int32)
    parent = np.zeros(n, dtype=np.int32)
    order = np.zeros(n, dtype=np.int32)
    st_node = np.zeros(n, dtype=np.int32)
    st_par = np.zeros(n, dtype=np.int32)
    st_x = np.zeros(n, dtype=np.int32)
    st_p = np.zeros(n, dtype=np.int32)
    st_d = np.zeros((n, 7), dtype=np.int32)
    coll_d = np.zeros((n, 7), dtype=np.int32)
    cnt = np.zeros((7, maxT + 1), dtype=np.int64)
    touched = np.zeros((7, maxT + 1), dtype=np.int32)
    ntouch = np.zeros(7, dtype=np.int32)
    ans = np.zeros(7, dtype=np.int64)
    comp_stack = np.zeros(n, dtype=np.int32)
    comp_stack[0] = 0
    csp = 1
    while csp > 0:
        csp -= 1
        start = comp_stack[csp]
        if removed[start]:
            continue
        sp = 0
        st_node[0] = start
        st_par[0] = -1
        comp_size = 0
        while sp >= 0:
            x = st_node[sp]
            p = st_par[sp]
            sp -= 1
            parent[x] = p
            order[comp_size] = x
            comp_size += 1
            for i in range(off[x], off[x + 1]):
                y = adj[i]
                if y != p and not removed[y]:
                    sp += 1
                    st_node[sp] = y
                    st_par[sp] = x
        for i in range(comp_size):
            v = order[i]
            subsize[v] = 1
            maxchild[v] = 0
        for i in range(comp_size - 1, -1, -1):
            v = order[i]
            p = parent[v]
            if p >= 0:
                sv = subsize[v]
                subsize[p] += sv
                if sv > maxchild[p]:
                    maxchild[p] = sv
        cent = -1
        for i in range(comp_size):
            v = order[i]
            rest = comp_size - subsize[v]
            mx = rest if rest > maxchild[v] else maxchild[v]
            if mx * 2 <= comp_size:
                cent = v
                break
        for k in range(7):
            cnt[k, 0] = 1
            touched[k, 0] = 0
            ntouch[k] = 1
        for eidx in range(off[cent], off[cent + 1]):
            y = adj[eidx]
            if removed[y]:
                continue
            ok0 = False
            for k in range(7):
                if aw[eidx, k] <= targets[k]:
                    ok0 = True
            if not ok0:
                continue
            top = 0
            st_x[0] = y
            st_p[0] = cent
            for k in range(7):
                st_d[0, k] = aw[eidx, k]
            collected = 0
            while top >= 0:
                x = st_x[top]
                p = st_p[top]
                for k in range(7):
                    coll_d[collected, k] = st_d[top, k]
                for k in range(7):
                    dk = coll_d[collected, k]
                    if dk <= targets[k]:
                        ans[k] += cnt[k, targets[k] - dk]
                top -= 1
                for j in range(off[x], off[x + 1]):
                    z = adj[j]
                    if z == p or removed[z]:
                        continue
                    anyok = False
                    for k in range(7):
                        nd = coll_d[collected, k] + aw[j, k]
                        if nd <= targets[k]:
                            anyok = True
                    if anyok:
                        top += 1
                        st_x[top] = z
                        st_p[top] = x
                        for k in range(7):
                            st_d[top, k] = coll_d[collected, k] + aw[j, k]
                collected += 1
            for c in range(collected):
                for k in range(7):
                    dk = coll_d[c, k]
                    if dk <= targets[k]:
                        if cnt[k, dk] == 0:
                            touched[k, ntouch[k]] = dk
                            ntouch[k] += 1
                        cnt[k, dk] += 1
        for k in range(7):
            for t in range(ntouch[k]):
                cnt[k, touched[k, t]] = 0
        removed[cent] = 1
        for i in range(off[cent], off[cent + 1]):
            y = adj[i]
            if not removed[y]:
                comp_stack[csp] = y
                csp += 1
    return ans


# --------------------------------------------------------------------------- dump handling
class Dump:
    def __init__(self, data):
        self.data = data
        self.n_pages = len(data) // PAGE
        self.ord_cache = {}
        assert data[:8] == b"IRMSDMP\x01"
        self.n_pages_hdr, n_roots = struct.unpack_from("<II", data, 8)
        self.roots = struct.unpack_from("<%dQ" % n_roots, data, 16)
        crc_off = 16 + 8 * n_roots
        crc = struct.unpack_from("<I", data, crc_off)[0]
        self.crc_ok = (zlib.crc32(data[:crc_off]) & 0xFFFFFFFF) == crc
        hint_len = struct.unpack_from("<H", data, crc_off + 4)[0]
        self.hint = data[crc_off + 6:crc_off + 6 + hint_len].decode("utf-8", "replace")

    def body(self, page):
        off = page * PAGE
        return self.data[off:off + BODY]

    def ordinal(self, page):
        o = self.ord_cache.get(page)
        if o is None:
            body = self.body(page)
            trailer = struct.unpack_from("<Q", self.data, page * PAGE + BODY)[0]
            o = trailer ^ (zlib.crc32(body) & 0xFFFFFFFF)
            self.ord_cache[page] = o
        return o

    def walk(self, root):
        seen = set()
        stack = [root]
        leaves = []
        revisits = 0
        while stack:
            p = stack.pop()
            if p in seen:
                revisits += 1
                continue
            seen.add(p)
            if p <= 0 or p >= self.n_pages:
                continue
            table = struct.unpack_from("<512Q", self.data, p * PAGE)
            for e in table:
                if not (e & 1):
                    continue
                tgt = (e >> 12) & TARGET_MASK
                tag = (e >> 61) & 3
                if tag:
                    leaves.append((self.ordinal(tgt) if tgt < self.n_pages else -1, e, tag, tgt))
                else:
                    stack.append(tgt)
        return seen, leaves, revisits


def reduce_records(lm, nrec, rec_off):
    """XOR-combine duplicate unordered pairs; returns (keys, weights, distinct, nrec)."""
    rec = np.frombuffer(lm, dtype=np.dtype([('u', '<u4'), ('v', '<u4'), ('w', '<u2', (7,))]),
                        count=nrec, offset=rec_off)
    u = rec['u'].astype(np.uint64)
    v = rec['v'].astype(np.uint64)
    a = np.minimum(u, v)
    b = np.maximum(u, v)
    keys = (a << np.uint64(32)) | b
    del u, v, a, b
    order = np.argsort(keys, kind='stable')
    ks = keys[order]
    del keys
    new = np.empty(nrec, dtype=bool)
    new[0] = True
    new[1:] = ks[1:] != ks[:-1]
    starts = np.flatnonzero(new)
    del new
    W = np.empty((len(starts), 7), dtype=np.uint16)
    for k in range(7):
        col = rec['w'][:, k][order]
        W[:, k] = np.bitwise_xor.reduceat(col, starts)
    del rec, order
    return ks[starts], W


def build_csr(keys, W, n):
    eu = (keys >> np.uint64(32)).astype(np.int64)
    ev = (keys & np.uint64(0xFFFFFFFF)).astype(np.int64)
    src = np.concatenate([eu, ev])
    dst = np.concatenate([ev, eu])
    ww = np.concatenate([W, W])
    order = np.argsort(src, kind='stable')
    adj = dst[order].astype(np.int32)
    aw = np.ascontiguousarray(ww[order])
    deg = np.bincount(src, minlength=n)
    off = np.zeros(n + 1, dtype=np.int64)
    off[1:] = np.cumsum(deg)
    return off, adj, aw


def tree_check(off, adj, n):
    """Connected + acyclic check on the reduced graph (n nodes, m edges)."""
    m = len(adj) // 2
    if m != n - 1:
        return False, None
    seen = np.zeros(n, dtype=bool)
    stack = [0]
    seen[0] = True
    cnt = 1
    while stack:
        x = stack.pop()
        for i in range(off[x], off[x + 1]):
            y = adj[i]
            if not seen[y]:
                seen[y] = True
                cnt += 1
                stack.append(y)
    return cnt == n, cnt


def parse_payload(dec):
    ll, al = struct.unpack_from("<QQ", dec, 0)
    lm = dec[16:16 + ll]
    ap = dec[16 + ll:16 + ll + al]
    assert lm[:4] == b"IRML" and ap[:4] == b"ARCN"
    assert (zlib.crc32(lm[:-4]) & 0xFFFFFFFF) == struct.unpack_from("<I", lm, len(lm) - 4)[0]
    assert (zlib.crc32(ap[:557]) & 0xFFFFFFFF) == struct.unpack_from("<I", ap, 557)[0]
    ver, tier, flags, n, nrec, boblen = struct.unpack_from("<HHIIIH", lm, 4)
    off = 4 + 2 + 2 + 4 + 4 + 4 + 2
    bob = lm[off:off + boblen].decode()
    off += boblen
    targets = struct.unpack_from("<7Q", lm, off)
    off += 56
    return dict(ll=ll, al=al, lm=lm, ap=ap, n=n, nrec=nrec, bob=bob, targets=targets,
                rec_off=off, alpha_bob=sum(int(c) for c in bob) % 2)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("handout")
    ap.add_argument("--json", default=None)
    args = ap.parse_args()
    t0 = time.time()
    zpath = os.path.join(args.handout, "irminsul_dump.raw.zst")
    rawpath = os.path.join(args.handout, "irminsul_dump.raw")
    if os.path.exists(rawpath):
        data = open(rawpath, "rb").read()
    else:
        with open(zpath, "rb") as fi:
            data = zstandard.ZstdDecompressor().stream_reader(fi, read_size=1 << 22).read()
    dump = Dump(data)
    print("dump        : %d pages (%d bytes), page 0 crc ok: %s" % (dump.n_pages, len(data), dump.crc_ok))
    print("roots       :", list(dump.roots))
    print("hint        : %d bytes, starts: %r" % (len(dump.hint), dump.hint[:48]))

    # walk every candidate root, decrypt every clean walk, keep the one that is a spanning tree
    real = None
    for root in dump.roots:
        seen, leaves, revisits = dump.walk(root)
        ords = [l[0] for l in leaves]
        clean = (len(set(ords)) == len(leaves) and min(ords) == 0 and max(ords) == len(leaves) - 1
                 and revisits == 0 and all(0 <= o for o in ords))
        tags = {t: sum(1 for l in leaves if l[2] == t) for t in (1, 2)}
        print("root %5d  : pages %2d leaves %5d ordinals %s..%s clean %s tags(bit61,bit62)=%d,%d"
              % (root, len(seen), len(leaves), min(ords) if ords else "-", max(ords) if ords else "-",
                 clean, tags[1], tags[2]))
        if not clean:
            continue
        K = len(leaves)
        by_ord = {}
        for o, e, tag, tgt in leaves:
            by_ord[o] = (e, tgt)
        E = b"".join(by_ord[k][0].to_bytes(8, "little") for k in range(K))
        ks = hashlib.shake_256(b"irminsul-ks" + E).digest(K * BODY)
        chunks = b"".join(dump.body(by_ord[k][1]) for k in range(K))
        plain = bytes(x ^ y for x, y in zip(chunks, ks))
        if plain[:4] != b"\x28\xb5\x2f\xfd":
            print("            decrypt: K=%d, no zstd magic (head %s) -> wrong tag set" % (K, plain[:4].hex()))
            continue
        dec = zstandard.ZstdDecompressor().decompress(plain, max_output_size=400 * 1024 * 1024)
        info = parse_payload(dec)
        keys, W = reduce_records(info["lm"], info["nrec"], info["rec_off"])
        distinct = len(keys)
        print("            decrypt: K=%d chunks, zstd %d bytes, IRML n=%d nrec=%d, distinct pairs=%d (n-1=%d), gamma=%d"
              % (K, len(dec), info["n"], info["nrec"], distinct, info["n"] - 1, info["nrec"] - (info["n"] - 1)))
        if distinct != info["n"] - 1:
            print("            verdict: decoy (not a spanning tree)")
            continue
        off, adj, aw = build_csr(keys, W, info["n"])
        ok, comp = tree_check(off, adj, info["n"])
        print("            tree check: connected=%s (reached %s of %d nodes)" % (ok, comp, info["n"]))
        if not ok:
            print("            verdict: decoy (not a spanning tree)")
            continue
        print("            verdict: real instance")
        real = (info, keys, W, off, adj, aw)
        break
    assert real is not None
    info, keys, W, off, adj, aw = real
    n = info["n"]
    targets = np.array(info["targets"], dtype=np.int64)
    print("weights     : min %s max %s mean %.2f, targets %s"
          % (W.min(axis=0).tolist(), W.max(axis=0).tolist(), float(W.mean()), targets.tolist()))

    t1 = time.time()
    R = count_pairs(off, adj, aw, n, targets, int(targets.max()))
    print("centroid    : R = %s (%.1f s)" % (R.tolist(), time.time() - t1))

    gamma = info["nrec"] - (n - 1)
    U = n
    lam = hashlib.sha256(b"irminsul" + struct.pack("<QQ", gamma, U) + struct.pack("<7Q", *R.tolist())).digest()
    print("lam         : %s" % lam.hex())
    ap_ = info["ap"]
    arc = dict(n=int.from_bytes(ap_[8:136], "big"), A=int.from_bytes(ap_[136:264], "big"),
               beta=ap_[264:296], alpha=ap_[296], alphah=ap_[297:329],
               tp=ap_[339:395], tph=ap_[395:427],
               coreh=[ap_[427 + 32 * i:459 + 32 * i] for i in range(4)],
               whipc=ap_[555], corec=ap_[556])
    print("beta check  :", hashlib.sha256(b"beta" + lam).digest() == arc["beta"])
    print("alpha check :", arc["alpha"] == info["alpha_bob"],
          hashlib.sha256(b"alpha" + bytes([arc["alpha"]])).digest() == arc["alphah"])

    a0, b0 = gate_pair(lam)
    print("gate pair   : a0 = %d, b0 = %d" % (a0, b0))
    p, q, steps = fermat(arc["n"])
    print("fermat      : p=%d bits, q=%d bits, |p-q|=%d bits, steps=%d, p*q==n %s"
          % (p.bit_length(), q.bit_length(), abs(p - q).bit_length(), steps, p * q == arc["n"]))
    roots = roots_of_A(arc["A"], p, q)
    print("roots       :", len(roots), "roots, all r^2 == A mod n:", all(pow(r, 2, arc["n"]) == arc["A"] % arc["n"] for r in roots))

    ring = (b"ring" + lam + bytes([arc["alpha"]]) +
            b"".join(r.to_bytes(128, "big") for r in roots))
    Vr = shk(b"whip" + ei(a0) + ei(b0) + bytes([arc["whipc"]]), 3136)
    V = [[Vr[56 * m + j] for j in range(56)] for m in range(56)]
    Vinv = invert(V)
    assert Vinv is not None
    fm_target = matvec(Vinv, list(arc["tp"]))
    quad = {}
    for x in range(256):
        quad.setdefault(gmul(x, x) ^ x, []).append(x)

    cores = []
    for i in range(1, 5):
        sig = shk(ring + b"member" + bytes([i]), 32)
        E = shk(sig + b"coreeta" + bytes([arc["corec"]]), 144)
        M = [[E[12 * r + c] for c in range(12)] for r in range(12)]
        comb = shk(sig + b"corecomb", 48)
        Minv = invert(M)
        assert Minv is not None
        def crow(j):
            v = comb[12 * j:12 * j + 12]
            return [gdot(v, [M[r][c] for r in range(12)]) for c in range(12)]
        row14, row15 = crow(2), crow(3)
        f = fm_target[14 * (i - 1):14 * i]
        opts = [quad.get(f[j], []) for j in range(12)]
        assert all(len(o) == 2 for o in opts)
        found = None
        for mask in range(1 << 12):
            u = [opts[j][(mask >> j) & 1] for j in range(12)]
            c = matvec(Minv, u)
            if gdot(row14, c) != f[12] or gdot(row15, c) != f[13]:
                continue
            if hashlib.sha256(b"core" + bytes([i]) + bytes(c)).digest() == arc["coreh"][i - 1]:
                found = c
                break
        assert found is not None
        cores.append(bytes(found))
        print("core %d      : %s" % (i, bytes(found).hex()))

    # final chall.sage checks: rebuild f_minus from the cores, V * f_minus must equal tprime
    fm = []
    for i in range(1, 5):
        sig = shk(ring + b"member" + bytes([i]), 32)
        E = shk(sig + b"coreeta" + bytes([arc["corec"]]), 144)
        M = [[E[12 * r + c] for c in range(12)] for r in range(12)]
        comb = shk(sig + b"corecomb", 48)
        def crow(j):
            v = comb[12 * j:12 * j + 12]
            return [gdot(v, [M[r][c] for r in range(12)]) for c in range(12)]
        c = cores[i - 1]
        for j in range(12):
            u = gdot(M[j], c)
            fm.append(gmul(u, u) ^ u)
        fm.append(gdot(crow(2), c))
        fm.append(gdot(crow(3), c))
    tpp = bytes(gdot(V[m], fm) for m in range(56))
    core_ok = [hashlib.sha256(b"core" + bytes([i + 1]) + cores[i]).digest() == arc["coreh"][i] for i in range(4)]
    print("whip check  : V * f_minus == tprime:", tpp == arc["tp"], "| sha256(tprime) == tph:",
          hashlib.sha256(tpp).digest() == arc["tph"], "| core hashes:", core_ok)

    mat = (b"irminsul-final" + ei(a0) + ei(b0) + arc["n"].to_bytes(128, "big") +
           arc["A"].to_bytes(128, "big") +
           b"".join(r.to_bytes(128, "big") for r in roots) + b"".join(cores))
    digest = hashlib.sha256(mat).hexdigest()
    flag = "idk{" + digest[:32] + "}"
    print("final hash  : sha256(mat) =", digest)
    print("flag        :", flag)
    print("total       : %.1f s" % (time.time() - t0))
    if args.json:
        json.dump(dict(lam=lam.hex(), a0=str(a0), b0=str(b0), n=str(arc["n"]), A=str(arc["A"]),
                       p=str(p), q=str(q), roots=[str(r) for r in roots],
                       cores=[c.hex() for c in cores], R=R.tolist(), gamma=gamma, U=U, flag=flag),
                  open(args.json, "w"), indent=1)


if __name__ == "__main__":
    main()
