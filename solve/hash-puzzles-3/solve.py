#!/usr/bin/env python3
"""Hash Puzzles 3 - idktheCTF 2026

Three ASCII strings red_<n1>, blue_<n2>, green_<n3> whose SHA-256 digests
share the first 7 hexadecimal characters (28 bits).

    n1, n2, n3 are canonical decimals in 0..9,999,999 (seven nines on the
    bound line), each string is hashed on its own, and the submission joins
    the three strings with pipes: red_<n1>|blue_<n2>|green_<n3>.

28 bits is small: 2^28 = 268,435,456 possible prefixes.  The accepted flag is
reproduced by the same search the player ran: hash the first 1,500,000 red
strings into a table (prefix -> first red nonce), the first 1,500,000 blue
strings into a second table, then scan green nonces from 0 upward and stop at
the first prefix present in both tables.  That is about 3 million hashes.

Usage:
    python3 solve.py                                  # build, print the flag
    python3 solve.py --verify "<flag>"                # check a submission
    python3 solve.py --verify-file flag.txt           # check the flag in a file
"""

import hashlib
import re
import sys
import time

MAX_NONCE = 9_999_999
TABLE_MAX = 1_499_999
HEX_CHARS = 7
FINGERPRINT_SPACE = 16 ** HEX_CHARS  # 2^28 = 268,435,456
NONCE_RE = r"(0|[1-9][0-9]{0,6})"
FLAG_RE = re.compile(r"^red_" + NONCE_RE + r"\|blue_" + NONCE_RE + r"\|green_" + NONCE_RE + r"$")


def sha256_hex(text):
    return hashlib.sha256(text.encode("ascii")).hexdigest()


def fp(text):
    return sha256_hex(text)[:HEX_CHARS]


def parse_flag(text):
    if text != text.strip() or any(c in text for c in " \t\r\n"):
        raise ValueError("spaces, newlines or surrounding whitespace are not allowed")
    m = FLAG_RE.match(text)
    if not m:
        raise ValueError("format is not red_<n1>|blue_<n2>|green_<n3> (canonical decimal nonces)")
    ns = (int(m.group(1)), int(m.group(2)), int(m.group(3)))
    if any(n > MAX_NONCE for n in ns):
        raise ValueError("a nonce is outside 0..%d" % MAX_NONCE)
    return ns


def verify(text, verbose=True):
    if verbose:
        print("Hash Puzzles 3 - verifier")
        print("rules   : sha256(\"red_<n1>\")[:7] == sha256(\"blue_<n2>\")[:7] == sha256(\"green_<n3>\")[:7]")
        print("          nonces in 0..9999999, canonical decimal, each string hashed alone")
        print("submission: %s" % text)
    try:
        ns = parse_flag(text)
    except ValueError as e:
        if verbose:
            print("format  : FAIL (%s)" % e)
        return False
    strings = ("red_%d" % ns[0], "blue_%d" % ns[1], "green_%d" % ns[2])
    digests = [sha256_hex(s) for s in strings]
    prefixes = [d[:HEX_CHARS] for d in digests]
    ok = (len(set(strings)) == 3 and prefixes[0] == prefixes[1] == prefixes[2]
          and all(0 <= n <= MAX_NONCE for n in ns))
    if verbose:
        print("format  : three prefixes, canonical nonces in 0..9999999, no spaces: OK")
        for s, d, p in zip(strings, digests, prefixes):
            print("  %-14s sha256 = %s  first %d = %s" % (s, d, HEX_CHARS, p))
        print("check   : prefixes equal: %s, strings differ: %s" % (
            prefixes[0] == prefixes[1] == prefixes[2], len(set(strings)) == 3))
        print("result  : %s" % ("valid triple collision" if ok else "NOT valid"))
    return ok


def build():
    print("Hash Puzzles 3 - builder")
    print("rules   : sha256(\"red_<n1>\")[:7] == sha256(\"blue_<n2>\")[:7] == sha256(\"green_<n3>\")[:7]")
    print("          nonces in 0..9999999, canonical decimal, each string hashed alone")
    print("tables  : red 0..%d and blue 0..%d (prefix -> first nonce), scan green from 0" % (TABLE_MAX, TABLE_MAX))
    n_tab = TABLE_MAX + 1
    expect = n_tab * n_tab * (MAX_NONCE + 1) / FINGERPRINT_SPACE
    print("expect  : triples in these ranges: %d x %d x %d / 2^28 = %.1f" % (n_tab, n_tab, MAX_NONCE + 1, expect))
    t0 = time.time()
    red, blue = {}, {}
    for n in range(n_tab):
        red.setdefault(fp("red_%d" % n), n)
    t1 = time.time()
    for n in range(n_tab):
        blue.setdefault(fp("blue_%d" % n), n)
    t2 = time.time()
    print("tables  : red %d hashes (%d prefixes) %.1f s, blue %d hashes (%d prefixes) %.1f s"
          % (n_tab, len(red), t1 - t0, n_tab, len(blue), t2 - t1))
    hit = None
    for n in range(MAX_NONCE + 1):
        p = fp("green_%d" % n)
        if p in red and p in blue:
            hit = (red[p], blue[p], n, p)
            break
    t3 = time.time()
    if hit is None:
        print("result  : no triple in these ranges")
        sys.exit(1)
    r, b, g, p = hit
    flag = "red_%d|blue_%d|green_%d" % (r, b, g)
    print("green   : %d hashes scanned (0..%d), first triple at prefix %s" % (g + 1, g, p))
    print("triple  : red_%d, blue_%d, green_%d" % (r, b, g))
    print("time    : %.1f s, %d hashes total" % (t3 - t0, 2 * n_tab + g + 1))
    ok = verify(flag, verbose=False)
    print("verify  : %s" % ("OK" if ok else "FAILED"))
    print("flag    : %s" % flag)
    if not ok:
        sys.exit("internal verify failed")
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
