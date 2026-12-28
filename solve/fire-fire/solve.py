#!/usr/bin/env python3
"""FIRE_FIRE (idktheCTF, crypto 100) - 6x6 Polybius square.

"Torches, torches on either side. A total of 12 I can see reside."
Six torches on each side of a 6x6 Polybius square: every character is two
digits, 1-6, row then column.

ciphertext.txt is the digit-pair stream with spaces and punctuation kept.
The square was recovered as a substitution: the flag prefix 113512{ -> idk{
pins 11=i, 35=d, 12=k, the repeated 162122 -> the pins 16=t, 21=h, 22=e, and
dictionary word patterns fill in the rest.

       1 2 3 4 5 6
    1  i k n o w t
    2  h e p l y b
    3  u s a c d f
    4  g j m q r v
    5  x z 0 1 2 3
    6  4 5 6 7 8 9

Run:  python3 solve.py
"""

import re
import textwrap
from pathlib import Path

HERE = Path(__file__).resolve().parent

SQUARE = {
    "11": "i", "12": "k", "13": "n", "14": "o", "15": "w", "16": "t",
    "21": "h", "22": "e", "23": "p", "24": "l", "25": "y", "26": "b",
    "31": "u", "32": "s", "33": "a", "34": "c", "35": "d", "36": "f",
    "41": "g", "42": "j", "43": "m", "44": "q", "45": "r", "46": "v",
    "51": "x", "52": "z", "53": "0", "54": "1", "55": "2", "56": "3",
    "61": "4", "62": "5", "63": "6", "64": "7", "65": "8", "66": "9",
}


def decode(ciphertext: str) -> str:
    out = []
    i = 0
    while i < len(ciphertext):
        pair = ciphertext[i:i + 2]
        if len(pair) == 2 and pair in SQUARE:
            out.append(SQUARE[pair])
            i += 2
        else:
            out.append(ciphertext[i])
            i += 1
    return "".join(out)


def main() -> None:
    ciphertext = (HERE / "ciphertext.txt").read_text(encoding="utf-8").strip()
    plaintext = decode(ciphertext)
    for paragraph in plaintext.split("\n\n"):
        for line in textwrap.wrap(paragraph, width=92):
            print(line)
        print()
    flag = re.search(r"idk\{[^}]*\}", plaintext).group(0)
    print("flag:", flag)
    print("flag length:", len(flag))


if __name__ == "__main__":
    main()
