#!/usr/bin/env python3
"""First_Cryptanalysis (idktheCTF, crypto 100) - monoalphabetic substitution.

"Atbash has 1 possibility and Caesar has 26. This one has 403291461126605635584000000."
403291461126605635584000000 is 26!, the key space of a simple substitution cipher.

The mapping was recovered by frequency analysis and word patterns:
- most frequent cipher letters: y(54) e(46) k(41) p(36) m(36) l(34) s(32) d(28) a(27)
- y=e from frequency, pdy=the, koh=idk (the flag prefix), es=an, Elen=Arab,
  fepdyfepkjkes=mathematician, rdkcamardyl=philosopher, ...
- recovered cipher -> plain alphabet:
    abcdefghijklmnopqrstuvwxyz
    oqlhamgkfcirsbdtupnjvwxyez

Run:  python3 solve.py
"""

import re
from pathlib import Path

HERE = Path(__file__).resolve().parent

CIPHER_ALPHABET = "abcdefghijklmnopqrstuvwxyz"
PLAIN_ALPHABET = "oqlhamgkfcirsbdtupnjvwxyez"


def decrypt(text: str) -> str:
    table = {}
    for c, p in zip(CIPHER_ALPHABET, PLAIN_ALPHABET):
        table[c] = p
        table[c.upper()] = p.upper()
    return "".join(table.get(ch, ch) for ch in text)


def main() -> None:
    ciphertext = (HERE / "ciphertext.txt").read_text(encoding="utf-8").strip()
    plaintext = decrypt(ciphertext)
    print(plaintext)
    flag = re.search(r"idk\{[^}]*\}", plaintext).group(0)
    print("flag:", flag)


if __name__ == "__main__":
    main()
