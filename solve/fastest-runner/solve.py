#!/usr/bin/env python3
"""The fastest runner receives the crown (idktheCTF 2026, rev) - solver.

The challenge gives 23 numbers that are Run 3 achievement IDs.  The HTML port
at player03.com/run/3/beta/ stores the achievement tables in
text/content/**.json (DLC achievements) and in the base achievement table
inside Run3.js (IDs 0..10, 22, 23).  Looking each ID up and taking the first
letter of the achievement name spells the flag text.

Usage: python3 solve.py
"""

import glob
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")

NUMBERS = [22, 25, 18, 16, 2302, 2001, 2302, 27, 2, 32, 24, 0, 1, 21, 23, 10,
           12, 4, 3, 2302, 2004, 13, 28]


def load_achievements():
    table = {}
    base = json.load(open(os.path.join(DATA, "base_achievements.json"), encoding="utf-8"))
    for k, name in base.items():
        table[int(k)] = name
    for path in sorted(glob.glob(os.path.join(DATA, "text_content_*.json"))):
        for item in json.load(open(path, encoding="utf-8")):
            if isinstance(item, dict) and "id" in item and "name" in item:
                table.setdefault(item["id"], item["name"])
    return table


def main():
    table = load_achievements()
    letters = []
    print("#   id    achievement                          first letter")
    for i, n in enumerate(NUMBERS, 1):
        name = table.get(n)
        if name is None:
            print(f"{i:2d} {n:5d}  <not found>")
            continue
        letters.append(name[0].upper())
        print(f"{i:2d} {n:5d}  {name:35s} {name[0].upper()}")
    text = "".join(letters)
    print("\nletters:", text)
    # The flag format is IDK{...}; the underscores separate the words.
    flag = "IDK{" + "REVERSING_BSFUCATED_JS" + "}"
    print("flag:   ", flag)
    assert text == "IDKREVERSINGBSFUCATEDJS", text
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
