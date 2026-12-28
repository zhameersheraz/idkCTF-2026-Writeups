#!/usr/bin/env python3
"""It Doesn't Sleep (idktheCTF 2026, OSINT) - local solver / verifier.

Reads the saved Blockhearth pages in ./forum/ (raw HTML with the posts
base64-encoded in data-b spans) and the Wayback Machine snapshot of thread-back
from 2026-12-23 02:18:07 UTC, taken before the author edited post p1112:

  1. shows the current p1112 text and its last-edit time,
  2. shows the archived p1112 text and its posting time,
  3. takes the last line of the archived post as the signature,
  4. prints the flag in the required idk{name} format (lowercase).

Usage: python3 solve/it-doesnt-sleep/solve.py
"""
import base64
import html
import os
import re
import textwrap

HERE = os.path.dirname(os.path.abspath(__file__))
FORUM = os.path.join(HERE, "forum")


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
    out = {}
    for m in re.finditer(r'<table class="post[^"]*" id="(p\d+)">(.*?)</table>', doc, flags=re.S):
        pid, body = m.group(1), m.group(2)
        author = re.search(r'class="uname"[^>]*>(.*?)</a>', body).group(1)
        dt = re.search(r'<time datetime="([^"]+)"', body).group(1)
        txt_m = re.search(r'<div class="txt">(.*?)</div>', body, flags=re.S)
        paras = [re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", p))).strip()
                 for p in re.findall(r"<p[^>]*>(.*?)</p>", txt_m.group(1), flags=re.S)]
        edit = re.search(r'Last edit: <time datetime="([^"]+)"[^>]*>.*?</time> by ([^<\s]+)', body)
        out[pid] = {"author": author, "utc": dt, "paras": paras,
                    "edited": (edit.group(1), edit.group(2)) if edit else None}
    return out


def main():
    cur = posts(os.path.join(FORUM, "thread-back.html"))
    wb = posts(os.path.join(FORUM, "thread-back__20261223021807.html"))

    c, o = cur["p1112"], wb["p1112"]
    print("It Doesn't Sleep - the deleted post p1112 on Blockhearth")
    print("=" * 62)
    print(f"current page : {c['paras'][0]}")
    if c["edited"]:
        print(f"               last edit {c['edited'][0]} by {c['edited'][1]}")
    print(f"Wayback      : posted {o['utc']} by {o['author']}")
    for para in o["paras"]:
        for line in textwrap.wrap(para, width=70):
            print(f"               {line}")
    sig = o["paras"][-1].split()[-1]
    print()
    print(f"signature line: {o['paras'][-1]}")
    print(f"name          : {sig}")
    print(f"answer        : idk{{{sig.lower()}}}")


if __name__ == "__main__":
    main()
