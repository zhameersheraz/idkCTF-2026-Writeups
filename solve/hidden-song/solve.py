#!/usr/bin/env python3
"""Hidden Song (idktheCTF, crypto 400) - truncated MT19937 state recovery.

enc.py adds FFT-domain noise to original.wav.  The noise bytes come from
Python's random.Random(SEED) (Mersenne Twister), 4094 getrandbits(8) calls per
4096-sample frame.  The first four frames are zeros, so their noise is visible
directly: FFT(frame0) / 1000 recovers the first 4094 top bytes of the MT output
stream (real[0], imag[0], real[1], imag[1], ... because enc.py slices
k[0::2] and k[1::2]).

Top-byte outputs are linear over GF(2) in the 624-word MT state.  Four blocks
(2496 bytes) give rank 19945, leaving a 23-dimensional nullspace.  The nullspace
only changes P[0], P[1], P[227] and P[228] of the pre-twist seeded state P.
Python's init_by_array repeats the same 8 key words every 8 steps; checking the
key consistency at steps 227 and 228 selects a unique nullspace candidate.
Untwisting and inverting init_by_array recovers the 256-bit SEED.

With the seed, regenerate all noise bytes, subtract them from enc.wav and save
the recovered original audio.  Shazam identifies the recovered track as
"I Just Wanna Run" by The Downtown Fiction, and a faint voice over the music
speaks the 22-character message 200710islandmanremains, which is the second
half of the flag.  The SEED is the cryptographic key, not the flag message.

Requires numpy (pip install numpy).

Run:  python3 solve.py
"""

import random
import struct
import wave
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
WAV_IN = HERE / "enc.wav"
WAV_OUT = HERE / "recovered.wav"
WAV_PCM = HERE / "recovered_pcm16.wav"

N = 624
M = 397
MATRIX_A = 0x9908B0DF
MASK32 = 0xFFFFFFFF
MASK64 = 0xFFFFFFFFFFFFFFFF
SR = 44100
FRAME = 4096
NOISE_PER_FRAME = 2 * (FRAME // 2 - 1)  # 4094
SONG_NAME = "i_just_wanna_run"  # Shazam: "I Just Wanna Run (EP Version)" - The Downtown Fiction
# Faint spoken message over the recovered track, heard as 22 characters:
# 2 0 0 7 1 0 I S L A N D M A N R E M A I N S.
SPOKEN_MESSAGE = "200710islandmanremains"


def read_wav_float32(path):
    b = path.read_bytes()
    assert b[:4] == b"RIFF" and b[8:12] == b"WAVE"
    pos = 12
    fmt = None
    data = None
    while pos + 8 <= len(b):
        cid = b[pos:pos + 4]
        size = struct.unpack_from("<I", b, pos + 4)[0]
        body = b[pos + 8:pos + 8 + size]
        if cid == b"fmt ":
            fmt = struct.unpack_from("<HHIIHH", body, 0)
        elif cid == b"data":
            data = np.frombuffer(body, dtype="<f4").copy()
        pos += 8 + size + (size & 1)
    return fmt, data


def write_wav_float32(path, sr, samples):
    raw = np.asarray(samples, dtype="<f4").tobytes()
    fmt = struct.pack("<HHIIHH", 3, 1, sr, sr * 4, 4, 32)
    fact = struct.pack("<I", len(samples))
    chunks = b"fmt " + struct.pack("<I", len(fmt)) + fmt
    chunks += b"fact" + struct.pack("<I", len(fact)) + fact
    chunks += b"data" + struct.pack("<I", len(raw)) + raw
    path.write_bytes(b"RIFF" + struct.pack("<I", 4 + len(chunks)) + b"WAVE" + chunks)


def write_wav_pcm16(path, sr, samples):
    peak = float(np.abs(samples).max()) or 1.0
    pcm = np.clip(np.rint(samples / peak * 0.95 * 32767), -32768, 32767).astype("<i2")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.tobytes())


def twist_num(st):
    out = list(st)
    for i in range(N):
        y = (out[i] & 0x80000000) | (out[(i + 1) % N] & 0x7FFFFFFF)
        v = out[(i + M) % N] ^ (y >> 1)
        if y & 1:
            v ^= MATRIX_A
        out[i] = v & MASK32
    return out


def temper_num(y):
    y ^= y >> 11
    y ^= (y << 7) & 0x9D2C5680
    y ^= (y << 15) & 0xEFC60000
    y ^= y >> 18
    return y & MASK32


def init_masks():
    return [[1 << (w * 32 + b) for b in range(32)] for w in range(N)]


def twist_masks(st):
    out = list(st)
    for i in range(N):
        nxt = out[(i + 1) % N]
        cur = out[i]
        far = out[(i + M) % N]
        y0 = nxt[0]
        bits = []
        for b in range(32):
            v = far[b]
            if b < 30:
                v ^= nxt[b + 1]
            elif b == 30:
                v ^= cur[31]
            if (MATRIX_A >> b) & 1:
                v ^= y0
            bits.append(v)
        out[i] = bits
    return out


def temper_masks(bits):
    b = list(bits)
    b = [b[j] ^ (b[j + 11] if j + 11 < 32 else 0) for j in range(32)]
    mask = 0x9D2C5680
    b = [b[j] ^ (b[j - 7] if j >= 7 and ((mask >> j) & 1) else 0) for j in range(32)]
    mask = 0xEFC60000
    b = [b[j] ^ (b[j - 15] if j >= 15 and ((mask >> j) & 1) else 0) for j in range(32)]
    b = [b[j] ^ (b[j + 18] if j + 18 < 32 else 0) for j in range(32)]
    return b


def untwist(S):
    old = [0] * N
    i = N - 1
    far = int(S[(i + M) % N])
    T = int(S[i]) ^ far
    y_lsb = (T >> 31) & 1
    y = (((T ^ (MATRIX_A if y_lsb else 0)) << 1) & MASK32) | y_lsb
    old[i] = y & 0x80000000
    for i in range(N - 2, -1, -1):
        far = int(S[(i + M) % N]) if i >= N - M else old[(i + M) % N]
        T = int(S[i]) ^ far
        y_lsb = (T >> 31) & 1
        y = (((T ^ (MATRIX_A if y_lsb else 0)) << 1) & MASK32) | y_lsb
        old[i] = y & 0x80000000
        old[i + 1] |= y & 0x7FFFFFFF
    return old


def recover_state_space(known):
    n_blocks = (len(known) + N - 1) // N
    st = init_masks()
    blocks = [st]
    for _ in range(n_blocks - 1):
        blocks.append(twist_masks(blocks[-1]))
    basis = {}
    rank = 0
    eq = 0
    for blk in blocks:
        for word in blk:
            if eq >= len(known):
                break
            t = temper_masks(word)
            v = known[eq]
            eq += 1
            for k in range(8):
                row = (t[24 + k] << 1) | ((v >> k) & 1)
                while row:
                    p = row.bit_length() - 1
                    if p == 0:
                        raise ValueError("inconsistent MT equations")
                    old = basis.get(p)
                    if old is None:
                        basis[p] = row
                        rank += 1
                        break
                    row ^= old
        if eq >= len(known):
            break
    total_bits = N * 32
    free_cols = [b for b in range(total_bits) if (b + 1) not in basis]

    def solve_with_free(free_mask):
        sol = free_mask
        for p in range(1, total_bits + 1):
            row = basis.get(p)
            if row is None:
                continue
            rhs = row & 1
            parity = ((row >> 1) & sol).bit_count() & 1
            if rhs ^ parity:
                sol |= 1 << (p - 1)
        return sol

    def state_from_sol(sol):
        return [(sol >> (w * 32)) & MASK32 for w in range(N)]

    sol0 = solve_with_free(0)
    S0 = state_from_sol(sol0)
    null_vecs = [state_from_sol(solve_with_free(1 << f) ^ sol0) for f in free_cols]
    return S0, null_vecs, rank


def f1(x):
    return ((x ^ (x >> 30)) * 1664525) & MASK32


def f2(x):
    return ((x ^ (x >> 30)) * 1566083941) & MASK32


def f1_arr(x):
    y = x.astype(np.uint64)
    return (((y ^ (y >> 30)) * np.uint64(1664525)) & np.uint64(MASK32)).astype(np.uint32)


def f2_arr(x):
    y = x.astype(np.uint64)
    return (((y ^ (y >> 30)) * np.uint64(1566083941)) & np.uint64(MASK32)).astype(np.uint32)


def init_genrand_state():
    B = [0] * N
    B[0] = 19650218
    for i in range(1, N):
        B[i] = (1812433253 * (B[i - 1] ^ (B[i - 1] >> 30)) + i) & MASK32
    return B


def invert_seed(P):
    B = init_genrand_state()
    Q = [0] * N
    for i in range(3, N):
        Q[i] = ((P[i] + i) & MASK32) ^ f2(P[i - 1])
    key = [None] * 8
    for s in range(4, N):
        j = (s - 1) % 8
        val = (Q[s] - (B[s] ^ f1(Q[s - 1])) - j) & MASK32
        if key[j] is None:
            key[j] = val
        elif key[j] != val:
            return None
    if any(k is None for k in key):
        return None
    return sum(k << (32 * i) for i, k in enumerate(key))


def find_seed(S0, null_vecs):
    P0 = untwist(S0)
    deltas = np.array([[untwist(v)[227], untwist(v)[228]] for v in null_vecs], dtype=np.uint32)
    low_bits = 11
    high_bits = len(null_vecs) - low_bits
    low_table = np.zeros((1 << low_bits, 2), dtype=np.uint32)
    for mask in range(1, 1 << low_bits):
        lsb = mask & -mask
        low_table[mask] = low_table[mask ^ lsb] ^ deltas[lsb.bit_length() - 1]
    high_table = np.zeros((1 << high_bits, 2), dtype=np.uint32)
    for mask in range(1, 1 << high_bits):
        lsb = mask & -mask
        high_table[mask] = high_table[mask ^ lsb] ^ deltas[low_bits + lsb.bit_length() - 1]

    B = init_genrand_state()
    p0 = np.array([P0[227], P0[228]], dtype=np.uint32)
    q226 = ((P0[226] + 226) & MASK32) ^ f2(P0[225])
    q234 = ((P0[234] + 234) & MASK32) ^ f2(P0[233])
    q235 = ((P0[235] + 235) & MASK32) ^ f2(P0[234])
    q236 = ((P0[236] + 236) & MASK32) ^ f2(P0[235])
    j227, j228 = (227 - 1) % 8, (228 - 1) % 8
    key235 = (q235 - (B[235] ^ f1(q234)) - j227) & MASK32
    key236 = (q236 - (B[236] ^ f1(q235)) - j228) & MASK32
    base227 = np.uint64((B[227] ^ f1(q226)) + j227)
    base228 = np.uint64(B[228])

    survivors = []
    chunk = 256
    for h0 in range(0, 1 << high_bits, chunk):
        h1 = min(1 << high_bits, h0 + chunk)
        Pv = p0[None, None, :] ^ low_table[None, :, :] ^ high_table[h0:h1, None, :]
        P227, P228 = Pv[:, :, 0], Pv[:, :, 1]
        Q227 = (((P227.astype(np.uint64) + 227) & np.uint64(MASK32))
                ^ f2_arr(np.full_like(P227, P0[226])).astype(np.uint64))
        Q228 = (((P228.astype(np.uint64) + 228) & np.uint64(MASK32))
                ^ f2_arr(P227).astype(np.uint64))
        key227 = (Q227 - base227) & np.uint64(MASK32)
        key228 = ((Q228 - (f1_arr(Q227.astype(np.uint32)).astype(np.uint64) ^ base228)
                  - np.uint64(j228)) & np.uint64(MASK32))
        mask = (key227 == key235) & (key228 == key236)
        hi, lo = np.where(mask)
        for a, b in zip(hi, lo):
            survivors.append((h0 + int(a), int(b)))
    if len(survivors) != 1:
        raise ValueError(f"expected one seed candidate, got {len(survivors)}")
    hi, lo = survivors[0]
    bits = (hi << low_bits) | lo
    S = list(S0)
    for i, v in enumerate(null_vecs):
        if (bits >> i) & 1:
            S = [a ^ b for a, b in zip(S, v)]
    seed = invert_seed(untwist(S))
    if seed is None:
        raise ValueError("seed inversion failed")
    return seed, survivors[0]


def main():
    fmt, data = read_wav_float32(WAV_IN)
    sr = fmt[2]
    frames = data.reshape(-1, FRAME)

    # Frames 0..3 are pure noise. Recover the interleaved top bytes.
    silent = []
    for frame in frames[:4]:
        X = np.fft.rfft(frame.astype(np.float64))
        rb = np.rint(np.real(X[1:-1]) / 1000.0 * 128 + 128).astype(int)
        ib = np.rint(np.imag(X[1:-1]) / 1000.0 * 128 + 128).astype(int)
        for a, b in zip(rb, ib):
            silent.extend([int(a), int(b)])

    known = silent[:4 * N]  # 4 blocks = 2496 bytes
    S0, null_vecs, rank = recover_state_space(known)
    print(f"MT state rank {rank}, nullity {len(null_vecs)}")
    seed, cand = find_seed(S0, null_vecs)
    print(f"unique nullspace candidate: hi={cand[0]}, lo={cand[1]}")

    rng = random.Random(seed)
    check = [rng.getrandbits(8) for _ in range(len(silent))]
    if check != silent:
        raise ValueError("seed does not reproduce the silent-frame noise")
    print("SEED hex:", format(seed, "064x"))
    print(f"verified against {len(silent)} silent-frame noise bytes")

    rng = random.Random(seed)
    all_bytes = np.array([rng.getrandbits(8) for _ in range(frames.shape[0] * NOISE_PER_FRAME)],
                         dtype=np.float64)
    out_frames = np.empty_like(frames, dtype=np.float64)
    for i, frame in enumerate(frames):
        X = np.fft.rfft(frame.astype(np.float64))
        kb = all_bytes[i * NOISE_PER_FRAME:(i + 1) * NOISE_PER_FRAME]
        k = (kb - 128.0) / 128.0
        X[1:-1] -= 1000.0 * (k[0::2] + 1j * k[1::2])
        out_frames[i] = np.fft.irfft(X, n=FRAME)
    recovered = out_frames.reshape(-1)
    write_wav_float32(WAV_OUT, sr, recovered)
    write_wav_pcm16(WAV_PCM, sr, recovered)
    print(f"recovered audio saved to {WAV_OUT.name} (rms {np.sqrt((recovered ** 2).mean()):.3f})")
    print("Shazam: I Just Wanna Run (EP Version) - The Downtown Fiction")
    print("faint spoken message:", SPOKEN_MESSAGE)
    print("flag:", f"idk{{{SONG_NAME}_{SPOKEN_MESSAGE}}}")


if __name__ == "__main__":
    main()
