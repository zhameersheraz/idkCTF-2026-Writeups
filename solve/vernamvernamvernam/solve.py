#!/usr/bin/env python3
"""vernamvernamvernam (idktheCTF, crypto 200) - many-time pad.

"I was told the Vernam Cipher is impossible to break. My random number
generator takes too long to generate the key though, so I just reused it."

Three ciphertexts were XORed with the same one-time pad.  XORing any two
ciphertexts cancels the key, leaving the XOR of the two plaintexts; that
leaks the plaintexts and, once enough of them is known, the key itself.

The key slice below (positions 424..487 of the pad) was recovered by
crib-dragging the recovered plaintext:
  P3: "... makes it impossible for you to decrypt this flag: idk{...}"
and by checking the same key against ciphertext1 and ciphertext2, which
decrypt to readable English ("through a mathematical operation, such as
modular addition or ex..." / "... distributing and storing large quantities
of random keys limits its p...").

Run:  python3 solve.py
"""

from pathlib import Path

HERE = Path(__file__).resolve().parent
OFFSET = 424
KEY_SLICE = bytes.fromhex(
    "c8d099aaed084d5761acf8ff2556327fce5bcce3aa4d602a67e0f6cd853ee15e"
    "329bc9140579f25cc6815164fc3d2ba6563297ece7fe8af0c0690ab06e2cb750"
)


def xor(a: bytes, b: bytes) -> bytes:
    return bytes(x ^ y for x, y in zip(a, b))


def main() -> None:
    c1 = (HERE / "ciphertext1.bin").read_bytes()
    c2 = (HERE / "ciphertext2.bin").read_bytes()
    c3 = (HERE / "ciphertext3.bin").read_bytes()

    # Many-time pad: C1 xor C2 = P1 xor P2, so the key cancels.
    x12 = xor(c1, c2)
    print("C1 xor C2 (first 32 bytes):", x12[:32].hex())
    print("C1 xor C2 cancels the shared key; only P1 xor P2 remains.")
    print()

    # Decrypt the flag region of ciphertext 3 with the recovered key slice.
    flag = xor(c3[OFFSET:OFFSET + len(KEY_SLICE)], KEY_SLICE).decode("ascii")
    print("P3 flag region:", flag)
    print()

    # The same key slice must decrypt the other two ciphertexts to English.
    p1 = xor(c1[OFFSET:OFFSET + len(KEY_SLICE)], KEY_SLICE).decode("latin1")
    p2 = xor(c2[OFFSET:OFFSET + len(KEY_SLICE)], KEY_SLICE).decode("latin1")
    print("P1 same region:", p1)
    print("P2 same region:", p2)
    print()
    print("flag:", flag)


if __name__ == "__main__":
    main()
