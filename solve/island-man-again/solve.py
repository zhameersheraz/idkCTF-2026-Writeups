#!/usr/bin/env python3
"""Come on.. not Island Man again! - idktheCTF 2026 - solver.

contracts.pdf hides four layers:

  1. Page 94 carries the text "XOR_KEY GHISLAINE" in a white box.
  2. A PDF comment just before %%EOF holds /Hidden (<hex>).  XORing those
     17 bytes with GHISLAINE gives the passphrase "stormcellardoor42".
  3. A 133-byte OpenPGP symmetric blob is appended after %%EOF (after the
     newline that follows the marker).  It starts with 0x8c, an old-format
     Symmetric-Key Encrypted Session Key packet, and gpg decrypts it with
     the passphrase to: vqx{96a2_a5_j9l_gu8_o6t_0gr6a_p5zz6g8q}
  4. ROT13 on letters and ROT5 on digits turns that into the flag.

Usage:
    python3 solve.py
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile

import pymupdf

HERE = os.path.dirname(os.path.abspath(__file__))
PDF = os.path.join(HERE, "contracts.pdf")
FALLBACK_KEY = "GHISLAINE"


def rot13_rot5(s):
    out = []
    for ch in s:
        if "a" <= ch <= "z":
            out.append(chr((ord(ch) - 97 + 13) % 26 + 97))
        elif "A" <= ch <= "Z":
            out.append(chr((ord(ch) - 65 + 13) % 26 + 65))
        elif "0" <= ch <= "9":
            out.append(chr((ord(ch) - 48 + 5) % 10 + 48))
        else:
            out.append(ch)
    return "".join(out)


def find_xor_key(doc):
    """Read the XOR key from the page text that shows 'XOR_KEY <word>'."""
    for page in doc:
        text = page.get_text()
        m = re.search(r"XOR_KEY\s+([A-Za-z0-9_]+)", text)
        if m:
            return m.group(1), page.number + 1
    return FALLBACK_KEY, None


def main():
    raw = open(PDF, "rb").read()
    doc = pymupdf.open(PDF)
    print("pdf      : %s (%d pages, %d bytes)" % (os.path.basename(PDF), doc.page_count, len(raw)))

    # 1. clue on page 94
    key, page_no = find_xor_key(doc)
    print("clue     : page %s shows 'XOR_KEY %s'" % (page_no, key))

    # 2. trailer comment: % /Hidden (hex)
    m = re.search(rb"/Hidden\s*\(([0-9A-Fa-f]+)\)", raw)
    if not m:
        sys.exit("/Hidden comment not found")
    hidden = bytes.fromhex(m.group(1).decode())
    pw = bytes(c ^ key.encode("ascii")[i % len(key)] for i, c in enumerate(hidden))
    pw = pw.decode("ascii")
    print("comment  : /Hidden (%s)" % m.group(1).decode())
    print("xor key  : %s -> passphrase '%s'" % (key, pw))

    # 3. appended OpenPGP blob after %%EOF
    eof = raw.find(b"%%EOF")
    tail = raw[eof + 5:]
    blob = tail[tail.find(b"\x8c"):]
    print("appended : %d bytes after %%%%EOF, OpenPGP packet starts 0x%02x" % (len(blob), blob[0]))

    gpg = shutil.which("gpg")
    if not gpg:
        sys.exit("gpg not found on PATH")
    # gpg here is the MSYS build: a GNUPGHOME with a drive letter and
    # backslashes upsets it, so keep the temporary home next to the script and
    # pass a forward-slash path.
    home = tempfile.mkdtemp(prefix=".gpg-", dir=HERE)
    try:
        blob_path = os.path.join(home, "hidden.gpg")
        open(blob_path, "wb").write(blob)
        home_msys = home.replace("\\", "/")
        if len(home_msys) > 1 and home_msys[1] == ":":
            home_msys = "/" + home_msys[0].lower() + home_msys[2:]
        env = dict(os.environ, GNUPGHOME=home_msys)
        proc = subprocess.run(
            [gpg, "--batch", "--yes", "--pinentry-mode", "loopback",
             "--passphrase", pw, "--decrypt", blob_path],
            capture_output=True, env=env)
    finally:
        shutil.rmtree(home, ignore_errors=True)
    if proc.returncode != 0:
        sys.exit("gpg failed: " + proc.stderr.decode("utf-8", "replace"))
    msg = proc.stdout.decode("ascii").strip()
    print("gpg      : %s" % msg)

    # 4. ROT13 letters + ROT5 digits
    flag = rot13_rot5(msg)
    print("rot13/5  : %s" % flag)
    expected = "idk{41n7_n0_w4y_th3_b1g_5te1n_c0mm1t3d}"
    if flag != expected:
        sys.exit("unexpected flag")
    print("check    : flag matches the expected value")


if __name__ == "__main__":
    main()
