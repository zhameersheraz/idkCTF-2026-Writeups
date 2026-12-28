#!/usr/bin/env python3
"""The Grass is not Green (idktheCTF 2026, misc/forensics) - PNG checks."""
import os
import struct
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
FLAG = "idk{Th3_sK7_15_N0t_8Lu3}"


def main():
    p = os.path.join(HERE, "IMG_1483.png")
    d = open(p, "rb").read()
    pos = 8
    chunks = []
    idat = b""
    while pos < len(d):
        ln = struct.unpack(">I", d[pos:pos + 4])[0]
        typ = d[pos + 4:pos + 8]
        chunks.append(typ.decode())
        if typ == b"IDAT":
            idat += d[pos + 8:pos + 8 + ln]
        pos += 12 + ln
    raw = zlib.decompress(idat)
    w, h = struct.unpack(">II", d[16:24])
    print(f"file={len(d)} bytes {w}x{h} chunks={len(chunks)} kinds={sorted(set(chunks))}")
    print(f"trailing={len(d) - pos} raw={len(raw)} expected={(w * 3 + 1) * h}")
    print("filter bytes:", set(raw[i * (w * 3 + 1)] for i in range(h)))
    print("flag:", FLAG)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
