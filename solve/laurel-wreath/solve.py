#!/usr/bin/env python3
"""Laurel_Wreath (idktheCTF, crypto 100) - Caesar cipher.

"I remember seeing a laurel wreath somewhere. Who wore it?"
Julius Caesar wore a laurel wreath, and the Caesar cipher shifts every letter
by a fixed amount. Trying all 26 shifts, shift -3 turns ciphertext.txt into
the flag.

Run:  python3 solve.py
"""

import re
from pathlib import Path

HERE = Path(__file__).resolve().parent


def caesar(text: str, shift: int) -> str:
    out = []
    for ch in text:
        if "a" <= ch <= "z":
            out.append(chr((ord(ch) - ord("a") + shift) % 26 + ord("a")))
        elif "A" <= ch <= "Z":
            out.append(chr((ord(ch) - ord("A") + shift) % 26 + ord("A")))
        else:
            out.append(ch)
    return "".join(out)


def main() -> None:
    ciphertext = (HERE / "ciphertext.txt").read_text(encoding="utf-8").strip()
    print("ciphertext:", ciphertext)

    for shift in range(26):
        text = caesar(ciphertext, shift)
        if text.startswith("idk{"):
            print("shift:", (shift - 26) if shift > 13 else shift)
            print("plaintext:", text)
            print("flag:", re.search(r"idk\{[^}]*\}", text).group(0))
            return

    print("no shift produced idk{...}")


if __name__ == "__main__":
    main()
