#!/usr/bin/env python3
"""OTP Reuses Time - idktheCTF 2026

The relay seeds Python's random module once at startup with its local clock
(in milliseconds) and then reuses the same keystream for every message:

    rng = random.Random(seed)
    pad = bytes(rng.randrange(256) for _ in range(total_bytes))

seed = local time at boot (mono_ms = 0), in epoch milliseconds.

Recovering the seed from the logs:

    drift(mono_ms)  from ntp_drift.csv (piecewise linear interpolation)
    true_time       = log_time - drift(mono_ms)          (log clock is fast)
    boot_true_time  = true_time - mono_ms                (constant, 07:33:18.000Z)
    seed            = boot_true_time + boot_delta_ms     (+137 ms, from access.log)

With the seed the whole pad stream is regenerated, concatenated ciphertexts are
XORed with it and split by the bytes= lengths from access.log.

Usage:
    python3 solve.py [--no-check] [access.log] [ntp_drift.csv] [messages.enc]
"""

import csv
import datetime
import os
import random
import re
import sys

EXPECTED = "idk{tim3_b4s3d_crypto_w4s_n3v3r_r4nd0m}"
POST_RE = re.compile(
    r"^(\S+) relay\[\d+\]: POST /api/chat/(\d+) status=202 mono_ms=(\d+) bytes=(\d+)$"
)
BOOT_RE = re.compile(r"boot_delta_ms=([+-]\d+)")


def parse_log(path):
    posts = []
    boot_delta = None
    for line in open(path, "r", encoding="utf-8"):
        m = POST_RE.match(line.strip())
        if m:
            t = datetime.datetime.strptime(m.group(1), "%Y-%m-%dT%H:%M:%S.%fZ")
            t = t.replace(tzinfo=datetime.timezone.utc)
            posts.append((int(m.group(2)), int(round(t.timestamp() * 1000)),
                          int(m.group(3)), int(m.group(4))))
            continue
        m = BOOT_RE.search(line)
        if m:
            boot_delta = int(m.group(1))
    if boot_delta is None:
        sys.exit("no boot_delta_ms in access.log")
    return posts, boot_delta


def load_drift(path):
    xs, ys = [], []
    for row in csv.DictReader(open(path, "r", encoding="utf-8")):
        xs.append(int(row["offset_ms"]))
        ys.append(int(row["cumulative_drift_ms"]))
    return xs, ys


def drift_at(xs, ys, x):
    """Piecewise linear interpolation, clamped to the table ends."""
    if x <= xs[0]:
        return ys[0]
    if x >= xs[-1]:
        return ys[-1]
    for i in range(1, len(xs)):
        if x <= xs[i]:
            x0, x1, y0, y1 = xs[i - 1], xs[i], ys[i - 1], ys[i]
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return ys[-1]


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    args = [a for a in sys.argv[1:] if a != "--no-check"]
    log_path = args[0] if args else os.path.join(here, "access.log")
    drift_path = args[1] if len(args) > 1 else os.path.join(here, "ntp_drift.csv")
    msg_path = args[2] if len(args) > 2 else os.path.join(here, "messages.enc")

    posts, boot_delta = parse_log(log_path)
    xs, ys = load_drift(drift_path)
    if not posts:
        sys.exit("no POST lines in access.log")

    bases = []
    for idx, log_ms, mono_ms, nbytes in posts:
        d = drift_at(xs, ys, mono_ms)
        true_ms = log_ms - d
        bases.append(true_ms - mono_ms)
    base_true = int(round(sum(bases) / len(bases)))
    seed = base_true + boot_delta

    ciphertexts = []
    for line in open(msg_path, "r", encoding="ascii"):
        line = line.strip()
        if line:
            _, hx = line.split(":")
            ciphertexts.append(bytes.fromhex(hx))
    if [len(c) for c in ciphertexts] != [p[3] for p in posts]:
        sys.exit("messages.enc lengths do not match bytes= in access.log")

    total = sum(len(c) for c in ciphertexts)
    rng = random.Random(seed)
    pad = bytes(rng.randrange(256) for _ in range(total))
    plain = bytes(a ^ b for a, b in zip(b"".join(ciphertexts), pad))

    print("log      : %s, %d POSTs, boot_delta_ms=%+d" % (os.path.basename(log_path), len(posts), boot_delta))
    print("drift    : %s, drift(mono_ms) from piecewise linear interpolation" % os.path.basename(drift_path))
    print("boot true: %d (%s)" % (base_true, datetime.datetime.fromtimestamp(
        base_true / 1000, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"))
    print("seed     : %d = boot true + boot_delta (%s)" % (seed, datetime.datetime.fromtimestamp(
        seed / 1000, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"))
    print("keystream: random.Random(seed).randrange(256) x %d bytes, reused across all messages" % total)

    off = 0
    messages = []
    for idx, _, _, nbytes in posts:
        chunk = plain[off:off + nbytes]
        off += nbytes
        messages.append(chunk)
        print("msg[%02d]  : %s" % (idx, chunk.decode("ascii", "replace")))

    flags = re.findall(r"idk\{[^}]+\}", plain.decode("ascii", "replace"))
    if not flags:
        sys.exit("no flag in plaintext")
    flag = flags[0]
    print("flag     : " + flag)
    if "--no-check" not in sys.argv[1:]:
        if flag != EXPECTED:
            sys.exit("flag does not match the expected value")
        print("check    : flag matches the expected value")


if __name__ == "__main__":
    main()
