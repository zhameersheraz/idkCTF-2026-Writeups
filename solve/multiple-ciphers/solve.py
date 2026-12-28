#!/usr/bin/env python3
"""Multiple_Ciphers (idktheCTF, crypto 100) - Vigenere cipher.

"Instead of just having one cipher, let's have multiple!"
The Vigenere cipher is a series of Caesar shifts driven by a repeating key.
The plaintext turns out to be the paragraph about the Vigenere cipher itself,
so aligning it with the ciphertext gives the shifts directly:

    trickykeytrickykee   (18 letters, repeating)

A 9-letter key "trickykey" decodes almost the whole text, but every 18th
letter comes out wrong ("iy" for "is", "encryptitg" for "encrypting"); the
18-letter key fixes those and gives the flag.

Run:  python3 solve.py
"""

import re
import textwrap
from pathlib import Path

HERE = Path(__file__).resolve().parent
KEY = "trickykeytrickykee"


def vigenere_decrypt(text: str, key: str) -> str:
    out = []
    k = 0
    for ch in text:
        if "a" <= ch.lower() <= "z":
            shift = ord(key[k % len(key)]) - ord("a")
            value = (ord(ch.lower()) - ord("a") - shift) % 26
            out.append(chr(value + (ord("A") if ch.isupper() else ord("a"))))
            k += 1
        else:
            out.append(ch)
    return "".join(out)


def main() -> None:
    ciphertext = (HERE / "ciphertext.txt").read_text(encoding="utf-8").strip()
    plaintext = vigenere_decrypt(ciphertext, KEY)
    for paragraph in plaintext.split("\n\n"):
        for line in textwrap.wrap(paragraph, width=92):
            print(line)
        print()
    flag = re.search(r"idk\{[^}]*\}", plaintext).group(0)
    print("flag:", flag)


if __name__ == "__main__":
    main()
