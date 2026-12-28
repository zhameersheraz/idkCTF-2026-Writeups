#!/usr/bin/env python3
"""Mystical Magic Number (idktheCTF, misc 100) - offline decoder.

glevwix.txt holds 67 characters, every one of them unique: it is a custom
digit alphabet.  secret.txt is one big number written in base 67 with that
alphabet.  Converting the number to bytes gives the Mason's reply.

Offline only: reads the two local files, prints the message and the flag.
Run:  python -u solve.py
"""

import textwrap
from pathlib import Path

HERE = Path(__file__).resolve().parent


def decode_base(secret: str, alphabet: str) -> bytes:
    """Interpret `secret` as a base-N integer (N = len(alphabet)) and return its bytes."""
    if len(set(alphabet)) != len(alphabet):
        raise ValueError("the alphabet contains duplicate characters")
    index = {ch: i for i, ch in enumerate(alphabet)}
    base = len(alphabet)
    number = 0
    for ch in secret:
        if ch not in index:
            raise ValueError(f"character {ch!r} is not in the alphabet")
        number = number * base + index[ch]
    return number.to_bytes((number.bit_length() + 7) // 8, "big")


def main() -> None:
    alphabet = (HERE / "glevwix.txt").read_text(encoding="utf-8").strip()
    secret = (HERE / "secret.txt").read_text(encoding="utf-8").strip()

    print(f"glevwix.txt : {len(alphabet)} characters, {len(set(alphabet))} distinct -> base {len(alphabet)} alphabet")
    print(f"secret.txt  : {len(secret)} characters -> one base-{len(alphabet)} number")

    message = decode_base(secret, alphabet).decode("utf-8")
    print("decoded message:")
    for line in textwrap.wrap(message, width=92):
        print("  " + line)

    flag = message[message.index("idk{") : message.index("}") + 1]
    print("flag:", flag)


if __name__ == "__main__":
    main()
