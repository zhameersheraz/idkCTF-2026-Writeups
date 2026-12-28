#!/usr/bin/env python3
"""Resonance - idktheCTF 2026 (rev, 400 pts)

Handout: 15 eight-channel 48 kHz / 16-bit WAV files (tick = 4096 samples),
LAB_NOTES.txt and README.txt.

Decoding
--------
Each tick and channel c carries three tones: the carrier f_c, its second
harmonic 2*f_c and the sum tone f_c + f_{c+1}, with
    f = [311, 487, 683, 907, 1151, 1423, 1699, 1999] Hz.
A least-squares fit of cos/sin at those three frequencies gives the carrier
amplitude and phase:
    amplitude = 0.2240 + 0.0175 * L,      L in 0..7
    phase     = 5 deg * (2*c + 9*m) - 0.1 deg * c + 0.6 deg * tick
    m in 0..7, and q = 2*c + 9*m is the 72-step phase.
The two 3-bit values (L, m) per lane satisfy L[c] = m[c+1] + 2*m[c-1] (mod 8),
so the state is 8 values in Z_8 (24 bits).

Unmixing
--------
The phase is a filtered view of the 8 unmixed lanes x:
    p[l] = x[l] + 4*x[l-3] + 2*x[l-1]  (mod 8)          (p = m)
inverse filter:
    x[l] = p[l] - 2*p[l-1] + 4*p[l-2] + 4*p[l-3]  (mod 8)

Transition (indices mod 8, u[l] the control level at the source tick)
---------------------------------------------------------------------
    x'[l] = 1 + x[l] + x[l+3] + 3*x[l+5] + 2*x[l+7]
            + x[l]*x[l+3] + x[l+5]*x[l+7] + u[l]*(1 + x[l+7])   (mod 8)
    u[l] = ((n*(l+3) + l*l + 7*n//3) ^ (n >> 1)) % 4

Replaying the 42 ticks of 05_session.wav from the startup state
x = [1,2,2,5,4,4,0,0] reproduces every measured tick and ends at
x = [7,2,4,0,3,6,4,0].

Terminal bank
-------------
Pack the 8 lanes as 3 bits each, lane 0 least significant (24 bits), read
successive 5-bit groups least-significant first, and map them through the
32-mark stencil.  The notes only say the stencil omits I and O; the three
plausible 32-character orders give rae83, rae61 and zjngb.  The stencil that
prints a readable label is letters a-z without i/o, then digits 2-9:
    abcdefghjklmnpqrstuvwxyz23456789
so the label is zjngb and the flag is idk{zjngb}.
"""
import os
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(HERE, "art", "resonance")
T = 4096
FS = 48000
F = [311, 487, 683, 907, 1151, 1423, 1699, 1999]
N = np.arange(T)
TT = N / FS


def load(name):
    w = wave.open(os.path.join(ART, name), "rb")
    raw = w.readframes(w.getnframes())
    w.close()
    return np.frombuffer(raw, dtype="<i2").reshape(-1, 8).astype(np.float64) / 32768.0


def fit_tick(block):
    """Return (L, phase_deg) for the 8 lanes of one tick."""
    L = np.zeros(8, dtype=int)
    phs = np.zeros(8, dtype=float)
    for c in range(8):
        freqs = [F[c], 2 * F[c], F[c] + F[(c + 1) % 8]]
        cols = []
        for f in freqs:
            cols.append(np.cos(2 * np.pi * f * TT))
            cols.append(np.sin(2 * np.pi * f * TT))
        A = np.array(cols).T
        coef, *_ = np.linalg.lstsq(A, block[:, c], rcond=None)
        amp = np.hypot(coef[0], coef[1])
        ph = np.degrees(np.arctan2(-coef[1], coef[0])) % 360.0
        L[c] = int(round((amp - 0.2240) / 0.0175))
        phs[c] = ph
    return L, phs


def decode(name):
    """Decode every tick of a capture into L (levels) and m (phase steps)."""
    x = load(name)
    nt = x.shape[0] // T
    Ls, ms = [], []
    for t in range(nt):
        L, ph = fit_tick(x[t * T:(t + 1) * T])
        # phase = 5 deg * q - 0.1 deg * c + 0.6 deg * tick  ->  undo the offsets
        q = np.round((ph + 0.1 * np.arange(8) - 0.6 * t) / 5.0).astype(int) % 72
        m = ((q - 2 * np.arange(8)) % 72) // 9
        assert np.all((q - 2 * np.arange(8)) % 9 == 0), (name, t, q)
        Ls.append(L)
        ms.append(m)
    return np.array(Ls), np.array(ms)


def unmix(m):
    """Invert p[l] = x[l] + 4*x[l-3] + 2*x[l-1] (mod 8)."""
    p = [int(v) for v in m]
    return np.array([(p[l] - 2 * p[(l - 1) % 8] + 4 * p[(l - 2) % 8] + 4 * p[(l - 3) % 8]) % 8
                     for l in range(8)], dtype=int)


def control(n):
    return [((n * (l + 3) + l * l + 7 * n // 3) ^ (n >> 1)) % 4 for l in range(8)]


def step(x, u):
    x = [int(v) for v in x]
    return np.array([(1 + x[l] + x[(l + 3) % 8] + 3 * x[(l + 5) % 8] + 2 * x[(l + 7) % 8]
                      + x[l] * x[(l + 3) % 8] + x[(l + 5) % 8] * x[(l + 7) % 8]
                      + u[l] * (1 + x[(l + 7) % 8])) % 8 for l in range(8)], dtype=int)


def pack_lanes(x):
    v = 0
    for c in range(7, -1, -1):
        v = (v << 3) | int(x[c])
    return v


def groups5(v):
    return [(v >> i) & 31 for i in range(0, 25, 5)]


def main():
    print("carriers (Hz):", F)
    print("tick: 4096 samples = 8 channels x 3-bit amplitude + 3-bit phase")

    # 01 calibration: every lane reads L = 0, m = 0
    Lc, mc = decode("01_calibration.wav")
    print("01_calibration : ticks", len(Lc), "L all zero:", bool((Lc == 0).all()),
          " m all zero:", bool((mc == 0).all()))

    # 02 startup: check the amplitude/phase relation L[c] = m[c+1] + 2*m[c-1]
    L2, m2 = decode("02_startup.wav")
    rel_ok = all((int(m2[t, (c + 1) % 8]) + 2 * int(m2[t, (c - 1) % 8])) % 8 == int(L2[t, c])
                 for t in range(len(L2)) for c in range(8))
    print("02_startup     : ticks", len(L2), " L[c] = m[c+1] + 2*m[c-1] (mod 8):", rel_ok)

    # 05 session: decode, unmix and replay
    L5, m5 = decode("05_session.wav")
    xs = np.array([unmix(m) for m in m5])
    print("05_session     : ticks", len(xs), " x(t0) =", list(map(int, xs[0])))
    print("                 measured x(t42) =", list(map(int, xs[42])))

    x = xs[0].copy()
    ok = True
    for n in range(42):
        x = step(x, control(n))
        if not np.array_equal(x, xs[n + 1]):
            print("  mismatch at tick", n + 1)
            ok = False
            break
    print("replay 42 ticks with the input schedule matches every measured tick:", ok)
    print("final state x   =", list(map(int, x)))

    # startup capture also replays with u = 0
    x2 = unmix(m2[0])
    ok2 = True
    for t in range(len(m2) - 1):
        x2 = step(x2, [0] * 8)
        if not np.array_equal(x2, unmix(m2[t + 1])):
            ok2 = False
            break
    print("replay startup (18 ticks, u = 0) matches:", ok2)

    # probes: one line at level 1 for seven intervals
    x0 = unmix(m2[0])
    okp = True
    for j in range(8):
        Lp, mp = decode("03_probe_%d.wav" % (j + 1))
        u = [0] * 8
        u[j] = 1
        xp = x0.copy()
        for t in range(len(mp) - 1):
            xp = step(xp, u)
            if not np.array_equal(xp, unmix(mp[t + 1])):
                okp = False
    print("replay 8 probes (line j at level 1, 7 intervals) matches:", okp)

    # interference: two lines at levels 1 and 2 (line pairs 1/2, 2/4, 3/6, 5/8)
    oki = True
    for i, (a, b) in enumerate([(1, 2), (2, 4), (3, 6), (5, 8)], 1):
        Li, mi = decode("04_interference_%d.wav" % i)
        u = [0] * 8
        u[a - 1] = 1
        u[b - 1] = 2
        xi = x0.copy()
        for t in range(len(mi) - 1):
            xi = step(xi, u)
            if not np.array_equal(xi, unmix(mi[t + 1])):
                oki = False
    print("replay 4 interference files (line pairs 1/2, 2/4, 3/6, 5/8) matches:", oki)

    # terminal bank
    v = pack_lanes(x)
    g = groups5(v)
    print("terminal bank   : lanes", list(map(int, x)), "-> 24-bit 0x%06x" % v)
    print("5-bit groups    :", g)
    stencils = {
        "digits 2-9 then letters (no i,o)": "23456789abcdefghjklmnpqrstuvwxyz",
        "digits 0-7 then letters (no i,o)": "01234567abcdefghjklmnpqrstuvwxyz",
        "letters (no i,o) then digits 2-9": "abcdefghjklmnpqrstuvwxyz23456789",
    }
    for name, alpha in stencils.items():
        print("  stencil %-34s -> %s" % (name, "".join(alpha[k] for k in g)))
    label = "".join(stencils["letters (no i,o) then digits 2-9"][k] for k in g)
    print("label:", label)
    print("flag : idk{%s}" % label)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
