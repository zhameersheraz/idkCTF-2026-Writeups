#!/usr/bin/env python3
"""Square_and_Fair (idktheCTF, crypto 200) - 6x6 Playfair with reversed shifts.

"Who doesn't like squares? The bigger, the better!"

The ciphertext keeps spaces and punctuation, but mixes letters and digits.
It is a Playfair cipher over the 36-character alphabet a-z0-9 (a 6x6 square,
hence "the bigger, the better"), with the shift direction reversed:
same row shifts LEFT on encryption, same column shifts UP, and rectangle
pairs swap columns.  Decryption therefore shifts RIGHT / DOWN.

The square below was recovered from the crib "the playfair cipher is a
method of secret-key encryption invented by charles wheatstone in 1854"
(the plaintext of the first paragraph) by solving the Playfair case
constraints for the known digraphs.

Run:  python3 solve.py
"""

from pathlib import Path

HERE = Path(__file__).resolve().parent

SQUARE = [
    "vtplkw",
    "hgdcbj",
    "noferm",
    "uqxisa",
    "876549",
    "210zy3",
]
N = 6
POS = {SQUARE[r][c]: (r, c) for r in range(N) for c in range(N)}


def decrypt(ciphertext: str) -> str:
    """Decrypt the alphanumeric stream (right for same row, down for same column)."""
    alnum = [ch for ch in ciphertext.lower() if ch.isalnum()]
    out = []
    for i in range(0, len(alnum) - 1, 2):
        a, b = alnum[i], alnum[i + 1]
        ra, ca = POS[a]
        rb, cb = POS[b]
        if ra == rb:
            out.append(SQUARE[ra][(ca + 1) % N])
            out.append(SQUARE[rb][(cb + 1) % N])
        elif ca == cb:
            out.append(SQUARE[(ra + 1) % N][ca])
            out.append(SQUARE[(rb + 1) % N][cb])
        else:
            out.append(SQUARE[ra][cb])
            out.append(SQUARE[rb][ca])
    if len(alnum) % 2:
        out.append(alnum[-1])

    # Put the original spaces / punctuation back at the same positions.
    it = iter(out)
    return "".join(next(it) if ch.isalnum() else ch for ch in ciphertext)


def encrypt(plaintext: str) -> str:
    """Forward Playfair: left for same row, up for same column (verification)."""
    alnum = [ch for ch in plaintext.lower() if ch.isalnum()]
    out = []
    for i in range(0, len(alnum) - 1, 2):
        a, b = alnum[i], alnum[i + 1]
        ra, ca = POS[a]
        rb, cb = POS[b]
        if ra == rb:
            out.append(SQUARE[ra][(ca - 1) % N])
            out.append(SQUARE[rb][(cb - 1) % N])
        elif ca == cb:
            out.append(SQUARE[(ra - 1) % N][ca])
            out.append(SQUARE[(rb - 1) % N][cb])
        else:
            out.append(SQUARE[ra][cb])
            out.append(SQUARE[rb][ca])
    if len(alnum) % 2:
        out.append(alnum[-1])
    return "".join(out)


def main() -> None:
    ciphertext = (HERE / "ciphertext.txt").read_text(encoding="utf-8").strip()
    plaintext = decrypt(ciphertext)

    print("6x6 Playfair square (a-z0-9):")
    for row in SQUARE:
        print("  " + " ".join(row))
    print()
    print("plaintext:")
    print(plaintext)
    print()

    flag = plaintext[plaintext.index("idk{"):]
    print("flag:", flag)

    # Forward check: left/up encryption must reproduce the ciphertext.
    cipher_alnum = "".join(ch for ch in ciphertext.lower() if ch.isalnum())
    plain_alnum = "".join(ch for ch in plaintext.lower() if ch.isalnum())
    assert encrypt(plaintext) == cipher_alnum
    assert len(cipher_alnum) == len(plain_alnum)
    assert all((a.isalnum() == b.isalnum()) for a, b in zip(ciphertext, plaintext))


if __name__ == "__main__":
    main()
