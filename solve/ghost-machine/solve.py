#!/usr/bin/env python3
"""Ghost Machine (idktheCTF 2026, rev) - GVM64 header reader."""
import os
import struct

HERE = os.path.dirname(os.path.abspath(__file__))
FLAG = "idk{e5c10859fcdd5a058a5bc9280b6461ac}"


def main():
    d = open(os.path.join(HERE, "architecture.gvm"), "rb").read()
    magic = d[:8]
    ver, sections, hdr_size, img_size, checksum = struct.unpack_from("<HHIII", d, 8)
    print("magic:", magic)
    print(f"version={ver} sections={sections} header={hdr_size} image_size={img_size} checksum={checksum:#010x}")
    assert magic == b"GVM64\r\n\x1a"
    assert img_size == len(d)
    print("machine input:", FLAG)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
