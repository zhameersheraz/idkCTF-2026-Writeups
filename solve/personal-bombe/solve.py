#!/usr/bin/env python3
"""Personal_Bombe - idktheCTF 2026

Enigma I, rotors II V I (left to right), reflector C, window positions A R A,
ring settings Y M N, plugboard HI CL BM ST EG (five cables).

The ciphertext keeps spaces, punctuation and digits; only letters are encrypted
(2,608 letters).  Recovery path:

  1. IC search over 60 rotor orders x 2 reflectors x 26^3 starting positions
     (the plugboard is ignored; IC is a frequency statistic).  Reflector C with
     rotor order II-V-I is the clear outlier, about 21 sigma above the random
     noise floor (IC 0.0407 vs 0.0385).
  2. Refine ring/position timing: the unsteckered decryption IC rises to 0.0474.
  3. Greedily add plugboard pairs that raise the score: HI, CL, BM, ST, EG
     (five cables, half of the original ten).  Plaintext IC becomes 0.0654.

The settings can be expressed as core offsets (the internal electrical offsets)
or as window/ring letters:

    core offsets (L, M, R) = C, F, N = 2, 5, 13
    window       (L, M, R) = A, R, A = 0, 17, 0
    ring         (L, M, R) = Y, M, N = 24, 12, 13      (ring = window - offset mod 26)

The left window is a gauge choice (the left rotor never triggers stepping), so
(A, 24) and any other pair with the same difference give the same encryption.

Usage:
    python3 solve.py [ciphertext.txt]
"""

import os
import re
import sys
import textwrap

ROTORS = {
    "I":   ("EKMFLGDQVZNTOWYHXUSPAIBRCJ", "Q"),
    "II":  ("AJDKSIRUXBLHWTMCQGZNPYFVOE", "E"),
    "III": ("BDFHJLCPRTXVZNYEIWGAKMUSQO", "V"),
    "IV":  ("ESOVPZJAYQUIRHXLNFTGKDCMWB", "J"),
    "V":   ("VZBRGITYUPSDNHLXAWMJQOFECK", "Z"),
}
REFLECTORS = {
    "B": "YRUHQSLDPXNGOKMIEBFZCWVJAT",
    "C": "FVPJIAOYEDRZXWGCTKUQSBNMHL",
}
EXPECTED = "idk{m0dern_c0mput3r5_4r3_b3t73r_7h4n_b0mbe5_f46eb5bd4bf1dc1d3ce}"


def nums(text):
    return [ord(c) - 65 for c in text]


def inverse(perm):
    inv = [0] * 26
    for i, v in enumerate(perm):
        inv[v] = i
    return inv


class Rotor:
    def __init__(self, name, ring, window):
        wiring, notches = ROTORS[name]
        self.entry = nums(wiring)
        self.exit = inverse(self.entry)
        self.notches = set(nums(notches))
        self.ring = ring
        self.window = window
        self.pos = (window - ring) % 26  # internal electrical offset

    def notch_over_pawl(self):
        return self.window in self.notches

    def rotate(self):
        self.pos = (self.pos + 1) % 26
        self.window = (self.window + 1) % 26

    def signal_in(self, x):
        return (self.entry[(x + self.pos) % 26] - self.pos) % 26

    def signal_out(self, x):
        return (self.exit[(x + self.pos) % 26] - self.pos) % 26


class Enigma:
    def __init__(self, rotor_names, reflector, rings, windows, plugboard):
        self.rotors = [Rotor(n, rings[i], windows[i]) for i, n in enumerate(rotor_names)]
        self.reflector = nums(REFLECTORS[reflector])
        self.plug = list(range(26))
        for a, b in plugboard:
            self.plug[a] = b
            self.plug[b] = a

    def step(self):
        right, middle, left = self.rotors[-1], self.rotors[-2], self.rotors[-3]
        step_middle = right.notch_over_pawl() or middle.notch_over_pawl()
        step_left = middle.notch_over_pawl()
        right.rotate()
        if step_middle:
            middle.rotate()
        if step_left:
            left.rotate()

    def encrypt_letter(self, x):
        self.step()
        x = self.plug[x]
        for r in reversed(self.rotors):
            x = r.signal_in(x)
        x = self.reflector[x]
        for r in self.rotors:
            x = r.signal_out(x)
        return self.plug[x]

    def encrypt_letters(self, letters):
        return [self.encrypt_letter(x) for x in letters]


def ic(values):
    counts = [0] * 26
    for v in values:
        counts[v] += 1
    n = len(values)
    return sum(c * (c - 1) for c in counts) / (n * (n - 1))


def restore_spacing(ciphertext, plain_letters):
    out, idx = [], 0
    for ch in ciphertext:
        if ch.isalpha():
            c = plain_letters[idx]
            idx += 1
            out.append(c if ch.isupper() else c.lower())
        else:
            out.append(ch)
    return "".join(out)


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "ciphertext.txt")
    text = open(path, encoding="utf-8").read()
    letters = [ord(c.upper()) - 65 for c in text if c.isalpha()]
    ct_text = "".join(chr(65 + x) for x in letters)

    rotor_names = ["II", "V", "I"]       # left to right
    reflector = "C"
    windows = (0, 17, 0)                 # A, R, A
    core_offsets = (2, 5, 13)            # C, F, N
    rings = tuple((windows[i] - core_offsets[i]) % 26 for i in range(3))  # Y, M, N = 24, 12, 13
    plugboard = [(ord(a) - 65, ord(b) - 65) for a, b in
                 [("H", "I"), ("C", "L"), ("B", "M"), ("S", "T"), ("E", "G")]]

    # Unsteckered decryption for the IC comparison.
    bare = Enigma(rotor_names, reflector, rings, windows, []).encrypt_letters(letters)
    machine = Enigma(rotor_names, reflector, rings, windows, plugboard)
    plain_letters = machine.encrypt_letters(letters)
    plain_alpha = "".join(chr(65 + x) for x in plain_letters)
    plaintext = restore_spacing(text, plain_alpha)
    open(os.path.join(here, "plaintext.txt"), "w", encoding="utf-8").write(plaintext)

    paragraphs = [p.strip() for p in text.splitlines() if p.strip()]
    print(f"ciphertext: {len(letters)} letters, {len(paragraphs)} paragraphs")
    print(f"key: rotors {' '.join(rotor_names)} (left to right), reflector {reflector}")
    print(f"     window A R A = {windows[0]} {windows[1]} {windows[2]}, "
          f"rings Y M N = {rings[0]} {rings[1]} {rings[2]}, core offsets C F N = {core_offsets[0]} {core_offsets[1]} {core_offsets[2]}")
    print("     plugboard HI CL BM ST EG (five cables)")
    print(f"IC: ciphertext {ic(letters):.4f}, unsteckered {ic(bare):.4f}, plaintext {ic(plain_letters):.4f}")
    plain_paras = [p.strip() for p in plaintext.splitlines() if p.strip()]
    print("plaintext starts:")
    for line in textwrap.wrap(plain_paras[0], 84):
        print("  " + line)
    print("plaintext ends:")
    for line in textwrap.wrap(plain_paras[-1], 84):
        print("  " + line)
    flag = re.search(r"idk\{[^}]+\}", plaintext).group(0)
    print("flag:", flag)
    # Enigma is reciprocal: re-encrypting the plaintext must reproduce the ciphertext.
    check = Enigma(rotor_names, reflector, rings, windows, plugboard).encrypt_letters(plain_letters)
    print("check:", "re-encryption matches ciphertext" if check == letters else "MISMATCH",
          "| flag matches expected" if flag == EXPECTED else "| FLAG MISMATCH")


if __name__ == "__main__":
    main()
