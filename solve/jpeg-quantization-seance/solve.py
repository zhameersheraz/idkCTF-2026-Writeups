#!/usr/bin/env python3
"""JPEG Quantization Seance - idktheCTF 2026

portrait.jpg is a 1x1 grayscale JPEG with 39 DQT segments and 39 DRI segments
before the frame header. Every DQT segment defines table 0 (8-bit) and fills all
64 entries with the same byte. Taking that byte from each table in file order
gives 39 bytes:

    69 0d 66 1d 6c 19 2d 43 37 68 1c 28 4a 26 15 66 39 4e 26 17
    64 14 27 55 0a 68 5b 2f 58 6b 58 36 69 1a 79 4d 23 50 2d

The flag is the XOR difference between consecutive tables: the first table
against zero, then each table against the one before it.

    flag[i] = table[i] ^ table[i-1]      (table[-1] = 0)

Usage:
    python3 solve.py [--no-check] [portrait.jpg]
"""

import os
import sys
from collections import Counter

EXPECTED = "idk{qu4nt_t4bl3s_wh1sp3r_b3tw33n_sc4ns}"


def parse_jpeg(data):
    if data[:2] != b"\xff\xd8":
        sys.exit("not a JPEG (missing SOI)")
    i = 2
    tables = []       # (info byte, [64 values], file offset)
    dri = []          # restart intervals
    sof = None
    sos = None
    scan_len = 0
    while i < len(data):
        if data[i] != 0xFF:
            sys.exit("expected a marker at offset %d" % i)
        start = i
        while i < len(data) and data[i] == 0xFF:
            i += 1
        m = data[i]
        i += 1
        if m == 0xD9:
            break
        if m == 0xDA:
            length = int.from_bytes(data[i : i + 2], "big")
            sos = data[i + 2 : i + length]
            j = data.find(b"\xff\xd9", i + length)
            if j < 0:
                sys.exit("no EOI after the scan")
            scan_len = j - (i + length)
            break
        length = int.from_bytes(data[i : i + 2], "big")
        payload = data[i + 2 : i + length]
        if m == 0xDB:
            tables.append((payload[0], list(payload[1:]), start))
        elif m == 0xDD:
            dri.append(int.from_bytes(payload, "big"))
        elif m == 0xC0:
            sof = payload
        i += length
    return tables, dri, sof, sos, scan_len


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    args = [a for a in sys.argv[1:] if a != "--no-check"]
    path = args[0] if args else os.path.join(here, "portrait.jpg")
    data = open(path, "rb").read()

    tables, dri, sof, sos, scan_len = parse_jpeg(data)
    if len(tables) != 39:
        sys.exit("expected 39 DQT tables, got %d" % len(tables))

    bytes_ = []
    for info, vals, off in tables:
        counts = Counter(vals)
        if len(counts) != 1 or len(vals) != 64:
            sys.exit("DQT at %d is not 64 copies of one byte" % off)
        bytes_.append(vals[0])

    print("file     : %s (%d bytes)" % (os.path.basename(path), len(data)))
    print("markers  : %d DQT, %d DRI, SOF0 %dx%d %d components, SOS, %d scan byte(s), EOI"
          % (len(tables), len(dri), int.from_bytes(sof[3:5], "big"),
             int.from_bytes(sof[1:3], "big"), sof[5], scan_len))
    print("DQT      : every table = 64 copies of one byte (table id %d, 8-bit)"
          % (tables[0][0] & 0x0F))
    print("DRI      : restart interval %s" % sorted(set(dri)))
    hexed = " ".join("%02x" % b for b in bytes_)
    print("bytes    : " + hexed[:59])
    print("           " + hexed[60:])

    flag = []
    prev = 0
    for b in bytes_:
        flag.append(chr(b ^ prev))
        prev = b
    flag = "".join(flag)

    # re-encode: prefix XOR of the flag must reproduce the table bytes
    reenc = []
    acc = 0
    for ch in flag:
        acc ^= ord(ch)
        reenc.append(acc)
    ok = reenc == bytes_

    print("decode   : table[i] ^ table[i-1], table[-1] = 0")
    print("re-encode: %s" % ("prefix XOR reproduces all 39 bytes" if ok else "MISMATCH"))
    print("flag     : " + flag)
    if "--no-check" not in sys.argv[1:]:
        if flag != EXPECTED:
            sys.exit("flag does not match the expected value")
        print("check    : flag matches the expected value")


if __name__ == "__main__":
    main()
