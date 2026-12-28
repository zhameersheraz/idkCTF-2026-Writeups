#!/usr/bin/env python3
"""Spartan_Attack (idktheCTF, crypto 100) - scytale transposition.

"Do you like anagrams? The Spartans sure did!" points at the Spartan scytale:
the plaintext was written across a strip wrapped around a rod, and the strip
was then read along the columns.

ciphertext.txt is the column-by-column read of a 561-character plaintext.
Trying every column count, 17 puts the letters back into English and ends
with the flag.

Run:  python3 solve.py
"""

import re
import textwrap
from pathlib import Path

HERE = Path(__file__).resolve().parent


def scytale_decrypt(ciphertext: str, columns: int) -> str:
    """Undo a scytale that wrote the plaintext in rows of `columns` columns."""
    n = len(ciphertext)
    base, extra = divmod(n, columns)
    cols = []
    idx = 0
    for c in range(columns):
        length = base + (1 if c < extra else 0)
        cols.append(ciphertext[idx:idx + length])
        idx += length

    out = []
    for r in range(base + (1 if extra else 0)):
        for c in range(columns):
            if r < len(cols[c]):
                out.append(cols[c][r])
    return "".join(out)


def main() -> None:
    ciphertext = (HERE / "ciphertext.txt").read_text(encoding="utf-8").strip()
    print("ciphertext length:", len(ciphertext))

    for columns in range(2, len(ciphertext)):
        text = scytale_decrypt(ciphertext, columns)
        if "idk{" in text:
            print("scytale columns:", columns)
            print("plaintext:")
            for line in textwrap.wrap(text, width=92):
                print("  " + line)
            flag = re.search(r"idk\{[^}]*\}", text).group(0)
            print("flag:", flag)
            return

    print("no scytale width produced idk{...}")


if __name__ == "__main__":
    main()
