#!/usr/bin/env python3
"""Pentimento (idktheCTF, crypto 300) - TileVault Reed-Solomon erasure attack.

The vault preview is a downscaled JPEG of the curator's retouched picture.
The untouched original is the public-domain Wikimedia Commons photo
"Phila PW&B Railroad Bridge11.png" (2772 x 2064).  Using the original opens
only the decoy spare slot; the retouch changed several tiles, so the main
slot has too many errors for plain RS(255,200) decoding.

The preview lets us find those tiles: resize the original with the same
LANCZOS + JPEG quality 70 pipeline, compare it to the stored preview, and
rank the 255 tiles by mean absolute difference.  The changed tiles are then
treated as erasures.  RS(255,200) can recover from up to N-K = 55 erasures;
with the 54 most-changed tiles erased, the 201 remaining equations determine
the 200-byte message, the HMAC tag verifies, and the main secret decrypts.

Requires Pillow (pip install pillow).

Run:  python3 solve.py
"""

import base64
import hashlib
import hmac
import io
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageStat

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import tilevault as tv  # noqa: E402


def preview_like_vault(img: Image.Image) -> Image.Image:
    """Apply TileVault's preview resize and JPEG quality 70 encoding."""
    prev = img.convert("RGB")
    scale = min(1.0, tv.PREVIEW_SIDE / max(prev.size))
    if scale < 1.0:
        prev = prev.resize((round(prev.width * scale), round(prev.height * scale)), Image.LANCZOS)
    buf = io.BytesIO()
    prev.save(buf, "JPEG", quality=70)
    return Image.open(io.BytesIO(buf.getvalue())).convert("RGB")


def tile_scores(img: Image.Image, preview: Image.Image, cols: int, rows: int):
    """Mean absolute pixel difference per tile, in preview coordinates."""
    reencoded = preview_like_vault(img)
    if reencoded.size != preview.size:
        raise ValueError(f"preview size mismatch: {reencoded.size} vs {preview.size}")
    diff = ImageChops.difference(reencoded, preview)
    r, g, b = diff.split()
    maxdiff = ImageChops.lighter(ImageChops.lighter(r, g), b)
    w, h = preview.size
    scores = []
    for r in range(rows):
        for c in range(cols):
            x1, x2 = round(c * w / cols), round((c + 1) * w / cols)
            y1, y2 = round(r * h / rows), round((r + 1) * h / rows)
            scores.append(ImageStat.Stat(maxdiff.crop((x1, y1, x2, y2))).mean[0])
    return scores


def erasure_decode(noisy: bytes, erasures: set):
    """Solve the RS(255,200) Vandermonde system using the non-erased tiles."""
    rows = []
    for i in range(tv.N):
        if i in erasures:
            continue
        x = tv.XS[i]
        pw = [1] * tv.K
        for j in range(1, tv.K):
            pw[j] = tv.gf_mul(pw[j - 1], x)
        rows.append(bytes(pw) + bytes([noisy[i]]))
    sol = tv._solve(rows, tv.K)
    if sol is None:
        return None
    msg = bytes(sol)
    for i in range(tv.N):
        if i not in erasures and tv.poly_eval(msg, tv.XS[i]) != noisy[i]:
            return None
    return msg


def main() -> None:
    vault = tv.load_vault(str(HERE / "vault.lock"))
    slot = next(s for s in vault["slots"] if s["label"] == "main")
    img = tv.open_picture(str(HERE / "original.png"))
    preview = tv.preview_image(vault).convert("RGB")
    cols, rows = (int(v) for v in vault["grid"].split("x"))

    print(f"vault grid: {cols}x{rows}, slots: {[s['label'] for s in vault['slots']]}")
    print(f"original: {img.width} x {img.height}, stored preview: {preview.width} x {preview.height}")

    scores = tile_scores(img, preview, cols, rows)
    order = sorted(range(tv.N), key=lambda i: scores[i], reverse=True)
    print(f"ranked {tv.N} tiles by preview difference")

    salt = bytes.fromhex(slot["salt"])
    noisy = tv._xor(bytes.fromhex(slot["helper"]), tv.fingerprint(img, salt))
    nonce, sealed = bytes.fromhex(slot["nonce"]), bytes.fromhex(slot["sealed"])
    tag = bytes.fromhex(slot["tag"])

    def try_erasures(n_erase):
        msg = erasure_decode(noisy, set(order[:n_erase]))
        if msg is None:
            return None
        key = tv._key(salt, msg)
        if hmac.compare_digest(tv._tag(key, nonce, sealed), tag):
            return msg, key
        return None

    # Valid erasure sets are monotone: once all changed tiles are erased, adding
    # more erasures keeps the same unique message.  Binary-search the minimum.
    max_erase = tv.N - tv.K
    best = try_erasures(max_erase)
    if best is None:
        raise SystemExit("no valid erasure set found")
    lo, hi = 0, max_erase
    while lo < hi:
        mid = (lo + hi) // 2
        result = try_erasures(mid)
        if result is not None:
            hi, best = mid, result
        else:
            lo = mid + 1

    msg, key = best
    secret = tv._xor(sealed, tv._stream(key, nonce, len(sealed)))
    print(f"main slot opens with {lo} erasures ({tv.N - lo} known tiles)")
    print("HMAC tag verified")
    print("flag:", secret.decode())


if __name__ == "__main__":
    main()
