#!/usr/bin/env python3
"""Hash Puzzles 11 - idktheCTF 2026 (Sixteen Lanes)

    H(i, n) = SHA256(b"HP11|lane|" + bytes([i]) + BE32(n))[:12]   i = 0..15
    find n0..n15, 0 <= n < 1048576, all distinct, with
    H(0,n0) ^ ... ^ H(15,n15) == 0x817e51a589d2db3b84a483da

96-bit values, 16 lanes of 2^20 nonces.  Wagner's generalized birthday
attack: fold the target into lane 0 so the goal becomes XOR == 0, then
merge the lanes pairwise in 4 rounds.  Rounds 1..3 each zero out 20
more bits (60 bits in total) and keep about 2^20 candidates per list; the
last round matches the remaining 36 bits and yields about 16 candidates.

The submitted flag is verified by replay; the builder runs Wagner's algorithm
and prints a valid 16-tuple (it may differ from the submitted one).

Usage:
    python3 solve.py                                  # Wagner search
    python3 solve.py --verify "<flag>"                # check a submission
    python3 solve.py --verify-file flag.txt
"""

import hashlib
import re
import sys
import time

PREFIX = b"HP11|lane|"
N_LANES = 16
MAX_NONCE = 1_048_575        # 0 <= n < 1048576
VALUE_BYTES = 12
VALUE_BITS = 96
NONCE_BITS = 20
NONCE_HEX = 5
TARGET = 0x817e51a589d2db3b84a483da
FLAG_RE = re.compile(r"^[0-9a-f]{5}(,[0-9a-f]{5}){15}$")


def H(i, n):
    return int.from_bytes(
        hashlib.sha256(PREFIX + bytes([i]) + n.to_bytes(4, "big")).digest()[:VALUE_BYTES], "big")


def parse_flag(text):
    if text != text.strip() or any(c in text for c in " \t\r\n"):
        raise ValueError("spaces, newlines or surrounding whitespace are not allowed")
    if not FLAG_RE.match(text):
        raise ValueError("format is sixteen comma-separated 5-hex nonces")
    ns = [int(x, 16) for x in text.split(",")]
    if any(n > MAX_NONCE for n in ns):
        raise ValueError("a nonce is outside 0..%d" % MAX_NONCE)
    if len(set(ns)) != N_LANES:
        raise ValueError("nonces must be distinct")
    return ns


def verify(text, verbose=True):
    if verbose:
        print("Hash Puzzles 11 - verifier")
        print("rules   : H(i,n) = SHA256(b\"HP11|lane|\" + bytes([i]) + BE32(n))[:12], 0 <= n < 1048576")
        print("          XOR of the sixteen 96-bit values == %024x, nonces distinct" % TARGET)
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
    ok = x == TARGET
    if verbose:
        print("format  : 16 nonces, 5 lowercase hex each, in range, distinct: OK")
        for i, (n, v) in enumerate(zip(ns, vals)):
            print("  lane %2d  n=%6d  H=%024x" % (i, n, v))
        print("xor     : %024x" % x)
        print("target  : %024x  %s" % (TARGET, "match OK" if ok else "MISMATCH"))
        print("result  : %s" % ("valid 16-tuple" if ok else "NOT valid"))
    return ok


def merge(A, B, shift, width, nb):
    """Match (va >> shift) & mask == (vb >> shift) & mask; XOR the values."""
    mask = (1 << width) - 1
    low_mask = (1 << nb) - 1

    def key(e):
        return ((e >> nb) >> shift) & mask

    A.sort(key=key)
    B.sort(key=key)
    out = []
    append = out.append
    i = j = 0
    la, lb = len(A), len(B)
    while i < la and j < lb:
        ka = ((A[i] >> nb) >> shift) & mask
        kb = ((B[j] >> nb) >> shift) & mask
        if ka < kb:
            i += 1
        elif ka > kb:
            j += 1
        else:
            i2 = i
            while i2 < la and ((A[i2] >> nb) >> shift) & mask == ka:
                i2 += 1
            j2 = j
            while j2 < lb and ((B[j2] >> nb) >> shift) & mask == kb:
                j2 += 1
            for x in A[i:i2]:
                vx, nx = x >> nb, x & low_mask
                for y in B[j:j2]:
                    vy, ny = y >> nb, y & low_mask
                    append(((vx ^ vy) << (2 * nb)) | (nx << nb) | ny)
            i, j = i2, j2
    return out


def lane_list(i):
    if i == 0:
        # fold the target into lane 0: goal becomes XOR == 0
        return [((H(0, n) ^ TARGET) << NONCE_BITS) | n for n in range(1 << NONCE_BITS)]
    return [(H(i, n) << NONCE_BITS) | n for n in range(1 << NONCE_BITS)]


def wagner(widths):
    t0 = time.time()
    lists = []
    for p in range(N_LANES // 2):
        A = lane_list(2 * p)
        B = lane_list(2 * p + 1)
        lists.append(merge(A, B, 0, widths[0], NONCE_BITS))
        del A, B
    nb = NONCE_BITS * 2
    shift = widths[0]
    print("  level 1 : match %d bits -> %d lists, sizes %s (%.1f s)"
          % (widths[0], len(lists), ",".join(str(len(x)) for x in lists), time.time() - t0))
    for level in range(1, len(widths)):
        nxt = []
        t_l = time.time()
        while lists:
            A = lists.pop(0)
            B = lists.pop(0)
            nxt.append(merge(A, B, shift, widths[level], nb))
            del A, B
        lists = nxt
        shift += widths[level]
        nb *= 2
        print("  level %d : match %d bits (shift %d) -> %d lists, sizes %s (%.1f s)"
              % (level + 1, widths[level], shift - widths[level], len(lists),
                 ",".join(str(len(x)) for x in lists), time.time() - t_l))
    sols = []
    low_mask = (1 << NONCE_BITS) - 1
    for e in lists[0]:
        ns = [(e >> (NONCE_BITS * k)) & low_mask for k in range(N_LANES)][::-1]
        if len(set(ns)) == N_LANES and all(0 <= n <= MAX_NONCE for n in ns):
            x = 0
            for i, n in enumerate(ns):
                x ^= H(i, n)
            if x == TARGET:
                sols.append(ns)
    print("  total   : %.1f s, %d valid distinct-nonce solution(s)" % (time.time() - t0, len(sols)))
    return sols


def build():
    print("Hash Puzzles 11 - Wagner generalized birthday builder")
    print("rules   : H(i,n) = SHA256(b\"HP11|lane|\" + bytes([i]) + BE32(n))[:12], 0 <= n < 1048576")
    print("          XOR of the sixteen 96-bit values == %024x, nonces distinct" % TARGET)
    print("plan    : 16 lanes of 2^20 nonces, 4 merge levels (20 + 20 + 20 + 36 bits)")
    for widths in ([20, 20, 20, 36], [20, 19, 20, 37], [20, 20, 19, 37]):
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
