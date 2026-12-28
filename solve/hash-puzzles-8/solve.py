#!/usr/bin/env python3
"""Hash Puzzles 8 - idktheCTF 2026
(description heading: "Hash Puzzles 9: Second Opinion")

Spec from the challenge dialog:

    state0      = SHA256(b"HP9|IV")[:5]                       (40-bit state)
    F(state, w) = SHA256(state || BE32(w))[:5]
    block[i]    = int.from_bytes(SHA256(b"HP9|original|" + BE32(i))[:4], "big")
                  for i = 0 .. 262143
    commitment  = SHA256(b"HP9|FINAL|" || state || BE32(262144))

Target commitment (dialog):
    8b6844e8fbed3c74302032708b2ec42e8bc1ee225322157e044dbec9dbc085d2

Certificate (one line):
    j|bridge|a0,b0;a1,b1;...;a16,b16

    17 stages i = 0..16.  At stage i, with current state S:
      short branch: block a[i]                      -> F(S, a[i])
      long  branch: 2^i copies of FILL(i), then b[i] -> same 40-bit state
      FILL(i) = 0xA5A5A5A5 ^ ((0x9E3779B9 * (i + 1)) & 0xFFFFFFFF)
    After 17 stages (state S17): pick j in [65536, 131089] and a 32-bit bridge
    with F(S17, bridge) = H[j] (H[j] = original state after j blocks).
    mask = j - 1 - 17; bit i of mask picks short (0) or long (1) branch.
    Blocks: [branches -> j-1 blocks] + [bridge] + original blocks j..262143.

How it is solved:
  * Each stage is a 40-bit collision between two one-block functions:
        a -> F(S, a)          (short side)
        b -> F(T, b)          (long side, T = state after the 2^i fillers)
    A birthday search stores 2^20 short-side states and scans long-side
    blocks until one matches; both sides are free 32-bit words.
  * The bridge is found by scanning 32-bit bridge values and looking the
    resulting state up in the 65,554 original states H[65536..131089].
  * Parallelised with a process pool over shared-memory numpy arrays.

Usage:
    python3 solve.py                # full solve + verification (~40 s, 8 cores)
    python3 solve.py --jobs 1       # single process fallback
    python3 solve.py --verify-only  # re-check a saved certificate
    python3 solve.py --self-test    # recompute the original commitment
"""

import argparse
import atexit
import gc
import hashlib
import os
import re
import sys
import time
from multiprocessing import Pool, shared_memory

import numpy as np

SHA = hashlib.sha256
IV = SHA(b"HP9|IV").digest()[:5]
N_BLOCKS = 262144
N_STAGES = 17
J_MIN, J_MAX = 65536, 131089
TARGET_COMMIT = "8b6844e8fbed3c74302032708b2ec42e8bc1ee225322157e044dbec9dbc085d2"
MIN_DIFF = 60000

CAP_A = 1 << 22          # max stored short-side states (4M)
CAP_H = 1 << 17          # max stored bridge targets (H[j])
A_CHUNK = 1 << 20        # short-side states added per round (2^20)
B_CHUNK = 1 << 16        # long-side / bridge candidates per worker per round

_W = {}


def F(state, word):
    return SHA(state + word.to_bytes(4, "big")).digest()[:5]


def fill_block(i):
    return 0xA5A5A5A5 ^ ((0x9E3779B9 * (i + 1)) & 0xFFFFFFFF)


def orig_block(i):
    return int.from_bytes(SHA(b"HP9|original|" + i.to_bytes(4, "big")).digest()[:4], "big")


def commitment(state):
    return SHA(b"HP9|FINAL|" + state + N_BLOCKS.to_bytes(4, "big")).hexdigest()


def original_message():
    return [orig_block(i) for i in range(N_BLOCKS)]


def original_states(blocks, upto):
    st = IV
    out = [st]
    for i in range(upto):
        st = F(st, blocks[i])
        out.append(st)
    return out


# ---------------------------------------------------------------- workers

def _init_worker(names):
    st_name, va_name, hst_name, hj_name = names
    _W["shm"] = [shared_memory.SharedMemory(name=n) for n in names]
    _W["st"] = np.frombuffer(_W["shm"][0].buf, dtype=np.uint64)
    _W["va"] = np.frombuffer(_W["shm"][1].buf, dtype=np.uint32)
    _W["hst"] = np.frombuffer(_W["shm"][2].buf, dtype=np.uint64)
    _W["hj"] = np.frombuffer(_W["shm"][3].buf, dtype=np.uint32)


def _drop_views():
    """Drop the numpy views before the shared memory is closed (avoids BufferError)."""
    for k in ("st", "va", "hst", "hj"):
        _W.pop(k, None)
    gc.collect()


atexit.register(_drop_views)


def _hash_range(state, start, count):
    """40-bit states of F(state, start + k) for k = 0..count-1."""
    sha = hashlib.sha256
    out = np.empty(count, dtype=np.uint64)
    for k in range(count):
        out[k] = int.from_bytes(
            sha(state + (start + k).to_bytes(4, "big")).digest()[:5], "big")
    return out


def _build_a(args):
    state, start, count = args
    return _hash_range(state, start, count)


def _scan_b(args):
    state, start, count, n_a = args
    st = _W["st"][:n_a]
    va = _W["va"][:n_a]
    bs = _hash_range(state, start, count)
    idx = np.searchsorted(st, bs)
    np.minimum(idx, n_a - 1, out=idx)
    hits = np.nonzero(st[idx] == bs)[0]
    if len(hits):
        k = int(hits[0])
        return (int(start + k), int(va[idx[k]]))
    return None


def _scan_bridge(args):
    state, start, count, n_h = args
    hst = _W["hst"][:n_h]
    hj = _W["hj"][:n_h]
    bs = _hash_range(state, start, count)
    idx = np.searchsorted(hst, bs)
    np.minimum(idx, n_h - 1, out=idx)
    hits = np.nonzero(hst[idx] == bs)[0]
    if len(hits):
        k = int(hits[0])
        return (int(start + k), int(hj[idx[k]]))
    return None


def _run(pool, jobs, fn, tasks):
    if pool is None:
        return [fn(t) for t in tasks]
    return pool.map(fn, tasks)


# ---------------------------------------------------------------- solve

def find_stage(pool, jobs, state, stage, log):
    """Find a, b with F(state, a) == F(T, b), T = state after 2^stage fillers."""
    fill = fill_block(stage)
    T = state
    for _ in range(1 << stage):
        T = F(T, fill)

    views = _W
    all_states, all_vals = [], []
    a_next = 0
    b_next = 0
    while True:
        if a_next + A_CHUNK > CAP_A:
            raise RuntimeError("short-side table full")
        sub = A_CHUNK // jobs
        tasks = [(state, a_next + k * sub, sub) for k in range(jobs)]
        parts = _run(pool, jobs, _build_a, tasks)
        all_states.append(np.concatenate(parts))
        all_vals.append(np.arange(a_next, a_next + A_CHUNK, dtype=np.uint32))
        a_next += A_CHUNK

        st = np.concatenate(all_states)
        va = np.concatenate(all_vals)
        order = np.argsort(st, kind="stable")
        n_a = len(st)
        views["st"][:n_a] = st[order]
        views["va"][:n_a] = va[order]

        for _ in range(8):          # up to 8 * jobs * 2^16 long-side blocks
            tasks = [(T, b_next + k * B_CHUNK, B_CHUNK, n_a) for k in range(jobs)]
            res = _run(pool, jobs, _scan_b, tasks)
            b_next += jobs * B_CHUNK
            for r in res:
                if r:
                    b, a = r
                    shared = F(state, a)
                    assert F(T, b) == shared
                    log("  stage %2d: a=%08x b=%08x -> %s  (short %d, long %d)"
                        % (stage, a, b, shared.hex(), n_a, b_next))
                    return a, b, shared


def find_bridge(pool, jobs, state, H, log):
    """Find j in [J_MIN, J_MAX] and bridge with F(state, bridge) == H[j]."""
    js = list(range(J_MIN, J_MAX + 1))
    hvals = np.array([int.from_bytes(H[j], "big") for j in js], dtype=np.uint64)
    jarr = np.array(js, dtype=np.uint32)
    order = np.argsort(hvals, kind="stable")
    n_h = len(js)
    _W["hst"][:n_h] = hvals[order]
    _W["hj"][:n_h] = jarr[order]

    b_next = 0
    while b_next < (1 << 32):
        tasks = [(state, b_next + k * B_CHUNK, B_CHUNK, n_h) for k in range(jobs)]
        res = _run(pool, jobs, _scan_bridge, tasks)
        b_next += jobs * B_CHUNK
        for r in res:
            if r:
                bridge, j = r
                assert F(state, bridge) == H[j]
                log("  bridge : bridge=%08x -> j=%d (%d targets, %d bridge blocks tested)"
                    % (bridge, j, n_h, b_next))
                return j, bridge
    raise RuntimeError("no bridge found")


def expand_certificate(j, bridge, pairs, orig):
    mask = j - 1 - N_STAGES
    assert 0 <= mask < (1 << N_STAGES), "mask out of range"
    blocks = []
    for i, (a, b) in enumerate(pairs):
        if (mask >> i) & 1:
            blocks.extend([fill_block(i)] * (1 << i))
            blocks.append(b)
        else:
            blocks.append(a)
    assert len(blocks) == j - 1, "branches must produce j-1 blocks"
    blocks.append(bridge)
    blocks.extend(orig[j:])
    return blocks


def cert_line(j, bridge, pairs):
    return "%d|%08x|%s" % (j, bridge, ";".join("%08x,%08x" % (a, b) for a, b in pairs))


def parse_certificate(line):
    m = re.fullmatch(
        r"(0|[1-9][0-9]*)\|([0-9a-f]{8})\|"
        r"([0-9a-f]{8},[0-9a-f]{8}(?:;[0-9a-f]{8},[0-9a-f]{8}){16})", line)
    if not m:
        raise ValueError("certificate does not match the submission format")
    j = int(m.group(1))
    bridge = int(m.group(2), 16)
    pairs = []
    for part in m.group(3).split(";"):
        a, b = part.split(",")
        pairs.append((int(a, 16), int(b, 16)))
    return j, bridge, pairs


def verify(line, orig, H, log):
    j, bridge, pairs = parse_certificate(line)
    ok = True

    def chk(name, cond, detail=""):
        nonlocal ok
        ok = ok and cond
        log("  %-24s %s%s" % (name, "OK" if cond else "FAIL", ("  " + detail) if detail else ""))

    chk("format (17 pairs)", len(pairs) == 17)
    chk("j in range", J_MIN <= j <= J_MAX, "j=%d" % j)
    mask = j - 1 - N_STAGES
    chk("mask fits 17 bits", 0 <= mask < (1 << N_STAGES), "mask=%d" % mask)

    # replay the 17 stages and check both branches agree
    st = IV
    stage_ok = True
    for i, (a, b) in enumerate(pairs):
        fill = fill_block(i)
        t = st
        for _ in range(1 << i):
            t = F(t, fill)
        s_short = F(st, a)
        s_long = F(t, b)
        if s_short != s_long:
            stage_ok = False
        st = s_short
    chk("17 stage collisions", stage_ok, "S17=" + st.hex())
    chk("bridge F(S17,bridge)=H[j]", F(st, bridge) == H[j], "H[j]=" + H[j].hex())

    blocks = expand_certificate(j, bridge, pairs, orig)
    chk("message length 262144", len(blocks) == N_BLOCKS, "%d blocks" % len(blocks))
    diff = sum(1 for x, y in zip(blocks, orig) if x != y)
    chk("differs in >= 60000 blocks", diff >= MIN_DIFF, "%d differing blocks" % diff)

    s = IV
    for w in blocks:
        s = F(s, w)
    got = commitment(s)
    chk("commitment == target", got == TARGET_COMMIT, got[:24] + "...")
    return ok, j, bridge, pairs, diff


# ---------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs", type=int, default=min(8, os.cpu_count() or 1))
    ap.add_argument("--verify-only", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--cert", default=os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                                   "certificate.txt"))
    args = ap.parse_args()
    jobs = max(1, args.jobs)
    t0 = time.time()

    def log(msg):
        print(msg, flush=True)

    log("IV        : %s" % IV.hex())
    orig = original_message()
    H = original_states(orig, J_MAX + 1)          # H[0..131089]
    full_state = H[J_MAX + 1]
    for i in range(J_MAX + 1, N_BLOCKS):
        full_state = F(full_state, orig[i])
    log("original  : 262144 blocks, final state %s" % full_state.hex())
    got = commitment(full_state)
    log("commitment: %s  (%s)" % (got, "matches dialog" if got == TARGET_COMMIT else "MISMATCH"))
    if got != TARGET_COMMIT:
        sys.exit("spec mismatch: original commitment does not match the dialog")
    if args.self_test:
        return

    if args.verify_only:
        line = open(args.cert, encoding="utf-8").read().strip()
        log("certificate: %s" % line[:80] + ("..." if len(line) > 80 else ""))
        ok, *_ = verify(line, orig, H, log)
        sys.exit(0 if ok else 1)

    names = []
    shms = []
    sizes = (CAP_A * 8, CAP_A * 4, CAP_H * 8, CAP_H * 4)
    for k, sz in enumerate(sizes):
        shm = shared_memory.SharedMemory(create=True, size=sz)
        shms.append(shm)
        names.append(shm.name)
    _init_worker(tuple(names))

    pool = None
    if jobs > 1:
        pool = Pool(jobs, initializer=_init_worker, initargs=(tuple(names),))

    try:
        log("stage search: 17 x 40-bit birthday collision (short branch vs long branch)")
        state = IV
        pairs = []
        for i in range(N_STAGES):
            a, b, state = find_stage(pool, jobs, state, i, log)
            pairs.append((a, b))
        s17 = state
        log("S17       : %s" % s17.hex())

        log("bridge search: F(S17, bridge) == H[j] for j in %d..%d" % (J_MIN, J_MAX))
        j, bridge = find_bridge(pool, jobs, s17, H, log)

        line = cert_line(j, bridge, pairs)
        open(args.cert, "w", encoding="utf-8", newline="\n").write(line + "\n")
        log("certificate (%d chars) saved to %s" % (len(line), os.path.basename(args.cert)))
        log("certificate:")
        log(line)

        log("verify:")
        ok, j2, bridge2, pairs2, diff = verify(line, orig, H, log)
        log("elapsed   : %.1f s (%d worker%s)" % (time.time() - t0, jobs, "s" if jobs != 1 else ""))
        if not ok:
            sys.exit("verification failed")
    finally:
        if pool is not None:
            pool.close()
            pool.join()
        _drop_views()
        for shm in shms:
            try:
                shm.close()
                shm.unlink()
            except Exception:
                pass


if __name__ == "__main__":
    main()
