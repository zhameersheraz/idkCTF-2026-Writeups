#!/usr/bin/env python3
"""TileVault: lock a secret with a picture.

The picture is cut into 255 tiles and every tile gives one byte. A
Reed-Solomon code lets the vault open even when up to 27 tiles are damaged:
a sticker, a scratch, a smudged corner.

    python3 tilevault.py lock   PICTURE SECRET_FILE VAULT [--label NAME] [--note TEXT]
    python3 tilevault.py unlock PICTURE VAULT
    python3 tilevault.py info   VAULT [--preview OUT.jpg]

Locking into a VAULT that already exists adds another slot to it.
Needs Pillow (pip install pillow).
"""
import argparse
import base64
import hashlib
import hmac
import io
import json
import os
import secrets
import sys

from PIL import Image

N, K = 255, 200          # RS(255, 200) over GF(2^8)
T = (N - K) // 2         # damaged tiles a picture may have and still open the vault

# ---------------------------------------------------------------- GF(2^8)

POLY = 0x11D             # x^8 + x^4 + x^3 + x^2 + 1
EXP = [0] * 510
LOG = [0] * 256
_x = 1
for _i in range(255):
    EXP[_i] = _x
    LOG[_x] = _i
    _x <<= 1
    if _x & 0x100:
        _x ^= POLY
for _i in range(255, 510):
    EXP[_i] = EXP[_i - 255]


def gf_mul(a, b):
    if a == 0 or b == 0:
        return 0
    return EXP[LOG[a] + LOG[b]]


def gf_inv(a):
    if a == 0:
        raise ZeroDivisionError("0 has no inverse in GF(256)")
    return EXP[255 - LOG[a]]


# MUL[a] multiplies every byte of a string by a, through bytes.translate.
MUL = [bytes(gf_mul(a, b) for b in range(256)) for a in range(256)]


def _xor(a, b):
    return (int.from_bytes(a, "big") ^ int.from_bytes(b, "big")).to_bytes(len(a), "big")


# ---------------------------------------------------------- Reed-Solomon

XS = [EXP[i] for i in range(N)]          # evaluation points: alpha^0 .. alpha^254


def poly_eval(coeffs, x):
    """Evaluate a polynomial given lowest coefficient first."""
    acc = 0
    for c in reversed(coeffs):
        acc = gf_mul(acc, x) ^ c
    return acc


def rs_encode(msg):
    """Codeword of a K-byte message: the message polynomial at every point."""
    if len(msg) != K:
        raise ValueError(f"message must be {K} bytes")
    return bytes(poly_eval(msg, x) for x in XS)


def _solve(rows, unknowns):
    """Gauss-Jordan over GF(256). Each row is bytes: coefficients, then the
    right-hand side. Free variables are set to 0. None if inconsistent."""
    rows = list(rows)
    pivots = []
    r = 0
    for col in range(unknowns):
        if r == len(rows):
            break
        piv = next((i for i in range(r, len(rows)) if rows[i][col]), None)
        if piv is None:
            continue
        rows[r], rows[piv] = rows[piv], rows[r]
        prow = rows[r].translate(MUL[gf_inv(rows[r][col])])
        rows[r] = prow
        for i in range(len(rows)):
            if i != r and rows[i][col]:
                rows[i] = _xor(rows[i], prow.translate(MUL[rows[i][col]]))
        pivots.append(col)
        r += 1
    if any(rows[i][unknowns] for i in range(r, len(rows))):
        return None
    sol = [0] * unknowns
    for i, col in enumerate(pivots):
        sol[col] = rows[i][unknowns]
    return sol


def _divmod(num, den):
    """Polynomial division, lowest coefficient first."""
    num = list(num)
    dd = len(den) - 1
    inv_lead = gf_inv(den[-1])
    quot = [0] * max(len(num) - dd, 0)
    for i in range(len(num) - 1, dd - 1, -1):
        coef = gf_mul(num[i], inv_lead)
        quot[i - dd] = coef
        if coef:
            for j in range(dd + 1):
                num[i - dd + j] ^= gf_mul(coef, den[j])
    return quot, num[:dd]


def bw_decode(xs, ys, k=K):
    """Berlekamp-Welch: the k message bytes of the codeword that agrees with
    (xs, ys) in all but (len(xs) - k) // 2 places, or None."""
    n = len(xs)
    if n < k:
        return None
    e = (n - k) // 2
    unknowns = 2 * e + k             # E_0..E_{e-1} (E is monic), Q_0..Q_{e+k-1}
    rows = []
    for x, y in zip(xs, ys):
        pw = [1] * (e + k)
        for j in range(1, e + k):
            pw[j] = gf_mul(pw[j - 1], x)
        # Q(x) + y * (E_0 + ... + E_{e-1} x^{e-1}) = y * x^e
        rows.append(bytes(gf_mul(y, pw[j]) for j in range(e)) + bytes(pw) + bytes([gf_mul(y, pw[e])]))
    sol = _solve(rows, unknowns)
    if sol is None:
        return None
    err_loc = sol[:e] + [1]
    f, rem = _divmod(sol[e:], err_loc)
    if any(rem):
        return None
    return bytes(f)


# --------------------------------------------------------------- pictures

PREVIEW_SIDE = 800


def open_picture(path):
    return Image.open(path).convert("RGB")


def grid(size):
    w, h = size
    return (17, 15) if w >= h else (15, 17)


def tile_boxes(size):
    cols, rows = grid(size)
    tw, th = size[0] // cols, size[1] // rows
    return [(c * tw, r * th, (c + 1) * tw, (r + 1) * th)
            for r in range(rows) for c in range(cols)]


def fingerprint(img, salt):
    """One byte per tile, from the exact pixels of that tile."""
    img = img.convert("RGB")
    out = bytearray()
    for i, box in enumerate(tile_boxes(img.size)):
        tw, th = box[2] - box[0], box[3] - box[1]
        h = hashlib.sha256(b"TileVault/1/tile" + salt + bytes([i])
                           + tw.to_bytes(2, "big") + th.to_bytes(2, "big"))
        h.update(img.crop(box).tobytes())
        out.append(h.digest()[0])
    return bytes(out)


# ------------------------------------------------------------------ vault

def _key(salt, msg):
    return hashlib.sha256(b"TileVault/1/key" + salt + msg).digest()


def _stream(key, nonce, length):
    return hashlib.shake_256(b"TileVault/1/stream" + key + nonce).digest(length)


def _tag(key, nonce, sealed):
    return hmac.new(key, b"TileVault/1/tag" + nonce + sealed, hashlib.sha256).digest()[:16]


def new_vault(img, note=""):
    """An empty vault. It keeps a small preview of the picture so you can
    remember which one you used."""
    prev = img.convert("RGB")
    scale = min(1.0, PREVIEW_SIDE / max(prev.size))
    if scale < 1.0:
        prev = prev.resize((round(prev.width * scale), round(prev.height * scale)), Image.LANCZOS)
    buf = io.BytesIO()
    prev.save(buf, "JPEG", quality=70)
    cols, rows = grid(img.size)
    return {
        "format": "TileVault/1",
        "grid": f"{cols}x{rows}",
        "code": "RS(255,200) over GF(2^8), poly 0x11d, points alpha^0..alpha^254",
        "note": note,
        "preview": base64.b64encode(buf.getvalue()).decode(),
        "slots": [],
    }


def add_slot(vault, img, label, secret):
    salt = secrets.token_bytes(16)
    msg = secrets.token_bytes(K)
    helper = _xor(rs_encode(msg), fingerprint(img, salt))
    key = _key(salt, msg)
    nonce = secrets.token_bytes(16)
    sealed = _xor(secret, _stream(key, nonce, len(secret)))
    vault["slots"].append({
        "label": label,
        "salt": salt.hex(),
        "helper": helper.hex(),
        "nonce": nonce.hex(),
        "sealed": sealed.hex(),
        "tag": _tag(key, nonce, sealed).hex(),
    })


def open_slot(slot, img):
    salt = bytes.fromhex(slot["salt"])
    noisy = _xor(bytes.fromhex(slot["helper"]), fingerprint(img, salt))
    msg = bw_decode(XS, noisy, K)
    if msg is None:
        return None
    key = _key(salt, msg)
    nonce, sealed = bytes.fromhex(slot["nonce"]), bytes.fromhex(slot["sealed"])
    if not hmac.compare_digest(_tag(key, nonce, sealed), bytes.fromhex(slot["tag"])):
        return None
    return _xor(sealed, _stream(key, nonce, len(sealed)))


def unlock(vault, img):
    """(label, secret) of the first slot this picture opens, or None."""
    for slot in vault["slots"]:
        secret = open_slot(slot, img)
        if secret is not None:
            return slot["label"], secret
    return None


def preview_image(vault):
    return Image.open(io.BytesIO(base64.b64decode(vault["preview"])))


def save_vault(vault, path):
    with open(path, "w") as f:
        json.dump(vault, f, indent=1)
        f.write("\n")


def load_vault(path):
    with open(path) as f:
        return json.load(f)


# -------------------------------------------------------------------- CLI

def main(argv=None):
    ap = argparse.ArgumentParser(description="Lock a secret with a picture.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    lk = sub.add_parser("lock", help="lock a secret file (adds a slot if VAULT exists)")
    lk.add_argument("picture")
    lk.add_argument("secret_file")
    lk.add_argument("vault")
    lk.add_argument("--label", default="main")
    lk.add_argument("--note", default="")
    ul = sub.add_parser("unlock", help="open a vault with a picture")
    ul.add_argument("picture")
    ul.add_argument("vault")
    inf = sub.add_parser("info", help="describe a vault")
    inf.add_argument("vault")
    inf.add_argument("--preview", help="write the stored preview to this file")
    args = ap.parse_args(argv)

    if args.cmd == "lock":
        img = open_picture(args.picture)
        with open(args.secret_file, "rb") as f:
            secret = f.read()
        if os.path.exists(args.vault):
            vault = load_vault(args.vault)
        else:
            vault = new_vault(img, args.note)
        add_slot(vault, img, args.label, secret)
        save_vault(vault, args.vault)
        print(f"locked slot {args.label!r} in {args.vault}")
        return 0

    if args.cmd == "unlock":
        found = unlock(load_vault(args.vault), open_picture(args.picture))
        if found is None:
            print("This picture does not open any slot.", file=sys.stderr)
            return 1
        label, secret = found
        print(f"opened slot {label!r}:")
        sys.stdout.flush()
        sys.stdout.buffer.write(secret + b"\n")
        return 0

    vault = load_vault(args.vault)
    print(f"format: {vault['format']}")
    print(f"grid:   {vault['grid']} tiles")
    print(f"code:   {vault['code']}")
    if vault.get("note"):
        print(f"note:   {vault['note']}")
    for slot in vault["slots"]:
        print(f"slot:   {slot['label']} ({len(bytes.fromhex(slot['sealed']))} bytes)")
    if args.preview:
        with open(args.preview, "wb") as f:
            f.write(base64.b64decode(vault["preview"]))
        print(f"preview written to {args.preview}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
