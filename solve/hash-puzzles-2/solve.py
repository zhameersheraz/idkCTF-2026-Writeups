#!/usr/bin/env python3
"""Hash Puzzles 2 - idktheCTF 2026

Find two ASCII strings

    left_<nonce1>      right_<nonce2>

whose SHA-256 digests share the first 9 hexadecimal characters (36 bits).
Both nonces are decimal integers in 0..9,999,999 (seven nines: read the bound
line at high zoom, it is 9999999, not 999999), canonical (no leading zeroes),
and each string is hashed on its own, never the pipe-joined submission.

Why this is easy: both nonces are free, so this is a birthday / meet-in-the-
middle search, not a preimage search.  In the full allowed ranges there are
10^7 x 10^7 = 10^14 candidate pairs against 2^36 = 68,719,476,736 possible
36-bit fingerprints, so 10^14 / 2^36 = 1455.2 colliding pairs are expected.

The accepted pair (left_1803188|right_53580) is the first hit when the left
table holds the 2,000,000 strings left_0..left_1999999 and the right nonces
are scanned from 0 upward.  Each right hash then hits the table with
probability 2,000,000 / 2^36 = 2.91e-5, so the first hit is expected near
right nonce 2^36 / 2,000,000 = 34,360 (the 2M x 10M ranges hold 291.0 pairs
in total).  That default search takes about 11 seconds in plain Python.

Usage:
    python3 solve.py                                  # accepted pair, 2M left table
    python3 solve.py --all                            # list every pair (2M x 10M)
    python3 solve.py --left-max 999999 --right-max 999999 --all
                                                      # the 1M misread: 12 pairs
    python3 solve.py --verify "left_1803188|right_53580"   # check a pair
"""

import hashlib
import re
import sys
import time

LEFT_PREFIX = "left_"
RIGHT_PREFIX = "right_"
MAX_NONCE = 9_999_999
LEFT_TABLE_MAX = 1_999_999
RIGHT_SCAN_MAX = 9_999_999
HEX_CHARS = 9
FINGERPRINT_SPACE = 16 ** HEX_CHARS  # 2^36 = 68,719,476,736

NONCE_RE = r"(0|[1-9][0-9]{0,6})"
PAIR_RE = re.compile(r"^left_" + NONCE_RE + r"\|right_" + NONCE_RE + r"$")
LEFT_RE = re.compile(r"^left_" + NONCE_RE + r"$")
RIGHT_RE = re.compile(r"^right_" + NONCE_RE + r"$")


def sha256_hex(text):
    return hashlib.sha256(text.encode("ascii")).hexdigest()


def fingerprint(text):
    """First 9 lowercase hex characters of the SHA-256 digest (36 bits)."""
    return sha256_hex(text)[:HEX_CHARS]


def parse_pair(line):
    """Validate 'left_<n1>|right_<n2>' against the dialog rules (text form)."""
    line = line.strip()
    m = PAIR_RE.match(line)
    if not m:
        return None, "format is not left_<nonce1>|right_<nonce2> (canonical decimal nonces)"
    n1, n2 = int(m.group(1)), int(m.group(2))
    if n1 > MAX_NONCE or n2 > MAX_NONCE:
        return None, "a nonce is outside 0..%d" % MAX_NONCE
    return (n1, n2), None


def verify_pair(n1, n2):
    """Recompute both digests and check every requirement from the dialog."""
    left = LEFT_PREFIX + str(n1)
    right = RIGHT_PREFIX + str(n2)
    dl, dr = sha256_hex(left), sha256_hex(right)
    checks = {
        "range": 0 <= n1 <= MAX_NONCE and 0 <= n2 <= MAX_NONCE,
        "canonical": all(s == "0" or not s.startswith("0") for s in (str(n1), str(n2))),
        "formats": bool(LEFT_RE.match(left)) and bool(RIGHT_RE.match(right)),
        "differ": left != right,
        "prefix9": dl[:HEX_CHARS] == dr[:HEX_CHARS],
    }
    return left, right, dl, dr, checks


def search(left_max, right_max, stop_first=True):
    """Meet in the middle over both nonce ranges."""
    t0 = time.time()
    left_first = {}      # prefix -> smallest left nonce with that prefix
    left_extra = {}      # prefix -> [other left nonces with that prefix]
    for n in range(left_max + 1):
        p = fingerprint(LEFT_PREFIX + str(n))
        if p in left_first:
            left_extra.setdefault(p, []).append(n)
        else:
            left_first[p] = n
    t_left = time.time() - t0

    t1 = time.time()
    pairs = []           # (left nonce, right nonce, shared prefix), right ascending
    right_hashes = 0
    for n in range(right_max + 1):
        right_hashes += 1
        p = fingerprint(RIGHT_PREFIX + str(n))
        if p in left_first:
            for ln in [left_first[p]] + left_extra.get(p, []):
                pairs.append((ln, n, p))
                if stop_first:
                    break
            if stop_first and pairs:
                break
    t_right = time.time() - t1

    stats = {
        "left_hashes": left_max + 1,
        "right_hashes": right_hashes,
        "distinct_prefixes": len(left_first),
        "left_internal": sum(len(v) for v in left_extra.values()),
        "left_time": t_left,
        "right_time": t_right,
        "total_time": time.time() - t0,
    }
    return pairs, stats


def main():
    args = sys.argv[1:]
    if "--help" in args or "-h" in args:
        print(__doc__.strip())
        return

    if "--verify" in args:
        line = args[args.index("--verify") + 1]
        pair, err = parse_pair(line)
        if err:
            print("submission: %s" % line.strip())
            print("result    : NOT valid (%s)" % err)
            sys.exit(1)
        n1, n2 = pair
        left, right, dl, dr, checks = verify_pair(n1, n2)
        print("submission: %s" % line.strip())
        print("left      : %-14s sha256 = %s" % (left, dl))
        print("right     : %-14s sha256 = %s" % (right, dr))
        print("prefixes  : left %s / right %s (first %d hex chars = %d bits)"
              % (dl[:HEX_CHARS], dr[:HEX_CHARS], HEX_CHARS, 4 * HEX_CHARS))
        print("checks    : " + ", ".join("%s: %s" % (k, v) for k, v in checks.items()))
        ok = all(checks.values())
        print("result    : %s" % ("valid collision pair" if ok else "NOT valid"))
        sys.exit(0 if ok else 1)

    left_max = LEFT_TABLE_MAX
    right_max = RIGHT_SCAN_MAX
    if "--left-max" in args:
        left_max = int(args[args.index("--left-max") + 1])
    if "--right-max" in args:
        right_max = int(args[args.index("--right-max") + 1])
    show_all = "--all" in args
    stop_first = not show_all

    n_left = left_max + 1
    n_right = right_max + 1
    print("rules   : sha256(\"left_<n1>\")[:9] == sha256(\"right_<n2>\")[:9]")
    print("          n1, n2 in 0..9999999, canonical decimal, each string hashed alone")
    print("table   : left 0..%d (%d strings) -> prefix table" % (left_max, n_left))
    print("right   : scan 0..%d from 0, %s" % (right_max, "stop at the first hit" if stop_first else "list all pairs"))
    print("expect  : %d x %d / 2^36 = %.2f colliding pairs in these ranges"
          % (n_left, n_right, n_left * n_right / FINGERPRINT_SPACE))
    print("          per right hash p = %d/2^36 = %.2e, first hit near %d"
          % (n_left, n_left / FINGERPRINT_SPACE, round(FINGERPRINT_SPACE / n_left)))

    pairs, st = search(left_max, right_max, stop_first=stop_first)

    print("left    : %d hashes, %d distinct 36-bit prefixes, %d internal collisions"
          % (st["left_hashes"], st["distinct_prefixes"], st["left_internal"]))
    if stop_first:
        print("right   : %d hashes scanned (stopped at the first hit)" % st["right_hashes"])
    else:
        print("right   : %d hashes scanned" % st["right_hashes"])
        print("pairs   : %d colliding pair(s) found" % len(pairs))

    if not pairs:
        print("result  : no collision in these ranges")
        print("time    : %.2f s (%d hashes)"
              % (st["total_time"], st["left_hashes"] + st["right_hashes"]))
        sys.exit(1)

    if show_all:
        print("all pairs (left nonce, right nonce, shared 9-hex prefix):")
        for i, (n1, n2, p) in enumerate(pairs, 1):
            print("  %2d. left_%-7d right_%-6d  %s" % (i, n1, n2, p))

    n1, n2, p = pairs[0]
    left, right, dl, dr, checks = verify_pair(n1, n2)
    print("first   : left_%d|right_%d   shared prefix %s" % (n1, n2, p))
    print("  left  : %-14s sha256 = %s" % (left, dl))
    print("  right : %-14s sha256 = %s" % (right, dr))
    print("check   : " + ", ".join("%s: %s" % (k, v) for k, v in checks.items()))
    ok = all(checks.values()) and dl[:HEX_CHARS] == dr[:HEX_CHARS]
    print("time    : %.2f s (%d hashes)"
          % (st["total_time"], st["left_hashes"] + st["right_hashes"]))
    if not ok:
        sys.exit("internal check failed")
    print("answer  : %s|%s" % (left, right))


if __name__ == "__main__":
    main()
