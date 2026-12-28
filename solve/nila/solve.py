#!/usr/bin/env python3
"""Nila (idktheCTF, misc 100) - crack the SHA-256 written on the plate.

chall.png carries one 64-hex string, wrapped over four lines because the
text box is proportional:

    5eb67f9f8409b9c3f
    739735633cbdf921
    21393d0e13bd0f46
    4b1b2a6a15ad2dc

64 hex characters is a SHA-256 digest. Cracking it against a wordlist gives
"brown": the plate holds a hash, its original text is brown, and hash + brown
is the breakfast from the caption.

Run:  python3 solve.py
"""

import gzip
import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
TARGET = "5eb67f9f8409b9c3f739735633cbdf92121393d0e13bd0f464b1b2a6a15ad2dc"


def main() -> None:
    print("hash:", TARGET)
    print("length:", len(TARGET), "hex characters -> SHA-256")

    found = None
    with gzip.open(HERE / "words.txt.gz", "rt", encoding="utf-8", errors="ignore") as fh:
        for line in fh:
            word = line.strip()
            if not word:
                continue
            for candidate in (word, word.capitalize()):
                if hashlib.sha256(candidate.encode()).hexdigest() == TARGET:
                    found = candidate
                    break
            if found:
                break

    if not found:
        print("no match in wordlist")
        return

    print("cracked:", found)
    print(f"food: hash + {found} = hash browns")
    print("flag:", "idk{" + found + "}")


if __name__ == "__main__":
    main()
