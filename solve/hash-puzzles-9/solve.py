#!/usr/bin/env python3
"""Hash Puzzles 9 - idktheCTF 2026

A 40-bit truncated SHA-256 diamond.

    H[i]       = SHA256(b"HP9|prefix|" + bytes([i]))[:5]     i = 0..15
    F(state, n) = SHA256(state || BE32(n))[:5]                state: 5 bytes, n: u32

Level 0 merges the 16 leaves in pairs (0,1), (2,3), ..., (14,15): for each
pair of states L, R find nonces a, b with F(L, a) == F(R, b).  The matching
state becomes a node of level 1; levels 1, 2, 3 merge 8 -> 4 -> 2 -> 1.
15 merges in total, submission:

    a0,b0;a1,b1;...;a14,b14|root

Each nonce is exactly 8 lowercase hex chars, the root exactly 10 lowercase hex
chars, pairs in processing order (8 from level 0, 4 from level 1, 2 from level
2, 1 from level 3), no spaces.

Why a script is needed: each merge is a birthday collision on a 40-bit state.
The builder below stores F(L, a) for a = 0..2^20-1 in a dict (first a wins),
then scans b = 0, 1, 2, ... until F(R, b) is in the table.  That is 2^20 left
hashes plus about 2^20 right hashes per merge, 15 merges, ~28 million SHA-256
calls in total (about two minutes in plain Python).  CyberChef can verify one
merge by hand (see the write-up) but cannot run this search.

Usage:
    python3 solve.py                                  # build the diamond, print the flag
    python3 solve.py --verify "<flag>"                # replay a submission
    python3 solve.py --verify-file flag.txt           # replay the flag in a file
"""

import hashlib
import re
import sys
import time

PREFIX = b"HP9|prefix|"
STATE_BYTES = 5
NONCE_HEX = 8
ROOT_HEX = 10
N_LEAVES = 16
N_MERGES = 15
TABLE_BITS = 20
TABLE_SIZE = 1 << TABLE_BITS

FLAG_RE = re.compile(
    r"^(?:[0-9a-f]{8},[0-9a-f]{8};){14}[0-9a-f]{8},[0-9a-f]{8}\|[0-9a-f]{10}$"
)


def H(i):
    """Leaf state i: SHA256(b"HP9|prefix|" + bytes([i]))[:5]."""
    return hashlib.sha256(PREFIX + bytes([i])).digest()[:STATE_BYTES]


def F(state, nonce):
    """Compression: SHA256(state || BE32(nonce))[:5]."""
    return hashlib.sha256(state + nonce.to_bytes(4, "big")).digest()[:STATE_BYTES]


def merge(L, R):
    """Birthday collision: F(L, a) == F(R, b).  Returns (a, b, state, stats)."""
    t0 = time.time()
    table = {}
    setdefault = table.setdefault
    sha256 = hashlib.sha256
    base = L
    for a in range(TABLE_SIZE):
        setdefault(sha256(base + a.to_bytes(4, "big")).digest()[:STATE_BYTES], a)
    t1 = time.time()
    b = 0
    while True:
        x = sha256(R + b.to_bytes(4, "big")).digest()[:STATE_BYTES]
        a = table.get(x)
        if a is not None:
            break
        b += 1
    t2 = time.time()
    return a, b, x, {"a_hashes": TABLE_SIZE, "b_hashes": b + 1,
                     "a_time": t1 - t0, "b_time": t2 - t1}


def parse_flag(text):
    """Strict parse of the submission line; returns (pairs, root_hex) or raises."""
    if text != text.strip() or " " in text or "\n" in text or "\t" in text:
        raise ValueError("spaces, newlines or surrounding whitespace are not allowed")
    if not FLAG_RE.match(text):
        raise ValueError("not 15 pairs of 8-hex nonces + '|' + a 10-hex root")
    body, root = text.split("|")
    pairs = []
    for chunk in body.split(";"):
        a_s, b_s = chunk.split(",")
        pairs.append((int(a_s, 16), int(b_s, 16)))
    return pairs, root


def fmt_merge(idx, L, a, R, b, x, suffix=""):
    return "  #%2d: F(%s,%08x) = F(%s,%08x) = %s%s" % (
        idx, L.hex(), a, R.hex(), b, x.hex(), suffix)


def replay(pairs, root_hex, verbose=True, stats=None):
    """Replay the diamond; returns True if every merge and the root check out."""
    states = [H(i) for i in range(N_LEAVES)]
    ok = True
    idx = 0
    for level in range(4):
        nxt = []
        if verbose:
            print("level %d : %d merge%s" % (level, len(states) // 2,
                                             "" if len(states) == 2 else "s"))
        for k in range(0, len(states), 2):
            L, R = states[k], states[k + 1]
            a, b = pairs[idx]
            x, y = F(L, a), F(R, b)
            good = (x == y)
            suffix = ""
            if stats is not None:
                suffix = "  [b hashes %d]" % stats[idx]["b_hashes"]
            if verbose:
                print(fmt_merge(idx, L, a, R, b, x, suffix) + ("" if good else "  FAIL"))
            if not good:
                ok = False
            nxt.append(x)
            idx += 1
        states = nxt
    root = states[0]
    if verbose:
        print("root    : %s (computed) vs %s (submitted)  %s"
              % (root.hex(), root_hex, "OK" if root.hex() == root_hex else "MISMATCH"))
    return ok and root.hex() == root_hex


def build():
    print("Hash Puzzles 9 - diamond builder (15 birthday merges on a 40-bit state)")
    print("H[i]    : SHA256(b\"HP9|prefix|\" + bytes([i]))[:5]")
    print("F(s,n)  : SHA256(s || BE32(n))[:5]")
    print("merge   : table F(L,a) for a=0..%d, then scan b=0,1,2,... for a hit" % (TABLE_SIZE - 1))
    t0 = time.time()
    states = [H(i) for i in range(N_LEAVES)]
    pairs, all_stats = [], []
    idx = 0
    for level in range(4):
        nxt = []
        n_merges = len(states) // 2
        print("level %d : %d merge%s (%d states -> %d)" % (level, n_merges,
                                                             "" if n_merges == 1 else "s",
                                                             len(states), n_merges))
        for k in range(0, len(states), 2):
            L, R = states[k], states[k + 1]
            a, b, x, st = merge(L, R)
            pairs.append((a, b))
            all_stats.append(st)
            nxt.append(x)
            print(fmt_merge(idx, L, a, R, b, x, "  [b hashes %d]" % st["b_hashes"]))
            idx += 1
        states = nxt
    root = states[0]
    elapsed = time.time() - t0
    total = sum(s["a_hashes"] + s["b_hashes"] for s in all_stats)
    left = sum(s["a_hashes"] for s in all_stats)
    right = sum(s["b_hashes"] for s in all_stats)
    print("root    : %s" % root.hex())
    print("work    : %d left hashes + %d right hashes = %d SHA-256 calls in %.1f s"
          % (left, right, total, elapsed))
    flag = ";".join("%08x,%08x" % p for p in pairs) + "|" + root.hex()
    ok = replay(pairs, root.hex(), verbose=False)
    print("verify  : all 15 merges and the root replay: %s" % ("OK" if ok else "FAILED"))
    print("flag    : (one line, wrapped here at 92 chars for display)")
    for i in range(0, len(flag), 92):
        print(flag[i:i + 92])
    print("flaglen : %d chars" % len(flag))
    if not ok:
        sys.exit("internal replay failed")
    return flag


def verify(text):
    print("Hash Puzzles 9 - verifier")
    print("H[i]    : SHA256(b\"HP9|prefix|\" + bytes([i]))[:5]")
    print("F(s,n)  : SHA256(s || BE32(n))[:5]")
    print("input   : %d chars, 15 pairs + root, wrapped at 92 for display" % len(text))
    for i in range(0, len(text), 92):
        print("  " + text[i:i + 92])
    try:
        pairs, root_hex = parse_flag(text)
    except ValueError as e:
        print("format  : FAIL (%s)" % e)
        sys.exit(1)
    print("format  : 15 pairs, 8 lowercase hex per nonce, 10 lowercase hex root, no spaces: OK")
    ok = replay(pairs, root_hex, verbose=True)
    print("result  : %s" % ("valid diamond: 16 leaves converge to %s in 4 levels" % root_hex
                            if ok else "INVALID"))
    sys.exit(0 if ok else 1)


def main():
    args = sys.argv[1:]
    if "--help" in args or "-h" in args:
        print(__doc__.strip())
        return
    if "--verify" in args:
        verify(args[args.index("--verify") + 1])
        return
    if "--verify-file" in args:
        path = args[args.index("--verify-file") + 1]
        verify(open(path, encoding="utf-8").read().strip())
        return
    build()


if __name__ == "__main__":
    main()
