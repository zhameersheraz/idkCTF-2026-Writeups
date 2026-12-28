#!/usr/bin/env python3
"""Hash Puzzles 1 - idktheCTF 2026

The challenge gives one SHA-256 digest and a tiny, well-defined search space:

    sha256("idktheCTF-2026:<nonce>") == 5e90e15538b1c1985c83f6122e0452e9d4227474c2c7114a96c60c3131ad4e9c

where <nonce> is a canonical decimal integer between 0 and 20,000,000
inclusive (no leading zeros except for 0 itself) and the hash is taken over
the complete ASCII string.

SHA-256 is a one-way function, but the nonce space is only 20,000,001
candidates, so a straight linear sweep finds the preimage. The sweep hashes
"idktheCTF-2026:0", "idktheCTF-2026:1", ... in order and stops at the first
digest equal to the target.

Usage:
    python3 solve.py [--max N] [--no-check]
    python3 solve.py --max 2000000      # reproduce the too-short first search
"""

import hashlib
import sys
import time

TARGET = "5e90e15538b1c1985c83f6122e0452e9d4227474c2c7114a96c60c3131ad4e9c"
PREFIX = "idktheCTF-2026:"
MAX_NONCE = 20_000_000
EXPECTED = PREFIX + "19382417"


def main():
    args = sys.argv[1:]
    max_nonce = MAX_NONCE
    if "--max" in args:
        max_nonce = int(args[args.index("--max") + 1])

    print("target  : %s" % TARGET)
    print("format  : sha256(\"%s<nonce>\")" % PREFIX)
    print("rules   : nonce in 0..%d, canonical decimal, no leading zeros" % MAX_NONCE)

    sha256 = hashlib.sha256
    prefix = PREFIX.encode("ascii")
    t0 = time.time()
    hit = None
    for nonce in range(max_nonce + 1):
        digest = sha256(prefix + str(nonce).encode("ascii")).hexdigest()
        if digest == TARGET:
            hit = nonce
            break
    elapsed = time.time() - t0
    checked = (hit if hit is not None else max_nonce) + 1

    if hit is None:
        print("search  : 0..%d (%d candidates) in %.1f s, no match"
              % (max_nonce, checked, elapsed))
        print("next    : the challenge range is 0..%d, raise --max" % MAX_NONCE)
        sys.exit(1)

    string = PREFIX + str(hit)
    digest = sha256(string.encode("ascii")).hexdigest()

    print("search  : 0..%d (%d candidates) in %.1f s, match at nonce %d"
          % (hit, checked, elapsed, hit))
    print("string  : %s" % string)
    print("digest  : %s" % digest)

    # re-check every rule from the dialog on the recovered string
    ok_range = 0 <= hit <= MAX_NONCE
    ok_decimal = str(hit).isdigit() and (hit == 0 or not str(hit).startswith("0"))
    ok_digest = digest == TARGET
    ok = ok_range and ok_decimal and ok_digest
    print("check   : digest == target: %s, in range: %s, canonical decimal: %s"
          % (ok_digest, ok_range, ok_decimal))
    print("flag    : %s" % string)
    if "--no-check" not in args:
        if not ok or string != EXPECTED:
            sys.exit("result does not match the expected value")
        print("verify  : string equals the expected answer")


if __name__ == "__main__":
    main()
