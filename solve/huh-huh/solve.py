#!/usr/bin/env python3
"""Huh? Huh! (idktheCTF 2026, misc/forensics) - solver.

Hrmm.mp3 is 35 Minecraft sound clips joined by 0.1 s of digital silence.
This script:
  1. decodes the MP3 to mono 44.1 kHz PCM (ffmpeg),
  2. finds the 34 silent gaps and cuts the audio into 35 segments,
  3. identifies every segment against the 35 reference sounds in refs/
     (the same files from the Minecraft 26.4.1 asset index) by normalized
     waveform cross-correlation,
  4. treats the 35 sounds as a monoalphabetic cryptogram (19 distinct
     sound sources -> 19 distinct characters) and prints the plaintext.

The substitution key is the solved cryptogram: each sound source stands
for one character of the flag.  It is also the author's table: the 19
distinct sources in alphabetical order paired with the 19 distinct flag
characters in `a-z _ { }` order.

Usage: python3 solve.py
"""

import json
import os
import subprocess
import sys
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
MP3 = os.path.join(HERE, "Hrmm.mp3")
REFS = os.path.join(HERE, "refs")
SR = 44100

# Solved cryptogram: sound source -> flag character.
KEY = {
    "cow": "i", "bee": "d", "dolphin": "k", "illusioner": "{",
    "drowned": "m", "ender_dragon": "n", "blaze": "e", "bat": "c",
    "fox": "r", "allay": "a", "camel": "f", "generic": "t",
    "husk": "_", "frog": "s", "chicken": "h", "enderman": "o",
    "ghast": "u", "cat": "g", "iron_golem": "}",
}


def decode(path):
    """Decode any audio file to mono 44.1 kHz float64 with ffmpeg."""
    p = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR),
         "-f", "s16le", "-"],
        capture_output=True, check=True,
    )
    return np.frombuffer(p.stdout, dtype="<i2").astype(np.float64) / 32768.0


def find_segments(x, thr=1e-5, win=44, min_run_ms=30):
    """Cut x at silent runs (RMS < thr in 1 ms windows, >= min_run_ms long)."""
    m = len(x) // win
    env = np.sqrt((x[: m * win].reshape(m, win) ** 2).mean(axis=1))
    quiet = env < thr
    gaps, i = [], 0
    while i < m:
        if quiet[i]:
            j = i
            while j < m and quiet[j]:
                j += 1
            if (j - i) * win * 1000 // SR >= min_run_ms:
                gaps.append((i * win / SR, j * win / SR))
            i = j
        else:
            i += 1
    bounds = [0.0] + [(a + b) / 2 for a, b in gaps] + [len(x) / SR]
    return gaps, [(bounds[i], bounds[i + 1]) for i in range(len(bounds) - 1)]


def best_match(window, tmpl):
    """Best normalized cross-correlation of tmpl inside window."""
    n, m = len(window), len(tmpl)
    if m > n:
        return -2.0, 0
    size = 1 << int(np.ceil(np.log2(n + m)))
    corr = np.fft.irfft(
        np.fft.rfft(window, size) * np.conj(np.fft.rfft(tmpl, size)), size
    )[: n - m + 1]
    csum = np.concatenate([[0.0], np.cumsum(window * window)])
    energy = (csum[m:] - csum[:-m])[: n - m + 1]
    den = np.sqrt(np.maximum(energy, 1e-18) * max(float((tmpl * tmpl).sum()), 1e-18))
    score = corr / den
    k = int(np.argmax(np.abs(score)))
    return float(score[k]), k


def main():
    manifest = json.load(open(os.path.join(REFS, "manifest.json"), encoding="utf-8"))
    x = decode(MP3)
    gaps, segs = find_segments(x)
    print(f"decoded {os.path.basename(MP3)}")
    print(f"  {len(x)} samples, {len(x) / SR:.3f} s, peak {np.abs(x).max():.3f}")
    print(f"  silent gaps: {len(gaps)}  ->  segments: {len(segs)}")
    if len(segs) != 35:
        print("unexpected segment count, expected 35")
        return 1

    # decode the reference clips once
    refs = []
    for item in manifest:
        y = decode(os.path.join(REFS, item["file"]))
        refs.append((item, y))

    print("\n#  start     dur   matched sound                       score  src")
    rows = []
    for idx, (t0, t1) in enumerate(segs, 1):
        a = max(0, int((t0 - 0.10) * SR))
        b = min(len(x), int((t1 + 0.10) * SR))
        win = x[a:b]
        best = (0.0, None, 0, 0.0)
        for item, y in refs:
            dur = len(y) / SR
            if abs(dur - (t1 - t0)) > 0.70 or len(y) > len(win):
                continue
            sc, k = best_match(win, y)
            if best[1] is None or abs(sc) > abs(best[0]):
                best = (sc, item, k, dur)
        sc, item, k, dur = best
        start = (a + k) / SR
        rows.append((idx, start, dur, item, sc, t0, t1))
        print(f"{idx:2d} {start:7.3f} {dur:6.2f}  {item['event']:36s} "
              f"{sc:+.4f}  {item['source']}")

    # map each segment to a flag character
    chars = []
    for idx, start, _, item, sc, t0, t1 in rows:
        if abs(sc) < 0.90:
            print(f"warning: segment {idx} match is weak ({sc:.3f})")
        chars.append(KEY[item["source"]])
    flag = "".join(chars)

    # show the cryptogram pattern with first-appearance symbols
    symbols, seen = [], {}
    for r in rows:
        s = r[3]["source"]
        if s not in seen:
            seen[s] = chr(ord("A") + len(seen))
        symbols.append(seen[s])
    print("\ncryptogram (one symbol per distinct sound source):")
    print("  pattern : " + " ".join(symbols))
    print("  plain   : " + " ".join(chars))
    items = [f"{v}={k}" for k, v in seen.items()]
    print("  sources : " + ", ".join(items[:6]))
    for i in range(6, len(items), 6):
        print("            " + ", ".join(items[i:i + 6]))

    # the author's table: sorted sources <-> sorted distinct flag chars
    src_sorted = sorted(seen, key=lambda s: s)
    chars_sorted = sorted(set(chars), key=lambda c: "abcdefghijklmnopqrstuvwxyz_{}".index(c))
    pairs = list(zip(src_sorted, chars_sorted))
    ok = all(KEY[s] == c for s, c in pairs)
    agree = sum(KEY[s] == c for s, c in pairs)
    print(f"\nsorted-zip check: {len(pairs)} pairs, {agree}/{len(pairs)} agree")
    cells = [f"{s}={c}" for s, c in pairs]
    for i in range(0, len(cells), 5):
        print("  " + "  ".join(cells[i:i + 5]))
    if not ok:
        print("sorted-zip check failed")

    print("\nflag: " + flag)
    return 0


if __name__ == "__main__":
    sys.exit(main())
