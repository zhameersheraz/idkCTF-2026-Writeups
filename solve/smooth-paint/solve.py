#!/usr/bin/env python3
"""Smooth_Paint solver (idktheCTF 2026, crypto, 200 pts).

p is 2048 bits, but p - 1 is smooth:

    p - 1 = 2 * q_1 * ... * q_63 * Q

with 63 32-bit primes and one 52-bit prime Q = 3916668333707357.
Pohlig-Hellman splits a = log_g(A) into 64 tiny discrete logs (BSGS with
a 2^16 table for each q_i) and one 52-bit discrete log.  The 52-bit one
needs 2^26 baby steps, so it runs in the embedded C++ Montgomery/BSGS
code with a 2^27-slot (1 GiB) hash table.  Then shared = B^a, the AES key
is SHA-256 of the decimal string of shared, and AES-256-ECB decrypts the
flag.

Usage: python3 solve.py [output.txt]

Needs: a C++ compiler (g++, or `pip install ziglang` for the zig c++
fallback), pycryptodome or cryptography, ~1.2 GB RAM, ~1 GB free disk.
The 52-bit BSGS takes a few minutes.
"""
import hashlib
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

# p - 1 = product of these 65 primes (ECM factorization, see notes.md).
FACTORS = [
    2, 2586746677, 2639131181, 2724153659, 2731629721, 2761332043, 2779594043, 2784146759,
    2787821369, 2788893803, 2857201079, 2859781363, 2876725699, 2931246271, 2992148111,
    3005786177, 3012120493, 3028534403, 3061739567, 3070173923, 3092627987, 3111202301,
    3156153101, 3183856933, 3199423159, 3201806533, 3202155997, 3234799699, 3256751711,
    3286266637, 3286847059, 3287355133, 3325553981, 3349449041, 3396947789, 3403337339,
    3412424009, 3440686201, 3500197999, 3651640063, 3654671639, 3665279003, 3707016977,
    3707165177, 3734154301, 3745936933, 3783051269, 3810513881, 3876207743, 3889562441,
    3903498343, 3962529121, 3966051559, 4020137413, 4138416929, 4149762959, 4183828489,
    4186814861, 4204242173, 4221351517, 4227925811, 4249292303, 4277791501, 4280773439,
    3916668333707357,
]

CPP = r"""
// usage: bsgs baby|giant   (input: in.txt)
#include <cstdio>
#include <cstdint>
#include <cstring>
#include <cstdlib>
#include <vector>
typedef uint64_t u64; typedef unsigned __int128 u128;
const int N = 32;
struct Num { u64 v[N]; };
static Num P; static u64 NINV;

static inline void mul(Num &r, const Num &a, const Num &b) {  // Montgomery CIOS
    u64 t[N + 2] = {0};
    for (int i = 0; i < N; i++) {
        u64 c = 0, bi = b.v[i];
        for (int j = 0; j < N; j++) {
            u128 s = (u128)a.v[j] * bi + t[j] + c; t[j] = (u64)s; c = s >> 64;
        }
        u128 s = (u128)t[N] + c; t[N] = (u64)s; t[N + 1] = s >> 64;
        u64 m = t[0] * NINV;
        s = (u128)m * P.v[0] + t[0]; c = s >> 64;
        for (int j = 1; j < N; j++) {
            s = (u128)m * P.v[j] + t[j] + c; t[j - 1] = (u64)s; c = s >> 64;
        }
        s = (u128)t[N] + c; t[N - 1] = (u64)s; t[N] = t[N + 1] + (u64)(s >> 64);
    }
    Num d; u64 br = 0;
    for (int j = 0; j < N; j++) {
        u128 s = (u128)t[j] - P.v[j] - br; d.v[j] = (u64)s; br = (s >> 64) & 1;
    }
    if (t[N] || !br) r = d; else memcpy(r.v, t, sizeof r.v);
}

const u64 SLOTS = 1ULL << 27, M = 1ULL << 26;
struct Slot { uint32_t tag, idx; };

static Num rd(FILE *f) { Num n; for (int i = 0; i < N; i++) if (fscanf(f, "%llu", (unsigned long long*)&n.v[i]) != 1) exit(1); return n; }

int main(int argc, char **argv) {
    FILE *f = fopen("in.txt", "r");
    P = rd(f); Num one = rd(f), G = rd(f), H = rd(f), STEP = rd(f); fclose(f);
    NINV = 1; for (int i = 0; i < 6; i++) NINV *= 2 - P.v[0] * NINV; NINV = -NINV;
    std::vector<Slot> tab(SLOTS, {0, 0});
    if (!strcmp(argv[1], "baby")) {
        Num x = one;
        for (u64 j = 0; j < M; j++) {
            u64 s = x.v[0] & (SLOTS - 1);
            while (tab[s].idx) s = (s + 1) & (SLOTS - 1);
            tab[s] = {(uint32_t)(x.v[0] >> 32), (uint32_t)(j + 1)};
            mul(x, x, G);
        }
        FILE *o = fopen("tab.bin", "wb"); fwrite(tab.data(), sizeof(Slot), SLOTS, o); fclose(o);
    } else {
        FILE *t = fopen("tab.bin", "rb"); if (fread(tab.data(), sizeof(Slot), SLOTS, t) != SLOTS) return 1; fclose(t);
        Num x = H;
        for (u64 i = 0; i < M; i++) {
            u64 s = x.v[0] & (SLOTS - 1);
            while (tab[s].idx) {
                if (tab[s].tag == (uint32_t)(x.v[0] >> 32))
                    printf("%llu %llu\n", (unsigned long long)i, (unsigned long long)(tab[s].idx - 1)), fflush(stdout), exit(0);
                s = (s + 1) & (SLOTS - 1);
            }
            mul(x, x, STEP);
        }
        return 1;
    }
}
"""


def is_prime(n):
    """Deterministic Miller-Rabin for n < 2^64."""
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in (2, 325, 9375, 28178, 450775, 9780504, 1795265022):
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def bsgs_small(G, H, q, p):
    """Baby-step giant-step in the order-q subgroup; q is 32-bit here."""
    m = math.isqrt(q) + 1
    table = {}
    e = 1
    for j in range(m):
        table.setdefault(e, j)
        e = e * G % p
    step = pow(e, -1, p)  # e = G^m
    gamma = H
    for i in range(m + 1):
        j = table.get(gamma)
        if j is not None:
            return i * m + j
        gamma = gamma * step % p
    raise ValueError("no discrete log in subgroup")


def find_compiler():
    if shutil.which("g++"):
        return ["g++", "-O3", "-march=native"]
    if subprocess.run([sys.executable, "-m", "ziglang", "version"],
                      capture_output=True).returncode == 0:
        return [sys.executable, "-m", "ziglang", "c++", "-O3"]
    raise SystemExit("no C++ compiler found: install g++ or run `pip install ziglang`")


def bsgs_big(G, H, q, p):
    """52-bit BSGS in C++: 2^26 baby steps (1 GiB table) + giant steps."""
    M, R = 1 << 26, 1 << 2048
    assert q < M * M
    words = lambda n: " ".join(str((n >> (64 * i)) & (2**64 - 1)) for i in range(32))
    nums = (p, R % p, G * R % p, H * R % p, pow(G, -M, p) * R % p)
    work = tempfile.mkdtemp(prefix="smooth_paint_bsgs_")
    exe = os.path.join(work, "bsgs.exe" if os.name == "nt" else "bsgs")
    try:
        with open(os.path.join(work, "in.txt"), "w") as f:
            f.write("\n".join(map(words, nums)))
        with open(os.path.join(work, "bsgs.cpp"), "w") as f:
            f.write(CPP)
        compiler = find_compiler()
        subprocess.run(compiler + ["bsgs.cpp", "-o", exe], cwd=work, check=True)
        print("[*] C++ BSGS for the 52-bit factor: 2^26 baby steps, 2^27-slot table (1 GiB)", flush=True)
        t0 = time.time()
        subprocess.run([exe, "baby"], cwd=work, check=True)
        print(f"[+] baby table built in {time.time() - t0:.1f} s", flush=True)
        t0 = time.time()
        out = subprocess.run([exe, "giant"], cwd=work, check=True,
                             capture_output=True, text=True).stdout
        i, j = map(int, out.split())
        print(f"[+] giant steps: i={i} j={j} in {time.time() - t0:.1f} s", flush=True)
        return i * M + j
    finally:
        shutil.rmtree(work, ignore_errors=True)


def aes_ecb_decrypt(key, ct):
    try:
        from Crypto.Cipher import AES
        from Crypto.Util.Padding import unpad
        return unpad(AES.new(key, AES.MODE_ECB).decrypt(ct), 16)
    except ImportError:
        from cryptography.hazmat.primitives import padding
        from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
        d = Cipher(algorithms.AES(key), modes.ECB()).decryptor()
        raw = d.update(ct) + d.finalize()
        u = padding.PKCS7(128).unpadder()
        return u.update(raw) + u.finalize()


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "output.txt")
    data = open(path).read()
    v = {k: int(x) for k, x in re.findall(r"^(\w+) = (\d+)", data, re.M)}
    ct = bytes.fromhex(re.search(r'ciphertext = "(\w+)"', data).group(1))
    p, g, A, B = v["modulus"], v["g"], v["A"], v["B"]

    assert math.prod(FACTORS) == p - 1
    assert all(is_prime(q) for q in FACTORS)
    q_big = max(FACTORS)
    print(f"[*] p is {p.bit_length()} bits; p-1 = 2 * 63 x 32-bit primes * {q_big} (52 bits)", flush=True)

    order = p - 1
    for q in FACTORS:
        while order % q == 0 and pow(g, order // q, p) == 1:
            order //= q
    assert order == p - 1, "g is not a primitive root"
    print("[*] ord(g) = p-1, so Pohlig-Hellman applies to every factor", flush=True)

    residues = []
    t0 = time.time()
    for q in FACTORS:
        if q == q_big:
            continue
        Gq = pow(g, order // q, p)
        Hq = pow(A, order // q, p)
        xq = bsgs_small(Gq, Hq, q, p)
        assert pow(Gq, xq, p) == Hq
        residues.append((q, xq))
    print(f"[+] {len(residues)} small discrete logs (q <= 2^32, BSGS m <= 65536) in {time.time() - t0:.1f} s", flush=True)

    Gq = pow(g, order // q_big, p)
    Hq = pow(A, order // q_big, p)
    x_big = bsgs_big(Gq, Hq, q_big, p)
    assert pow(Gq, x_big, p) == Hq
    print(f"[+] x_52 = {x_big}", flush=True)
    residues.append((q_big, x_big))

    # CRT over the squarefree factors of p - 1
    a, mod = 0, 1
    for q, xq in residues:
        t = ((xq - a) % q) * pow(mod % q, -1, q) % q
        a += mod * t
        mod *= q
    assert mod == p - 1 and 0 <= a < p - 1
    assert pow(g, a, p) == A, "discrete log failed"
    print(f"[+] a = {a}", flush=True)
    print("[+] g^a == A", flush=True)

    shared = pow(B, a, p)
    key = hashlib.sha256(str(shared).encode()).digest()
    print(f"[+] shared = B^a = {shared}", flush=True)
    print(f"[+] key = SHA256(str(shared)) = {key.hex()}", flush=True)
    flag = aes_ecb_decrypt(key, ct)
    print(f"[+] flag ({len(flag)} bytes):", flush=True)
    print(flag.decode())


if __name__ == "__main__":
    main()
