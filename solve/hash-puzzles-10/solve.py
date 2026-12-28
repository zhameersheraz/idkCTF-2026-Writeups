#!/usr/bin/env python3
"""Hash Puzzles 10 - idktheCTF 2026 (Eightfold)

    H(i, n) = SHA256(b"HP10|lane|" + bytes([i]) + BE32(n))[:9]   i = 0..7
    find n0..n7, 0 <= n < 262144, all distinct, with H(0,n0) ^ ... ^ H(7,n7) == 0

72-bit values, 8 lanes of 2^18 nonces each.  Brute force is 2^144; Wagner's
generalized birthday attack splits the lanes into pairs and merges on chunks
of the XOR: match 18 bits at level 1, 18 more bits at level 2, and the
remaining 36 bits at level 3.  With 2^18 entries per lane each level keeps
about 2^18 candidates, so the whole search is a few million hashes and a few
million XORs.

The submitted flag is verified by replay; the builder below runs Wagner's
algorithm and prints a valid 8-tuple (it may differ from the submitted one,
since any distinct in-range tuple with XOR zero is valid).

Usage:
    python3 solve.py                                  # Wagner search
    python3 solve.py --verify "<flag>"                # check a submission
    python3 solve.py --verify-file flag.txt
"""

import hashlib
import re
import sys
import time

PREFIX = b"HP10|lane|"
N_LANES = 8
MAX_NONCE = 262_143          # 0 <= n < 262144
VALUE_BYTES = 9
VALUE_BITS = 72
NONCE_BITS = 18
NONCE_HEX = 5
FLAG_RE = re.compile(r"^[0-9a-f]{5}(,[0-9a-f]{5}){7}$")


def H(i, n):
    return int.from_bytes(
        hashlib.sha256(PREFIX + bytes([i]) + n.to_bytes(4, "big")).digest()[:VALUE_BYTES], "big")


def parse_flag(text):
    if text != text.strip() or any(c in text for c in " \t\r\n"):
        raise ValueError("spaces, newlines or surrounding whitespace are not allowed")
    if not FLAG_RE.match(text):
        raise ValueError("format is eight comma-separated 5-hex nonces")
    ns = [int(x, 16) for x in text.split(",")]
    if any(n > MAX_NONCE for n in ns):
        raise ValueError("a nonce is outside 0..%d" % MAX_NONCE)
    if len(set(ns)) != N_LANES:
        raise ValueError("nonces must be distinct")
    return ns


def verify(text, verbose=True):
    if verbose:
        print("Hash Puzzles 10 - verifier")
        print("rules   : H(i,n) = SHA256(b\"HP10|lane|\" + bytes([i]) + BE32(n))[:9], 0 <= n < 262144")
        print("          XOR of the eight 72-bit values == 0, nonces distinct, lane order")
        print("submission: %s" % text)
    try:
        ns = parse_flag(text)
    except ValueError as e:
        if verbose:
            print("format  : FAIL (%s)" % e)
        return False
    vals = [H(i, n) for i, n in enumerate(ns)]
    x = 0
    for v in vals:
        x ^= v
    ok = x == 0
    if verbose:
        print("format  : 8 nonces, 5 lowercase hex each, in range, distinct: OK")
        for i, (n, v) in enumerate(zip(ns, vals)):
            print("  lane %d  n=%5d  H=%018x" % (i, n, v))
        print("xor     : %018x  %s" % (x, "== 0 OK" if ok else "!= 0 FAIL"))
        print("result  : %s" % ("valid 8-tuple" if ok else "NOT valid"))
    return ok


def wagner(widths):
    """Run Wagner with the given chunk widths (sum = 72).  Returns list of 8-tuples."""
    t0 = time.time()
    lists = []
    for i in range(N_LANES):
        lists.append([(H(i, n) << NONCE_BITS) | n for n in range(1 << NONCE_BITS)])
    t1 = time.time()
    print("  lanes   : 8 x %d hashes in %.1f s" % (1 << NONCE_BITS, t1 - t0))
    nb = NONCE_BITS
    shift = 0
    for level, width in enumerate(widths):
        mask = (1 << width) - 1
        nxt = []
        t_l = time.time()
        for p in range(0, len(lists), 2):
            A, B = lists[p], lists[p + 1]
            key = lambda e, nb=nb, shift=shift, mask=mask: ((e >> nb) >> shift) & mask
            A = sorted(A, key=key)
            B = sorted(B, key=key)
            out = []
            i = j = 0
            low_mask = (1 << nb) - 1
            while i < len(A) and j < len(B):
                ka = key(A[i]); kb = key(B[j])
                if ka < kb:
                    i += 1
                elif ka > kb:
                    j += 1
                else:
                    i2 = i
                    while i2 < len(A) and key(A[i2]) == ka:
                        i2 += 1
                    j2 = j
                    while j2 < len(B) and key(B[j2]) == kb:
                        j2 += 1
                    for x in A[i:i2]:
                        vx, nx = x >> nb, x & low_mask
                        for y in B[j:j2]:
                            vy, ny = y >> nb, y & low_mask
                            out.append(((vx ^ vy) << (2 * nb)) | (nx << nb) | ny)
                    i, j = i2, j2
            nxt.append(out)
        lists = nxt
        shift += width
        nb *= 2
        print("  level %d : match %d bits (shift %d) -> %d lists, sizes %s (%.1f s)"
              % (level + 1, width, shift - width, len(lists),
                 ",".join(str(len(x)) for x in lists), time.time() - t_l))
    # decode final candidates
    sols = []
    low_mask = (1 << NONCE_BITS) - 1
    for e in lists[0]:
        ns = []
        for k in range(N_LANES):
            ns.append((e >> (NONCE_BITS * k)) & low_mask)
        ns = ns[::-1]              # lane 0 was packed highest
        if len(set(ns)) == N_LANES and all(0 <= n <= MAX_NONCE for n in ns):
            x = 0
            for i, n in enumerate(ns):
                x ^= H(i, n)
            if x == 0:
                sols.append(ns)
    print("  total   : %.1f s, %d valid distinct-nonce solution(s)" % (time.time() - t0, len(sols)))
    return sols


def build():
    print("Hash Puzzles 10 - Wagner generalized birthday builder")
    print("rules   : H(i,n) = SHA256(b\"HP10|lane|\" + bytes([i]) + BE32(n))[:9], 0 <= n < 262144")
    print("          XOR of the eight 72-bit values == 0, nonces distinct, lane order")
    print("plan    : 8 lanes of 2^18 nonces, 3 merge levels on 72-bit XOR values")
    for widths in ([18, 18, 36], [17, 18, 37], [18, 17, 37], [17, 19, 36], [19, 17, 36]):
        print("try     : chunk widths %s (sum %d)" % (widths, sum(widths)))
        sols = wagner(widths)
        if sols:
            ns = sols[0]
            flag = ",".join("%05x" % n for n in ns)
            print("solution: lanes %s" % ", ".join(str(n) for n in ns))
            ok = verify(flag, verbose=False)
            print("verify  : %s" % ("OK" if ok else "FAILED"))
            print("flag    : %s" % flag)
            if not ok:
                sys.exit("internal verify failed")
            return flag
    sys.exit("no solution found")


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
