#!/usr/bin/env python3
"""unlucky sevens - idktheCTF 2026

message.txt holds 8 lines of 7 groups, each group 7 digits of 6 and 7.

    6 -> 0, 7 -> 1    gives 56 seven-bit words
    Hamming(7,4)      each word has exactly one flipped bit (syndrome != 0);
                      flip it back, read the data bits at positions 3, 5, 6, 7
    56 nibbles        -> 28 bytes of XOR ciphertext
    XOR               repeating key "mis7trails!" -> flag

Usage:
    python3 solve.py [--no-check]
"""

import os
import sys
from collections import Counter

KEY = b"mis7trails!"
EXPECTED = "idk{h4mm1ng_7s_ar3_lucky_6s}"


def hamming74(word):
    """Decode one 7-bit word (bit 6 = position 1 ... bit 0 = position 7).

    Returns (syndrome, corrected_word, nibble, flipped_position).
    The parity positions are 1, 2 and 4, the data positions are 3, 5, 6, 7.
    """
    syndrome = 0
    for pos in range(1, 8):
        if (word >> (7 - pos)) & 1:
            syndrome ^= pos
    corrected = word
    if syndrome:
        corrected ^= 1 << (7 - syndrome)
    nibble = (
        (((corrected >> 4) & 1) << 3)
        | (((corrected >> 2) & 1) << 2)
        | (((corrected >> 1) & 1) << 1)
        | (corrected & 1)
    )
    return syndrome, corrected, nibble, syndrome


def run(path):
    groups = open(path, "r", encoding="ascii").read().split()
    if len(groups) != 56 or any(len(g) != 7 or set(g) - {"6", "7"} for g in groups):
        sys.exit("message.txt must hold 56 groups of seven 6/7 digits")

    words = [int("".join("1" if c == "7" else "0" for c in g), 2) for g in groups]
    decoded = [hamming74(w) for w in words]
    syndromes = [d[0] for d in decoded]
    nibbles = [d[2] for d in decoded]

    cipher = bytes((nibbles[i] << 4) | nibbles[i + 1] for i in range(0, 56, 2))
    flag = bytes(b ^ KEY[i % len(KEY)] for i, b in enumerate(cipher))

    print("message  : %s (8 lines x 7 groups x 7 digits, 392 bits)" % os.path.basename(path))
    print("words    : 56 Hamming(7,4) words, 6 -> 0, 7 -> 1")
    print("errors   : %d/56 words had one flipped bit, %d/56 syndromes zero"
          % (sum(1 for s in syndromes if s), sum(1 for s in syndromes if not s)))
    print("trail    : " + "".join(str(s) for s in syndromes))
    print("trail    : positions %s" % dict(sorted(Counter(syndromes).items())))
    print("nibbles  : " + "".join("%x" % n for n in nibbles))
    print("cipher   : " + cipher.hex())
    print("key      : %s (repeating, %d bytes)" % (KEY.decode(), len(KEY)))
    print("flag     : " + flag.decode("ascii", "replace"))
    return cipher, flag.decode("ascii", "replace")


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    args = [a for a in sys.argv[1:] if a != "--no-check"]
    path = args[0] if args else os.path.join(here, "message.txt")
    cipher, flag = run(path)
    if "--no-check" in sys.argv[1:]:
        return
    if flag != EXPECTED:
        sys.exit("flag does not match the expected value")
    print("check    : flag matches the expected value")


if __name__ == "__main__":
    main()
