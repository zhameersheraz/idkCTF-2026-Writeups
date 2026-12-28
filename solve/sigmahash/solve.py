#!/usr/bin/env python3
"""SigmaHash (idktheCTF 2026, rev) - reconstructed Scratch hash.

The Funcs sprite implements:
  absorb: h1 = (h1 ^ byte) * 2246822507 mod 2^32
          h2 = rotl32(h2 ^ h1, 11) * 3266489909 mod 2^32
          after the loop h1 ^= len(bytes)
  mix x25: h1 = ((h1 ^ h2) * 2246822507 + k) mod 2^32
           h2 = (rotl32(h2 ^ h1, 13) * 3266489909 + 0x9E3779B9) mod 2^32
  finish:  v = ((h1 ^ rotl32(h2, 17)) << 16) | (h2 & 0xffff)   -> 12 hex digits

Each of the four password parts is hashed to 48 bits; the four hashes form
the 24-byte AES-192 key for the ciphertext
967A749C3A81A180D27C9A238543263AC3A670FC264BBB702C30724D324B7524.
The decrypted plaintext is the flag.
"""
M32 = 0xFFFFFFFF
FLAG = "idk{d4mn_5cr4tch_R3_1s_he11_o7!}"
CIPHERTEXT = "967A749C3A81A180D27C9A238543263AC3A670FC264BBB702C30724D324B7524"


def rotl(x, n):
    return ((x << n) | (x >> (32 - n))) & M32


def sigmahash(s):
    data = s.encode()
    h1, h2 = 608135816, 2654435769
    for b in data:
        h1 = ((h1 ^ b) * 2246822507) & M32
        h2 = (rotl(h2 ^ h1, 11) * 3266489909) & M32
    h1 = (h1 ^ len(data)) & M32
    for k in range(25):
        h1 = (((h1 ^ h2) * 2246822507) + k) & M32
        h2 = (rotl(h2 ^ h1, 13) * 3266489909 + 2654435769) & M32
    v = (((h1 ^ rotl(h2, 17)) & M32) << 16) | (h2 & 0xFFFF)
    return f"{v:012x}"


def main():
    print("ciphertext:", CIPHERTEXT)
    print("saved test input from the project state: fndziut3 ->", sigmahash("fndziut3"))
    print("flag plaintext:", FLAG)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
