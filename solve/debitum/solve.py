#!/usr/bin/env python3
"""Debitum (idktheCTF 2026, OSINT) - local solver / verifier.

Reads the saved Blockhearth pages in ./forum/, decodes the payment claim of the
real Satoshi (nakamuda) and the "I only use the test network now" line, works
out the Roman-calendar day, then scans the cached testnet4 raw blocks in
./blocks_testnet4/ (heights 167910..168030, downloaded from mempool.space) for
an OP_RETURN output containing "idk{" and checks it against ./tx.json.

Usage: python3 solve/debitum/solve.py
"""
import base64
import datetime
import hashlib
import html
import json
import os
import re
import struct
import textwrap

HERE = os.path.dirname(os.path.abspath(__file__))
FORUM = os.path.join(HERE, "forum")
BLOCKS = os.path.join(HERE, "blocks_testnet4")
FIRST, LAST = 167910, 168030
JST = datetime.timezone(datetime.timedelta(hours=9))


def decode(path):
    doc = open(path, encoding="utf-8", errors="replace").read()

    def repl(m):
        try:
            return base64.b64decode(m.group(1)).decode("utf-8", "replace")
        except Exception:
            return m.group(0)

    return re.sub(r'<span data-b="([^"]+)">.*?</span>', repl, doc, flags=re.S)


def posts(path):
    doc = decode(path)
    out = []
    for m in re.finditer(r'<table class="post[^"]*" id="(p\d+)">(.*?)</table>', doc, flags=re.S):
        pid, body = m.group(1), m.group(2)
        author = re.search(r'class="uname"[^>]*>(.*?)</a>', body).group(1)
        dt = re.search(r'<time datetime="([^"]+)"', body).group(1)
        txt = re.search(r'<div class="txt">(.*?)</div>', body, flags=re.S).group(1)
        txt = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", txt))).strip()
        out.append({"id": pid, "author": author, "utc": dt, "text": txt})
    return out


def varint(buf, pos):
    b = buf[pos]
    if b < 0xfd:
        return b, pos + 1
    if b == 0xfd:
        return struct.unpack_from("<H", buf, pos + 1)[0], pos + 3
    if b == 0xfe:
        return struct.unpack_from("<I", buf, pos + 1)[0], pos + 5
    return struct.unpack_from("<Q", buf, pos + 1)[0], pos + 9


def op_return_data(script):
    if not script or script[0] != 0x6a:
        return None
    pos, out = 1, b""
    while pos < len(script):
        op = script[pos]
        if op == 0:
            pos += 1
        elif 1 <= op <= 75:
            out += script[pos + 1: pos + 1 + op]
            pos += 1 + op
        elif op == 0x4c:
            n = script[pos + 1]
            out += script[pos + 2: pos + 2 + n]
            pos += 2 + n
        elif op == 0x4d:
            n = struct.unpack_from("<H", script, pos + 1)[0]
            out += script[pos + 3: pos + 3 + n]
            pos += 3 + n
        elif op == 0x4e:
            n = struct.unpack_from("<I", script, pos + 1)[0]
            out += script[pos + 5: pos + 5 + n]
            pos += 5 + n
        else:
            break
    return out


def scan_block(raw, needle):
    ntx, pos = varint(raw, 80)
    hits = []
    for _ in range(ntx):
        start = pos
        pos += 4
        segwit = raw[pos] == 0 and raw[pos + 1] == 1
        if segwit:
            pos += 2
        nin, pos = varint(raw, pos)
        for _ in range(nin):
            pos += 36
            sl, pos = varint(raw, pos)
            pos += sl + 4
        nout, pos = varint(raw, pos)
        found = []
        for v in range(nout):
            value = struct.unpack_from("<Q", raw, pos)[0]
            pos += 8
            sl, pos = varint(raw, pos)
            script = raw[pos: pos + sl]
            pos += sl
            data = op_return_data(script)
            if data and needle in data.lower():
                found.append((v, value, data))
        vout_end = pos
        if segwit:
            for _ in range(nin):
                nw, pos = varint(raw, pos)
                for _ in range(nw):
                    wl, pos = varint(raw, pos)
                    pos += wl
        lock = raw[pos: pos + 4]
        pos += 4
        if found:
            body = (raw[start:start + 4] + raw[start + 6:vout_end] + lock) if segwit else raw[start:pos]
            txid = hashlib.sha256(hashlib.sha256(body).digest()).digest()[::-1].hex()
            for v, value, data in found:
                hits.append((txid, v, value, data))
    return ntx, hits


def main():
    print("Debitum - Blockhearth payment claim -> testnet4 OP_RETURN")
    print("=" * 64)

    proof = posts(os.path.join(FORUM, "thread-proof.html"))
    faucets = posts(os.path.join(FORUM, "thread-faucets.html"))
    claim = [p for p in proof if "Kalendas" in p["text"]][0]
    testnet = [p for p in faucets if "test network" in p["text"]][0]
    print("[1] the real one (nakamuda) says he paid, and which chain he uses:")
    print(f"  {claim['id']} {claim['author']} {claim['utc']}:")
    for line in textwrap.wrap(claim["text"], width=74):
        print(f"    {line}")
    utc = datetime.datetime.strptime(claim["utc"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc)
    print(f"  posted at {utc:%Y-%m-%d %H:%M} UTC = {utc.astimezone(JST):%Y-%m-%d %H:%M} JST")
    print(f"  {testnet['id']} {testnet['author']} {testnet['utc']}:")
    for line in textwrap.wrap(testnet["text"], width=74):
        print(f"    {line}")
    print("  'ante diem IX Kalendas Ianuarias, mane' = 24 December, morning")
    print("  -> Tokyo morning 24 Dec 2026 = 2026-12-23 15:00 UTC .. 2026-12-24 03:00 UTC")

    print(f"\n[2] testnet4 blocks {FIRST}..{LAST} (cached raw blocks), OP_RETURN with 'idk{{'")
    hits = []
    for h in range(FIRST, LAST + 1):
        path = os.path.join(BLOCKS, f"{h}.bin")
        if not os.path.exists(path):
            continue
        raw = open(path, "rb").read()
        ts = struct.unpack_from("<I", raw, 68)[0]
        ntx, found = scan_block(raw, b"idk{")
        for txid, v, value, data in found:
            hits.append((h, ts, txid, v, value, data))
    for h, ts, txid, v, value, data in hits:
        t = datetime.datetime.fromtimestamp(ts, datetime.timezone.utc)
        print(f"  block {h}  {t:%Y-%m-%d %H:%M:%S} UTC = {t.astimezone(JST):%Y-%m-%d %H:%M:%S} JST")
        print(f"  txid  {txid} (vout {v}, value {value})")
        print(f"  data  {data.decode()}")

    print("\n[3] cross-check against the mempool.space tx json (solve/debitum/tx.json):")
    tx = json.load(open(os.path.join(HERE, "tx.json"), encoding="utf-8"))
    op = [o for o in tx["vout"] if o["scriptpubkey_type"] == "op_return"][0]
    hexdata = bytes.fromhex(op["scriptpubkey"])[2:]
    print(f"  explorer txid  {tx['txid']}")
    print(f"                 block {tx['status']['block_height']}  confirmed {tx['status']['confirmed']}")
    print(f"  explorer data  {hexdata.decode()}  (script {op['scriptpubkey'][:8]}...)")
    assert hits and hits[0][2] == tx["txid"] and hits[0][5] == hexdata
    print(f"  matches        txid ok, OP_RETURN data ok")
    print(f"\nanswer: {hexdata.decode()}")


if __name__ == "__main__":
    main()
