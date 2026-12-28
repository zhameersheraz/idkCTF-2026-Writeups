#!/usr/bin/env python3
"""Hash Puzzles 12 - idktheCTF 2026 (Carry Chain)

    H(i, n) = SHA256(b"HP12|lane|" + bytes([i]) + BE32(n))[:15]   i = 0..31
    find n0..n31, 0 <= n < 2097152, pairwise distinct, with
    (H(0,n0) + H(1,n1) + ... + H(31,n31)) mod 2^120 == T
    T = 0e7b7e0b4cf7a8308a1dd067f00c7f

120-bit values, 32 lanes, addition modulo 2^120 instead of XOR.  Wagner's
generalized birthday attack still applies to modular sums: fold T into lane 0
(value (H(0,n) - T) mod 2^120) so the goal becomes sum == 0 mod 2^120, then
merge the lanes pairwise in 5 rounds, matching 20 low bits per round (the
first four rounds zero bits 0..79, the last round matches the remaining 40
bits).  With 2^20 nonces per lane every round keeps about 2^20 candidates.

The submitted flag is verified by replay; the builder implements the search
(it needs about 32 x 2^20 hashes and the level-1 lists are large, so run it
on a machine with several GB of RAM).

Usage:
    python3 solve.py                                  # Wagner search
    python3 solve.py --verify "<flag>"                # check a submission
    python3 solve.py --verify-file flag.txt
"""

import hashlib
import re
import sys
import time

PREFIX = b"HP12|lane|"
N_LANES = 32
MAX_NONCE = 2_097_151        # 0 <= n < 2097152
VALUE_BYTES = 15
VALUE_BITS = 120
MOD = 1 << VALUE_BITS
NONCE_BITS = 20              # builder uses nonces 0..2^20-1 (a subset of the allowed range)
NONCE_HEX = 6
TARGET = 0x0e7b7e0b4cf7a8308a1dd067f00c7f
FLAG_RE = re.compile(r"^[0-9a-f]{6}(,[0-9a-f]{6}){31}$")


def H(i, n):
    return int.from_bytes(
        hashlib.sha256(PREFIX + bytes([i]) + n.to_bytes(4, "big")).digest()[:VALUE_BYTES], "big")


def parse_flag(text):
    if text != text.strip() or any(c in text for c in " \t\r\n"):
        raise ValueError("spaces, newlines or surrounding whitespace are not allowed")
    if not FLAG_RE.match(text):
        raise ValueError("format is 32 comma-separated 6-hex nonces")
    ns = [int(x, 16) for x in text.split(",")]
    if any(n > MAX_NONCE for n in ns):
        raise ValueError("a nonce is outside 0..%d" % MAX_NONCE)
    if len(set(ns)) != N_LANES:
        raise ValueError("nonces must be pairwise distinct")
    return ns


def verify(text, verbose=True):
    if verbose:
        print("Hash Puzzles 12 - verifier")
        print("rules   : H(i,n) = SHA256(b\"HP12|lane|\" + bytes([i]) + BE32(n))[:15], 0 <= n < 2097152")
        print("          (sum of the 32 120-bit values) mod 2^120 == %030x, nonces distinct" % TARGET)
        print("submission: %d chars, wrapped at 92 for display" % len(text))
        for k in range(0, len(text), 92):
            print("  " + text[k:k + 92])
    try:
        ns = parse_flag(text)
    except ValueError as e:
        if verbose:
            print("format  : FAIL (%s)" % e)
        return False
    s = 0
    vals = []
    for i, n in enumerate(ns):
        v = H(i, n)
        vals.append(v)
        s = (s + v) % MOD
    ok = s == TARGET
    if verbose:
        print("format  : 32 nonces, 6 lowercase hex each, in range, distinct: OK")
        for i, (n, v) in enumerate(zip(ns, vals)):
            print("  lane %2d  n=%7d  H=%030x" % (i, n, v))
        print("sum     : %030x" % s)
        print("target  : %030x  %s" % (TARGET, "match OK" if ok else "MISMATCH"))
        print("result  : %s" % ("valid 32-tuple" if ok else "NOT valid"))
    return ok


def merge_add(A, B, shift, width, nb):
    """Match (va >> shift) == -(vb >> shift) mod 2^width; values add mod 2^120."""
    mask = (1 << width) - 1
    low_mask = (1 << nb) - 1
    val_mask = MOD - 1

    def key_a(e):
        return ((e >> nb) >> shift) & mask

    def key_b(e):
        return (-((e >> nb) >> shift)) & mask

    A.sort(key=key_a)
    B.sort(key=key_b)
    out = []
    append = out.append
    i = j = 0
    la, lb = len(A), len(B)
    while i < la and j < lb:
        ka = ((A[i] >> nb) >> shift) & mask
        kb = (-((B[j] >> nb) >> shift)) & mask
        if ka < kb:
            i += 1
        elif ka > kb:
            j += 1
        else:
            i2 = i
            while i2 < la and ((A[i2] >> nb) >> shift) & mask == ka:
                i2 += 1
            j2 = j
            while j2 < lb and (-((B[j2] >> nb) >> shift)) & mask == kb:
                j2 += 1
            for x in A[i:i2]:
                vx, nx = x >> nb, x & low_mask
                for y in B[j:j2]:
                    vy, ny = y >> nb, y & low_mask
                    append((((vx + vy) & val_mask) << (2 * nb)) | (nx << nb) | ny)
            i, j = i2, j2
    return out


def lane_list(i):
    if i == 0:
        # fold the target into lane 0: goal becomes sum == 0 mod 2^120
        return [(((H(0, n) - TARGET) % MOD) << NONCE_BITS) | n for n in range(1 << NONCE_BITS)]
    return [(H(i, n) << NONCE_BITS) | n for n in range(1 << NONCE_BITS)]


def wagner(widths):
    t0 = time.time()
    lists = []
    for p in range(N_LANES // 2):
        A = lane_list(2 * p)
        B = lane_list(2 * p + 1)
        lists.append(merge_add(A, B, 0, widths[0], NONCE_BITS))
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
            nxt.append(merge_add(A, B, shift, widths[level], nb))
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
            s = 0
            for i, n in enumerate(ns):
                s = (s + H(i, n)) % MOD
            if s == TARGET:
                sols.append(ns)
    print("  total   : %.1f s, %d valid distinct-nonce solution(s)" % (time.time() - t0, len(sols)))
    return sols


def build():
    print("Hash Puzzles 12 - Wagner generalized birthday builder (modular sum)")
    print("rules   : H(i,n) = SHA256(b\"HP12|lane|\" + bytes([i]) + BE32(n))[:15], 0 <= n < 2097152")
    print("          (sum of the 32 120-bit values) mod 2^120 == %030x, nonces distinct" % TARGET)
    print("plan    : 32 lanes of 2^20 nonces, 5 merge levels (20+20+20+20+40 bits)")
    for widths in ([20, 20, 20, 20, 40], [20, 20, 20, 19, 41]):
        print("try     : chunk widths %s (sum %d)" % (widths, sum(widths)))
        sols = wagner(widths)
        if sols:
            ns = sols[0]
            flag = ",".join("%06x" % n for n in ns)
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
