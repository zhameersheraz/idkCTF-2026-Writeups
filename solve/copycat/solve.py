#!/usr/bin/env python3
"""Copycat (idktheCTF 2026, OSINT) - local solver / verifier.

Reads the saved Blockhearth forum pages in ./forum/ (raw HTML with the posts
base64-encoded in data-b spans, exactly as served) and the Wayback Machine
snapshot of thread-back from 2026-12-23 02:18:07 UTC (taken before the author
edited post p1112), then:

  1. decodes every post and lists the three accounts that claim to be Satoshi,
  2. prints the removed post p1112 from the pre-edit snapshot (signed Ozrevael),
  3. checks S.Nakamuda's time-of-day words ("morning", "lunch", "night",
     "after breakfast") against his post timestamps in Asia/Tokyo (UTC+9) and
     US Eastern (UTC-5, EST after 2026-11-01),
  4. checks nakamuda's Roman-calendar payment post against Tokyo time,
  5. prints the city named by the two landmarks in S.Nakamuda's posts.

Usage: python3 solve/copycat/solve.py
"""
import base64
import glob
import html
import os
import re
import textwrap
from datetime import datetime, timedelta, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
FORUM = os.path.join(HERE, "forum")

TOKYO = timezone(timedelta(hours=9))      # JST, no DST
EASTERN = timezone(timedelta(hours=-5))   # EST: all posts are after 2026-11-01


def decode(path):
    doc = open(path, encoding="utf-8", errors="replace").read()

    def repl(m):
        try:
            return base64.b64decode(m.group(1)).decode("utf-8", "replace")
        except Exception:
            return m.group(0)

    return re.sub(r'<span data-b="([^"]+)">.*?</span>', repl, doc, flags=re.S)


def parse_posts(path):
    doc = decode(path)
    out = []
    for m in re.finditer(r'<table class="post[^"]*" id="(p\d+)">(.*?)</table>', doc, flags=re.S):
        pid, body = m.group(1), m.group(2)
        author = re.search(r'class="uname"[^>]*>(.*?)</a>', body).group(1)
        dt = re.search(r'<time datetime="([^"]+)"', body).group(1)
        txt_m = re.search(r'<div class="txt">(.*?)</div>', body, flags=re.S)
        txt = re.sub(r"<[^>]+>", " ", txt_m.group(1))
        txt = re.sub(r"\s+", " ", html.unescape(txt)).strip()
        edit = re.search(r'Last edit: <time datetime="([^"]+)"', body)
        out.append({"id": pid, "author": author, "utc": dt, "text": txt,
                    "edited": edit.group(1) if edit else None,
                    "thread": os.path.basename(path)[7:-5]})
    return out


def parse_member(path):
    doc = decode(path)
    rows = dict(re.findall(r'<td class="b2"[^>]*>([^<]+)</td><td class="b1">([^<]*)</td>', doc))
    rows = {k.strip(): html.unescape(v).strip() for k, v in rows.items()}
    posts = []
    for m in re.finditer(r'<time datetime="([^"]+)"[^>]*>.*?</time></td><td[^>]*><a href=\'\.\./(thread-[a-z]+)#(p\d+)\'>(.*?)</a><div class=\'small\'>(.*?)</div>', doc, flags=re.S):
        posts.append({"utc": m.group(1), "thread": m.group(2), "id": m.group(3),
                      "text": re.sub(r"\s+", " ", html.unescape(m.group(5))).strip()})
    return rows, posts


def tz(utc, zone):
    d = datetime.strptime(utc, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    return d.astimezone(zone)


def window(hour, kind):
    if kind == "morning":
        return 5 <= hour < 12
    if kind == "lunch":
        return 11 <= hour < 15
    if kind == "night":
        return hour >= 18 or hour < 4
    return False


def main():
    print("Copycat - Blockhearth forum (idktheCTF 2026, OSINT)")
    print("=" * 62)

    posts = []
    for path in sorted(glob.glob(os.path.join(FORUM, "thread-*.html"))):
        posts += parse_posts(path)
    by_id = {p["id"]: p for p in posts}
    authors = {}
    for p in posts:
        authors.setdefault(p["author"], []).append(p)

    # 1. the three accounts
    print("\n[1] accounts claiming to be Satoshi (members page + profiles)")
    for slug in ("s-nakamuda", "nakamuda", "satoshi-nakamuda"):
        rows, recent = parse_member(os.path.join(FORUM, f"members_{slug}.html"))
        recent2, _ = parse_member(os.path.join(FORUM, f"members_{slug}-page2.html"))
        n = len(authors.get(rows.get("Name", "?"), []))
        print(f"  {rows.get('Name', '?'):<17} joined {rows.get('Date registered', '?'):<10} "
              f"location={rows.get('Location') or '(none)':<9} posts parsed={n}")

    # 2. the removed post, recovered from the Wayback snapshot
    wb = parse_posts(os.path.join(FORUM, "wb_thread-back_20261223021807.html"))
    old = [p for p in wb if p["id"] == "p1112"][0]
    cur = by_id["p1112"]
    print("\n[2] post p1112: current page vs Wayback snapshot 2026-12-23 02:18:07 UTC")
    print(f"  current : {cur['text']}  (edited {cur['edited']})")
    print(f"  archived: posted {old['utc']}, author {old['author']}:")
    for line in textwrap.wrap(old["text"], width=74):
        print(f"            {line}")

    # 3. S.Nakamuda's time-of-day words vs UTC+9 and UTC-5
    print("\n[3] S.Nakamuda: time-of-day words vs post time (UTC in <time datetime>)")
    sna = sorted(authors["S.Nakamuda"], key=lambda p: p["utc"])
    checks = []
    for p in sna:
        low = p["text"].lower()
        kind = None
        if "after breakfast" in low or "this morning" in low:
            kind = "morning"
        elif "for lunch" in low or "lunch in" in low:
            kind = "lunch"
        elif "at night" in low:
            kind = "night"
        if not kind:
            continue
        tk, ea = tz(p["utc"], TOKYO), tz(p["utc"], EASTERN)
        checks.append((p["id"], kind, tk.hour, window(tk.hour, kind), ea.hour, window(ea.hour, kind)))
        print(f"  {p['id']} {p['utc'][5:16]}Z {kind:<7} TYO {tk:%H:%M} "
              f"{'ok' if window(tk.hour, kind) else 'NO':<2}  EST {ea:%H:%M} "
              f"{'ok' if window(ea.hour, kind) else 'NO':<2}  "
              f"{textwrap.shorten(p['text'], width=30, placeholder='...')}")
    tok = sum(c[3] for c in checks)
    est = sum(c[5] for c in checks)
    print(f"  matches: Tokyo {tok}/{len(checks)}   US Eastern {est}/{len(checks)}")

    hours_est = sorted(tz(p["utc"], EASTERN).hour + tz(p["utc"], EASTERN).minute / 60 for p in sna)
    hours_jst = sorted(tz(p["utc"], TOKYO).hour + tz(p["utc"], TOKYO).minute / 60 for p in sna)
    print(f"  all 19 posts, local clock: Eastern {hours_est[0]:.2f}..{hours_est[-1]:.2f} "
          f"| Tokyo {hours_jst[0]:.2f}..{hours_jst[-1]:.2f}")

    # 4. nakamuda (the real Satoshi) posts on a Tokyo clock
    print("\n[4] nakamuda: Roman-calendar payment post vs Tokyo time")
    for p in sorted(authors["nakamuda"], key=lambda q: q["utc"]):
        if "Kalendas" in p["text"]:
            tk = tz(p["utc"], TOKYO)
            print(f"  {p['id']} posted {p['utc']} = {tk:%Y-%m-%d %H:%M} JST (Dec 24 morning in Tokyo)")
            print(f"  text: {p['text']}")

    # 5. landmarks
    print("\n[5] S.Nakamuda's two real-world landmarks")
    for p in sna:
        if "star-shaped" in p["text"] or "Crab cakes" in p["text"]:
            ea = tz(p["utc"], EASTERN)
            print(f"  {p['id']} {ea:%b %d %H:%M} EST:")
            for line in textwrap.wrap(p["text"], width=70):
                print(f"            {line}")
    print("  star-shaped fort with a big flag -> Fort McHenry, Baltimore, Maryland")
    print("  (pentagonal bastion fort, garrison flag 30 x 42 ft, morning flag change)")
    print("  crab cakes -> Chesapeake Bay / Maryland, 'Baltimore crab cakes'")
    print("\nanswer: idk{baltimore}")


if __name__ == "__main__":
    main()
