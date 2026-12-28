#!/usr/bin/env python3
"""Hash Puzzles 4 - idktheCTF 2026

Nine leaves, one SHA-256 Merkle root, one secret ordering.

    leaves (index: text)
      0: ember   1: cobalt  2: delta   3: quartz  4: orbit
      5: willow  6: raven   7: atlas   8: pixel

    leaf hash     = SHA256(0x00 || leaf_text_ascii)
    internal node = SHA256(0x01 || left_hash || right_hash)
    odd level     = duplicate the final node at that level
    stop when one hash remains

Target root:
    5c89132ff29b84f2fe5dee6ee6a5c37398b8795e77ed89d0319833640c5c8526

There are only 9! = 362,880 orderings, so the builder tries all of them and
keeps the one whose root equals the target (the accepted flag is the only
match).  Submission: the nine indices in order, comma separated.

Usage:
    python3 solve.py                                  # try all 9! orderings
    python3 solve.py --verify "7,2,8,0,5,1,6,3,4"     # check an ordering
    python3 solve.py --verify-file flag.txt
"""

import hashlib
import itertools
import re
import sys
import time

NAMES = ["ember", "cobalt", "delta", "quartz", "orbit", "willow", "raven", "atlas", "pixel"]
TARGET_HEX = "5c89132ff29b84f2fe5dee6ee6a5c37398b8795e77ed89d0319833640c5c8526"
TARGET = bytes.fromhex(TARGET_HEX)
ORDER_RE = re.compile(r"^[0-8](,[0-8]){8}$")


def leaf_hash(text):
    return hashlib.sha256(b"\x00" + text.encode("ascii")).digest()


def node_hash(left, right):
    return hashlib.sha256(b"\x01" + left + right).digest()


LEAF = [leaf_hash(n) for n in NAMES]


def merkle_root(order):
    """Root for an ordering of the 9 leaf indices (odd levels duplicate the last node)."""
    level = [LEAF[i] for i in order]
    while len(level) > 1:
        if len(level) % 2:
            level = level + [level[-1]]
        level = [node_hash(level[k], level[k + 1]) for k in range(0, len(level), 2)]
    return level[0]


def parse_order(text):
    if text != text.strip() or any(c in text for c in " \t\r\n"):
        raise ValueError("spaces, newlines or surrounding whitespace are not allowed")
    if not ORDER_RE.match(text):
        raise ValueError("format is nine comma-separated digits 0..8")
    order = [int(x) for x in text.split(",")]
    if sorted(order) != list(range(9)):
        raise ValueError("each index 0..8 must occur exactly once")
    return order


def verify(text, verbose=True):
    if verbose:
        print("Hash Puzzles 4 - verifier")
        print("rules   : leaf = SHA256(0x00 || ascii), node = SHA256(0x01 || left || right)")
        print("          odd level duplicates the last node, until one hash remains")
        print("target  : %s" % TARGET_HEX)
        print("submission: %s" % text)
    try:
        order = parse_order(text)
    except ValueError as e:
        if verbose:
            print("format  : FAIL (%s)" % e)
        return False
    root = merkle_root(order)
    ok = root == TARGET
    if verbose:
        print("order   : %s" % ", ".join("%d=%s" % (i, NAMES[i]) for i in order))
        print("root    : %s" % root.hex())
        print("check   : root == target: %s" % ok)
        print("result  : %s" % ("valid ordering" if ok else "NOT valid"))
    return ok


def build():
    print("Hash Puzzles 4 - builder (brute force over all 9! = 362,880 orderings)")
    print("rules   : leaf = SHA256(0x00 || ascii), node = SHA256(0x01 || left || right)")
    print("          odd level duplicates the last node, until one hash remains")
    print("target  : %s" % TARGET_HEX)
    t0 = time.time()
    hits = []
    for perm in itertools.permutations(range(9)):
        lv = [LEAF[i] for i in perm]
        # 9 -> 5 (duplicate last), 5 -> 3 (duplicate last), 3 -> 2 (duplicate last), 2 -> 1
        n0 = node_hash(lv[0], lv[1])
        n1 = node_hash(lv[2], lv[3])
        n2 = node_hash(lv[4], lv[5])
        n3 = node_hash(lv[6], lv[7])
        n4 = node_hash(lv[8], lv[8])
        m0 = node_hash(n0, n1)
        m1 = node_hash(n2, n3)
        m2 = node_hash(n4, n4)
        p0 = node_hash(m0, m1)
        p1 = node_hash(m2, m2)
        if node_hash(p0, p1) == TARGET:
            hits.append(perm)
    elapsed = time.time() - t0
    print("search  : 362,880 orderings x 11 hashes = 3,991,680 SHA-256 calls in %.1f s" % elapsed)
    print("matches : %d ordering(s) give the target root" % len(hits))
    if not hits:
        print("result  : no ordering matches")
        sys.exit(1)
    flag = ",".join(str(i) for i in hits[0])
    print("names   : %s" % ", ".join(NAMES[i] for i in hits[0]))
    ok = verify(flag, verbose=False)
    print("verify  : %s" % ("OK" if ok else "FAILED"))
    print("flag    : %s" % flag)
    if len(hits) != 1 or not ok:
        sys.exit("unexpected result")
    return flag


def main():
    args = sys.argv[1:]
    if "--help" in args or "-h" in args:
        print(__doc__.strip())
        return
    if "--verify" in args:
        sys.exit(0 if verify(args[args.index("--verify") + 1]) else 1)
    if "--verify-file" in args:
        path = args[args.index("--verify-file") + 1]
        sys.exit(0 if verify(open(path, encoding="utf-8").read().strip()) else 1)
    build()


if __name__ == "__main__":
    main()
