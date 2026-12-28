#!/usr/bin/env python3
"""Layered Feathers (idktheCTF, crypto 200) - base64 / decimal / hex / Caesar + ROT47.

"Some feathers got lost in the sauce can you find them?"

chall.txt is one long base64 string. It peels down through four layers:

    1. base64 decode            -> decimal ASCII codes separated by spaces
    2. decimal ASCII -> text    -> a hex string
    3. hex decode               -> :5<O3`F5_7r07e2H96F07`@4<0H@86H96FQ
    4. ROT47                    -> idk~b1ud0fC_f6awheu_f1ock_wogewheu"

Layer 4 is almost readable leet ("birds of a feather flock together"),
but the braces and some letters are off by +3. "Sauce" = Caesar dressing:
before ROT47 the letters were shifted by a Caesar +3, so shifting the
letters back by 3 and applying ROT47 gives the flag.

Run:  python3 solve.py
"""

import base64
from pathlib import Path

HERE = Path(__file__).resolve().parent


def rot47(text: str) -> str:
    out = []
    for ch in text:
        o = ord(ch)
        if 33 <= o <= 126:
            out.append(chr(33 + (o - 33 + 47) % 94))
        else:
            out.append(ch)
    return "".join(out)


def caesar_letters(text: str, shift: int) -> str:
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
    blob = (HERE / "chall.txt").read_text(encoding="ascii").strip()

    # Layer 1: base64 -> "51 65 32 ..."
    codes = base64.b64decode(blob).decode("ascii")
    print("[1] base64   :", codes[:56] + " ...")

    # Layer 2: decimal ASCII codes -> "3A 35 3C ..."
    hexstr = "".join(chr(int(n)) for n in codes.split())
    print("[2] decimal  :", hexstr[:56] + " ...")

    # Layer 3: hex -> 35 bytes of text
    raw = bytes.fromhex(hexstr.replace(" ", "")).decode("ascii")
    print("[3] hex      :", raw)

    # Layer 4: ROT47 is almost readable; the remaining errors are a Caesar +3
    near = rot47(raw)
    print("[4] ROT47    :", near, " (almost readable)")

    # The "sauce" is Caesar dressing: undo the +3 shift on letters, then ROT47
    uncaesar = caesar_letters(raw, -3)
    print("[5] undo +3  :", uncaesar)
    flag = rot47(uncaesar)
    print("[6] ROT47    :", flag)
    print("flag:", flag)

    # Forward check: flag -> ROT47 -> Caesar +3 on letters -> raw
    assert caesar_letters(rot47(flag), 3) == raw


if __name__ == "__main__":
    main()
