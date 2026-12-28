#!/usr/bin/env python3
"""ADFGX_V2 (idktheCTF, crypto 200) - ADFGVX: 6x6 Polybius square + columnar transposition.

"We got an update in a record breaking 3 months! Unfortunately, it got broken
in another record breaking 26 hours."

ADFGX (March 1918) was updated three months later with the letter V, giving
ADFGVX: a 6x6 Polybius square over a-z and 0-9, whose cells are addressed by
pairs of the six symbols a, d, f, g, v, x.  Every plaintext character becomes
two symbols (row, column); the resulting 3018-symbol stream is then written
in rows of 23 and the 23 columns are read off in keyword order.

Spaces and punctuation are kept in place, so the ciphertext shows the original
word lengths.  The alphanumeric stream has 3018 symbols (1509 pairs), which is
23 * 131 + 5: columns 0..4 are 132 symbols long and columns 5..22 are 131.

Recovered square (rows and columns labelled a d f g v x):

        a d f g v x
    a   i d o n t k
    d   w h c a l p
    f   b e u s f g
    g   j m q r v x
    v   y z 9 8 7 6
    x   5 4 3 2 1 0

Recovered column order (rank -> column index of the 23-column grid):

    0, 13, 4, 16, 22, 11, 14, 3, 12, 6, 15, 7, 5, 8, 19, 21, 2, 18, 1, 20, 9, 10, 17

The order was recovered by solving the column permutation against the known
plaintext with a SAT model (see work/adfgx-v2/scr/sat_col.py).  The square
starts with the keyword "idontknow" followed by the remaining characters.

Run:  python3 solve.py
"""

from pathlib import Path

HERE = Path(__file__).resolve().parent

SYMBOLS = "adfgvx"
SQUARE = [
    "idontk",
    "whcalp",
    "beusfg",
    "jmqrvx",
    "yz9876",
    "543210",
]
K = 23
COLUMN_ORDER = [0, 13, 4, 16, 22, 11, 14, 3, 12, 6, 15, 7, 5, 8, 19, 21, 2, 18, 1, 20, 9, 10, 17]

POS = {SQUARE[r][c]: (r, c) for r in range(6) for c in range(6)}


def column_lengths(n: int) -> list:
    """Column lengths when n symbols are written in rows of K (first n % K columns are long)."""
    q, r = divmod(n, K)
    return [q + (1 if c < r else 0) for c in range(K)]


def decrypt(ciphertext: str) -> str:
    """Undo the columnar transposition, then read the pairs through the 6x6 square."""
    stream = [ch for ch in ciphertext.lower() if ch in SYMBOLS]
    n = len(stream)
    lens = column_lengths(n)

    # Cut the ciphertext into the 23 columns, in keyword order.
    columns = [None] * K
    pos = 0
    for c in COLUMN_ORDER:
        columns[c] = stream[pos:pos + lens[c]]
        pos += lens[c]

    # Rebuild the fractionated stream: rows of K, left to right.
    s = [None] * n
    for c in range(K):
        for row, ch in enumerate(columns[c]):
            s[row * K + c] = ch

    out = []
    for i in range(0, n, 2):
        r = SYMBOLS.index(s[i])
        col = SYMBOLS.index(s[i + 1])
        out.append(SQUARE[r][col])

    # Put the original spaces and punctuation back: every plaintext character
    # replaced one pair of ciphertext symbols inside the same word.
    it = iter(out)
    res = []
    i = 0
    while i < len(ciphertext):
        if ciphertext[i].lower() in SYMBOLS:
            res.append(next(it))
            i += 2
        else:
            res.append(ciphertext[i])
            i += 1
    return "".join(res)


def encrypt(plaintext: str) -> str:
    """Forward check: fractionate with the square, write rows of K, read columns in key order."""
    stream = []
    for ch in plaintext.lower():
        if ch in POS:
            r, c = POS[ch]
            stream.append(SYMBOLS[r])
            stream.append(SYMBOLS[c])
    n = len(stream)
    columns = [stream[c::K] for c in range(K)]
    return "".join("".join(columns[c]) for c in COLUMN_ORDER)


def main() -> None:
    ciphertext = (HERE / "ciphertext.txt").read_text(encoding="utf-8").strip()
    plaintext = decrypt(ciphertext)

    print("6x6 ADFGVX square (a-z, 0-9):")
    print("    " + " ".join(SYMBOLS))
    for i, row in enumerate(SQUARE):
        print(f"  {SYMBOLS[i]} " + " ".join(row))
    print()
    print("plaintext:")
    print(plaintext)
    print()

    flag = plaintext[plaintext.rindex("idk{"):]
    print("flag:", flag)

    # Forward check: fractionation + columnar transposition must reproduce the ciphertext.
    cipher_stream = "".join(ch for ch in ciphertext.lower() if ch in SYMBOLS)
    assert encrypt(plaintext) == cipher_stream, "re-encryption does not match the ciphertext"
    assert len(cipher_stream) == 3018


if __name__ == "__main__":
    main()
