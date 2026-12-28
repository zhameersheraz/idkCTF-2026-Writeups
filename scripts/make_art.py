#!/usr/bin/env python3
"""Generates the OG share cards in the idktheCTF theme.

Everything is drawn from scratch with Pillow. Run from the repo root:

    python scripts/make_art.py

Outputs:
    assets/og/home.jpg        1200x630 share card for the index
    assets/og/<slug>.jpg      1200x630 share card per write-up
"""
import json
import os

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BG = (11, 11, 14)
SURFACE = (19, 19, 24)
LINE = (38, 38, 46)
BANNER = (200, 16, 42)
TEXT = (255, 255, 255)
MUTED = (163, 162, 173)
LINK = (255, 90, 112)
FONTS = os.path.join(ROOT, "scripts", ".fonts")


def font(name, size, weight=400):
    path = os.path.join(FONTS, f"{name}.ttf")
    f = ImageFont.truetype(path, size)
    try:
        axes = f.get_variation_axes()
        vals = []
        for a in axes:
            n = a["name"].decode() if isinstance(a["name"], bytes) else a["name"]
            if n == "Weight":
                vals.append(weight)
            elif n == "Width":
                vals.append(100)
            else:
                vals.append(a["default"])
        f.set_variation_by_axes(vals)
    except Exception:
        pass
    return f


def wrap(draw, text, fnt, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def og_card(path, kicker, title, sub, stat, stat_label, foot_left, foot_right):
    W, H = 1200, 630
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    # red banner with the mark and wordmark
    d.rectangle([0, 0, W, 140], fill=BANNER)
    mark_path = os.path.join(ROOT, "assets", "mark.png")
    if os.path.exists(mark_path):
        mark = Image.open(mark_path).convert("RGBA").resize((72, 72), Image.LANCZOS)
        img.paste(mark, (56, 34), mark)
    d.text((148, 34), "idktheCTF 2026", font=font("jbmono", 34, 700), fill=TEXT)
    d.text((150, 82), "write-ups by zham", font=font("jbmono", 19, 400), fill=(255, 236, 238))

    # kicker
    d.rectangle([64, 184, 84, 190], fill=LINK)
    d.text((96, 174), kicker, font=font("jbmono", 20, 500), fill=LINK)

    # stat block on the right
    f_stat = font("jbmono", 96, 700)
    sw = d.textlength(stat, font=f_stat)
    d.text((1136 - sw, 214), stat, font=f_stat, fill=LINK)
    f_lab = font("jbmono", 18, 500)
    lw = d.textlength(stat_label.upper(), font=f_lab)
    d.text((1136 - lw, 330), stat_label.upper(), font=f_lab, fill=MUTED)

    # title, wrapped to leave room for the stat block
    f_title = font("jbmono", 62, 700)
    lines = wrap(d, title, f_title, 780)
    y = 228
    for ln in lines[:2]:
        d.text((64, y), ln, font=f_title, fill=TEXT)
        y += 72
    if sub:
        f_sub = font("schibsted", 26, 400)
        y += 14
        for ln in wrap(d, sub, f_sub, 780)[:3]:
            d.text((64, y), ln, font=f_sub, fill=MUTED)
            y += 36

    # footer
    d.line([64, 548, 1136, 548], fill=LINE, width=2)
    d.text((64, 568), foot_left, font=font("jbmono", 19, 500), fill=LINK)
    tw = d.textlength(foot_right, font=font("jbmono", 18, 400))
    d.text((1136 - tw, 570), foot_right, font=font("jbmono", 18, 400), fill=MUTED)
    img.save(path, "JPEG", quality=90, optimize=True, progressive=True)


def main():
    data = json.load(open(os.path.join(ROOT, "data", "challenges.json"), encoding="utf-8"))
    cats = {c["slug"]: c for c in data["categories"]}
    ev = data["event"]
    out = os.path.join(ROOT, "assets", "og")
    os.makedirs(out, exist_ok=True)

    og_card(
        os.path.join(out, "home.jpg"),
        "IDKTHECTF 2026  /  SOLO ENTRY",
        "I do know.",
        f"Solo entry. {ev['solved']} challenges solved, {ev['rank']}th of {ev['teams']} teams.",
        str(ev["solved"]),
        "solves",
        "zham  /  write-ups",
        f"{ev['points']:,} pts",
    )
    for ch in data["challenges"]:
        if not ch["writeup"]:
            continue
        cat = cats[ch["category"]]
        og_card(
            os.path.join(out, f"{ch['slug']}.jpg"),
            f"IDKTHECTF 2026  /  {cat['name'].upper()}  /  SOLO ENTRY",
            ch["name"],
            ch["hook"],
            str(ch["points"]),
            "points",
            "zham  /  write-ups",
            f"{ev['rank']}th of {ev['teams']} teams",
        )
    print("art written")


if __name__ == "__main__":
    main()
