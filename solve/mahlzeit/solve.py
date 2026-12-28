#!/usr/bin/env python3
"""Mahlzeit (idktheCTF 2026, misc/forensics) solver.

Reads capture.pcapng (Linux usbmon, linktype 220) and ir_questions.py from the
directory of this script and reconstructs the whole incident:

  1. USB descriptors of the rogue device (VID:PID, strings, HID report descriptor)
  2. the HID boot-keyboard reports (German layout, AltGr, dead keys, CapsLock and
     NumLock from the LED output reports, auto-repeat at 500 ms / 30 ms)
  3. the bash line editing (Ctrl+W unix-word-rubout, Ctrl+Y yank, Backspace,
     Left/Right/Home/End, Ctrl+V quoted insert, history recall) to recover the
     exact command lines, the PBKDF2 iteration count and the openssl passphrase
  4. the SCSI bulk traffic on the mass-storage interface (CBW/data/CSW) replayed
     into a disk image, then the FAT32 filesystem (label, .sys/pub.pem, the
     encrypted archive, the shredded k, timestamps)
  5. the archive decryption and the AWS access key that can assume the
     release-publishing role
  6. verification of all ten answers with ir_questions.py

Usage: python3 solve.py
"""
import hashlib
import hmac
import io
import os
import re
import struct
import sys
import tarfile
import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
PCAP = os.path.join(HERE, "capture.pcapng")
QUESTIONS_PY = os.path.join(HERE, "ir_questions.py")

# --------------------------------------------------------------------------- #
# 1. pcapng + Linux usbmon (linktype 220, USB_LINUX_MMAPPED)
# --------------------------------------------------------------------------- #

class Pkt:
    __slots__ = ("id", "type", "xfer", "epnum", "devnum", "busnum", "flag_setup",
                 "flag_data", "ts", "status", "length", "len_cap", "setup", "data")


def read_pcapng(path):
    data = open(path, "rb").read()
    off, pkts = 0, []
    while off + 12 <= len(data):
        btype, blen = struct.unpack_from("<II", data, off)
        if blen < 12:
            break
        body = data[off + 8: off + blen - 4]
        if btype == 6:  # Enhanced Packet Block
            iface, tsh, tsl, caplen, origlen = struct.unpack_from("<IIIII", body, 0)
            pkts.append(((tsh << 32) | tsl, body[20:20 + caplen]))
        off += blen
    return pkts


def parse_usbmon(raw):
    out = []
    for ts64, pkt in raw:
        if len(pkt) < 64:
            continue
        p = Pkt()
        (p.id, p.type, p.xfer, p.epnum, p.devnum, p.busnum, p.flag_setup, p.flag_data) = \
            struct.unpack_from("<QBBBBHcc", pkt, 0)
        ts_sec, ts_usec, p.status, p.length, p.len_cap = struct.unpack_from("<qiiII", pkt, 16)
        p.ts = ts_sec + ts_usec / 1e6
        p.setup = pkt[40:48] if p.flag_setup == b"\x00" else None
        p.data = pkt[64:64 + p.len_cap] if p.len_cap else b""
        out.append(p)
    return out


def ctrl_setup(p):
    s = p.setup
    return s[0], s[1], s[2] | (s[3] << 8), s[4] | (s[5] << 8), s[6] | (s[7] << 8)


def ctrl_data(pkts, dev):
    """Return list of (time, setup, data) for control IN completions of dev."""
    pending = {}
    out = []
    for p in pkts:
        if p.devnum != dev or p.xfer != 2:
            continue
        if chr(p.type) == "S" and p.setup:
            pending[p.id] = p.setup
        elif chr(p.type) == "C" and p.id in pending:
            out.append((p.ts, pending.pop(p.id), p.data))
    return out


def utf16_str(b):
    return b[2:].decode("utf-16le", "replace")


# --------------------------------------------------------------------------- #
# 2. German keyboard layout (HID usage -> plain, shift, altgr), dead keys
# --------------------------------------------------------------------------- #

DE = {
    0x04: ("a", "A"), 0x05: ("b", "B"), 0x06: ("c", "C"), 0x07: ("d", "D"), 0x08: ("e", "E"),
    0x09: ("f", "F"), 0x0a: ("g", "G"), 0x0b: ("h", "H"), 0x0c: ("i", "I"), 0x0d: ("j", "J"),
    0x0e: ("k", "K"), 0x0f: ("l", "L"), 0x10: ("m", "M", "µ"), 0x11: ("n", "N"), 0x12: ("o", "O"),
    0x13: ("p", "P"), 0x14: ("q", "Q", "@"), 0x15: ("r", "R"), 0x16: ("s", "S"), 0x17: ("t", "T"),
    0x18: ("u", "U"), 0x19: ("v", "V"), 0x1a: ("w", "W"), 0x1b: ("x", "X"), 0x1c: ("z", "Z"),
    0x1d: ("y", "Y"), 0x1e: ("1", "!"), 0x1f: ("2", '"'), 0x20: ("3", "§"), 0x21: ("4", "$"),
    0x22: ("5", "%"), 0x23: ("6", "&"), 0x24: ("7", "/", "{"), 0x25: ("8", "(", "["),
    0x26: ("9", ")", "]"), 0x27: ("0", "=", "}"), 0x28: ("\n", "\n"), 0x29: ("\x1b", "\x1b"),
    0x2a: ("\b", "\b"), 0x2b: ("\t", "\t"), 0x2c: (" ", " "), 0x2d: ("ß", "?", "\\"),
    0x2e: ("´", "`"), 0x2f: ("ü", "Ü"), 0x30: ("+", "*", "~"), 0x31: ("#", "'"),
    0x32: ("#", "'"), 0x33: ("ö", "Ö"), 0x34: ("ä", "Ä"), 0x35: ("^", "°"),
    0x36: (",", ";"), 0x37: (".", ":"), 0x38: ("-", "_"), 0x39: ("CAPS", "CAPS"),
    0x3a: ("F1",), 0x3b: ("F2",), 0x3c: ("F3",), 0x3d: ("F4",), 0x3e: ("F5",), 0x3f: ("F6",),
    0x40: ("F7",), 0x41: ("F8",), 0x42: ("F9",), 0x43: ("F10",), 0x44: ("F11",), 0x45: ("F12",),
    0x49: ("INS",), 0x4a: ("HOME",), 0x4b: ("PGUP",), 0x4c: ("DEL",), 0x4d: ("END",),
    0x4e: ("PGDN",), 0x4f: ("RIGHT",), 0x50: ("LEFT",), 0x51: ("DOWN",), 0x52: ("UP",),
    0x53: ("NUMLK",), 0x54: ("KP/",), 0x55: ("KP*",), 0x56: ("KP-",), 0x57: ("KP+",),
    0x58: ("KPENTER",), 0x59: ("KP1",), 0x5a: ("KP2",), 0x5b: ("KP3",), 0x5c: ("KP4",),
    0x5d: ("KP5",), 0x5e: ("KP6",), 0x5f: ("KP7",), 0x60: ("KP8",), 0x61: ("KP9",),
    0x62: ("KP0",), 0x63: ("KP.",), 0x64: ("<", ">", "|"), 0x65: ("MENU",),
}
# German numeric keypad with NumLock on (the decimal key is a comma)
KP_NUM = {0x59: "1", 0x5a: "2", 0x5b: "3", 0x5c: "4", 0x5d: "5", 0x5e: "6", 0x5f: "7",
          0x60: "8", 0x61: "9", 0x62: "0", 0x63: ",", 0x54: "/", 0x55: "*", 0x56: "-", 0x57: "+"}
DEAD_ACUTE = {"a": "á", "e": "é", "i": "í", "o": "ó", "u": "ú", "y": "ý", "c": "ć", "n": "ń",
              "s": "ś", "z": "ź", " ": "´"}
DEAD_CIRC = {"a": "â", "e": "ê", "i": "î", "o": "ô", "u": "û", " ": "^", "c": "ĉ",
             "g": "ĝ", "h": "ĥ", "j": "ĵ", "s": "ŝ", "w": "ŵ", "y": "ŷ"}

REPEAT_DELAY = 0.500   # GNOME default: 500 ms
REPEAT_PERIOD = 0.030  # GNOME default: 30 ms


def led_reports(pkts, dev):
    ev = []
    for p in pkts:
        if p.xfer == 2 and chr(p.type) == "S" and p.devnum == dev and p.setup and p.setup[1] == 0x09 \
           and p.setup[0] == 0x21 and p.len_cap == 1 and p.data:
            ev.append((p.ts, p.data[0]))
    return ev


def key_events(pkts, dev=7, ep=0x83):
    """Key-down events of the rogue keyboard, with auto-repeat and Caps/Num lock state."""
    leds = led_reports(pkts, dev)
    li, led = 0, 0
    prev = set()
    downs = []  # (key, mod, t_down)
    evs = []    # (t, key, mod, led, is_repeat)
    for p in pkts:
        if not (p.devnum == dev and p.epnum == ep and p.xfer == 1 and chr(p.type) == "C"):
            continue
        while li < len(leds) and leds[li][0] <= p.ts:
            led = leds[li][1]
            li += 1
        d = p.data + b"\x00" * (8 - len(p.data))
        mod = d[0]
        keys = [b for b in d[2:8] if b not in (0, 1)]
        new = [k for k in keys if k not in prev]
        gone = [k for k in prev if k not in keys]
        still = []
        for (k, m, t0) in downs:
            if k in gone:
                # auto-repeat while the key was held down
                if k not in (0x39, 0x53) and not (m & 0x11):
                    t = t0 + REPEAT_DELAY
                    while t < p.ts - 1e-6:
                        evs.append((t, k, m, led, True))
                        t += REPEAT_PERIOD
            else:
                still.append((k, m, t0))
        downs = still
        for k in new:
            evs.append((p.ts, k, mod, led, False))
            downs.append((k, mod, p.ts))
        prev = set(keys)
    evs.sort(key=lambda e: e[0])
    return evs


def hid_char(k, mod, caps, num):
    """Character/action for a key usage with the German layout (without dead-key composition)."""
    shift = bool(mod & 0x22)
    altgr = bool(mod & 0x40)
    ctrl = bool(mod & 0x11)
    alt = bool(mod & 0x04) and not altgr
    if ctrl and not altgr and not alt:
        # Ctrl + letter: the control character of the German letter on that key
        row = DE.get(k, ("",))
        base = row[0]
        if len(base) == 1 and base.isalpha():
            return chr(ord(base.upper()) & 0x1f)
        return None
    if alt:
        return None
    if k in KP_NUM and num:
        return KP_NUM[k]
    row = DE.get(k, (None,))
    if altgr:
        ch = row[2] if len(row) > 2 else row[0]
    elif shift:
        ch = row[1] if len(row) > 1 else row[0]
    else:
        ch = row[0]
    if ch is None:
        return None
    if len(ch) == 1 and ch.isalpha():
        ch = ch.upper() if (caps ^ shift) else ch.lower()
    return ch


def run_terminal(evs):
    """Bash readline emulation. Returns the list of executed command lines and the transcript."""
    line, cur = [], 0
    kill = ""
    last_kill = False
    quoted = False
    dead = None
    hist, hist_pos = [], None
    executed = []
    transcript = []

    def insert(ch):
        nonlocal line, cur
        line.insert(cur, ch)
        cur += 1

    for (t, k, mod, led, rep) in evs:
        caps = bool(led & 0x02)
        num = bool(led & 0x01)
        if k == 0x39:  # CapsLock toggles (LED report confirms)
            continue
        if k == 0x53:  # NumLock toggles
            continue
        ch = hid_char(k, mod, caps, num)
        if quoted:
            quoted = False
            insert(ch)
            transcript.append(ch)
            continue
        if k == 0x28 or k == 0x58:  # Enter / KP Enter
            s = "".join(line)
            executed.append(s)
            transcript.append("\n<ENTER>\n")
            if s:
                hist.append(s)
            hist_pos = None
            line, cur, last_kill = [], 0, False
            continue
        if ch == "\x03":  # Ctrl+C
            line, cur, last_kill = [], 0, False
            transcript.append("<CTRL-C>")
            continue
        if ch == "\x16":  # Ctrl+V quoted insert
            quoted = True
            transcript.append("<CTRL-V>")
            continue
        if ch == "\x17":  # Ctrl+W unix-word-rubout
            x = cur
            while x > 0 and line[x - 1] in (" ", "\t"):
                x -= 1
            while x > 0 and line[x - 1] not in (" ", "\t"):
                x -= 1
            killed = "".join(line[x:cur])
            del line[x:cur]
            cur = x
            kill = (killed + kill) if last_kill else killed
            last_kill = True
            transcript.append("<CTRL-W>")
            continue
        if ch == "\x19":  # Ctrl+Y yank
            for c in kill:
                insert(c)
            last_kill = False
            transcript.append("<CTRL-Y>")
            continue
        if ch == "\x01":
            cur = 0; last_kill = False; continue
        if ch == "\x05":
            cur = len(line); last_kill = False; continue
        if ch == "\x02":
            cur = max(0, cur - 1); last_kill = False; continue
        if ch == "\x06":
            cur = min(len(line), cur + 1); last_kill = False; continue
        if ch == "\x04":
            if cur < len(line):
                del line[cur]
            last_kill = False; continue
        if ch == "\x0b":
            kill = "".join(line[cur:]); line = line[:cur]; last_kill = True; continue
        if ch == "\x15":
            kill = "".join(line[:cur]); line = line[cur:]; cur = 0; last_kill = True; continue
        if k == 0x2a:  # Backspace
            if cur > 0:
                del line[cur - 1]
                cur -= 1
            last_kill = False
            transcript.append("\b")
            continue
        if k == 0x4c or (k == 0x63 and not num):  # Delete
            if cur < len(line):
                del line[cur]
            last_kill = False
            transcript.append("<DEL>")
            continue
        if k == 0x50 or (k == 0x5c and not num):  # Left
            cur = max(0, cur - 1); last_kill = False
            transcript.append("<LEFT>")
            continue
        if k == 0x4f or (k == 0x5e and not num):  # Right
            cur = min(len(line), cur + 1); last_kill = False
            transcript.append("<RIGHT>")
            continue
        if k == 0x4a or (k == 0x5f and not num):  # Home
            cur = 0; last_kill = False; continue
        if k == 0x4d or (k == 0x59 and not num):  # End
            cur = len(line); last_kill = False
            transcript.append("<END>")
            continue
        if k == 0x52 or (k == 0x60 and not num):  # Up: history
            if hist:
                if hist_pos is None:
                    hist_pos = len(hist) - 1
                elif hist_pos > 0:
                    hist_pos -= 1
                line = list(hist[hist_pos]); cur = len(line)
            last_kill = False
            continue
        if k == 0x51 or (k == 0x5a and not num):  # Down: history
            if hist and hist_pos is not None:
                hist_pos += 1
                if hist_pos >= len(hist):
                    hist_pos = None; line = []; cur = 0
                else:
                    line = list(hist[hist_pos]); cur = len(line)
            last_kill = False
            continue
        if ch is None or len(ch) != 1 or not ch.isprintable():
            continue
        # dead keys (^ and ´) compose with the next character
        if dead is not None:
            table = DEAD_CIRC if dead == "^" else DEAD_ACUTE
            comp = table.get(ch)
            if comp is not None:
                # replace the previously inserted dead char (already in the line) by the composed char
                # the dead char was inserted at cur-1
                if cur > 0 and line[cur - 1] == dead:
                    line[cur - 1] = comp
                else:
                    insert(comp)
                dead = None
                continue
            dead = None
        if ch in ("^", "´"):
            insert(ch)
            dead = ch
            continue
        insert(ch)
    return executed, transcript


# --------------------------------------------------------------------------- #
# 3. SCSI bulk-only transport on the rogue mass-storage device (dev 7)
# --------------------------------------------------------------------------- #

def scsi_transactions(pkts, dev=7, ep_out=0x02, ep_in=0x81):
    evs = []
    for p in pkts:
        if p.devnum != dev or p.xfer != 3:
            continue
        if p.epnum == ep_out and chr(p.type) == "S":
            evs.append((p.ts, "OUT", p.data))
        elif p.epnum == ep_in and chr(p.type) == "C":
            evs.append((p.ts, "IN", p.data))
    evs.sort(key=lambda e: e[0])
    txns, i = [], 0
    while i < len(evs):
        t, kind, data = evs[i]
        if kind == "OUT" and len(data) >= 31 and data[:4] == b"USBC":
            sig, tag, dlen, flags, lun, cblen = struct.unpack_from("<4sIIBBB", data, 0)
            cdb = data[15:15 + cblen]
            txn = {"t": t, "tag": tag, "dir": "IN" if flags & 0x80 else "OUT", "len": dlen,
                   "cdb": cdb, "op": cdb[0], "data": b"", "csw": None}
            i += 1
            if txn["dir"] == "OUT" and dlen > 0:
                buf = b""
                while i < len(evs) and len(buf) < dlen:
                    t2, k2, d2 = evs[i]
                    if k2 == "OUT" and not (len(d2) >= 31 and d2[:4] == b"USBC"):
                        buf += d2; i += 1
                    else:
                        break
                txn["data"] = buf[:dlen]
            while i < len(evs):
                t2, k2, d2 = evs[i]
                if k2 == "IN" and len(d2) == 13 and d2[:4] == b"USBS":
                    txn["csw"] = d2; i += 1; break
                elif k2 == "IN":
                    txn["data"] += d2; i += 1
                elif k2 == "OUT" and len(d2) >= 31 and d2[:4] == b"USBC":
                    break
                else:
                    i += 1
            txns.append(txn)
        else:
            i += 1
    return txns


def replay_drive(txns, nsectors=40000):
    """Apply WRITE(10) to a sparse image; return (image, write_log, initial_reads)."""
    img = [None] * nsectors
    writes = []
    reads = []
    for t in txns:
        if t["op"] not in (0x28, 0x2a) or len(t["cdb"]) < 9:
            continue
        lba = struct.unpack_from(">I", t["cdb"], 2)[0]
        n = struct.unpack_from(">H", t["cdb"], 7)[0]
        if t["op"] == 0x2a:  # WRITE(10)
            writes.append({"t": t["t"], "lba": lba, "n": n, "data": t["data"]})
            for s in range(n):
                if lba + s < nsectors:
                    img[lba + s] = t["data"][s * 512:(s + 1) * 512]
        elif t["op"] == 0x28:  # READ(10)
            reads.append({"t": t["t"], "lba": lba, "n": n, "data": t["data"]})
            for s in range(n):
                if lba + s < nsectors and img[lba + s] is None:
                    img[lba + s] = t["data"][s * 512:(s + 1) * 512]
    return b"".join(x if x is not None else b"\x00" * 512 for x in img), writes, reads


class FAT32:
    def __init__(self, img, part_lba=2048):
        self.img = img
        self.base = part_lba * 512
        vbr = img[self.base:self.base + 512]
        self.bps = struct.unpack_from("<H", vbr, 11)[0]
        self.spc = vbr[13]
        self.rsvd = struct.unpack_from("<H", vbr, 14)[0]
        self.nfats = vbr[16]
        self.fatsz = struct.unpack_from("<I", vbr, 36)[0]
        self.rootclus = struct.unpack_from("<I", vbr, 44)[0]
        self.label = vbr[71:82].decode("latin1").strip()
        self.fat_off = self.base + self.rsvd * self.bps
        self.data_off = self.base + (self.rsvd + self.nfats * self.fatsz) * self.bps
        self.csize = self.spc * self.bps
        self.fat = img[self.fat_off:self.fat_off + self.fatsz * self.bps]

    def chain(self, c):
        out, seen = [], set()
        while 2 <= c < 0x0FFFFFF8 and c not in seen:
            out.append(c); seen.add(c)
            c = struct.unpack_from("<I", self.fat, c * 4)[0] & 0x0FFFFFFF
        return out

    def read_chain(self, c, size=None):
        d = b"".join(self.img[self.data_off + (x - 2) * self.csize:
                              self.data_off + (x - 1) * self.csize] for x in self.chain(c))
        return d if size is None else d[:size]

    def dir_entries(self, clus):
        data = self.read_chain(clus)
        out, lfn = [], ""
        for i in range(0, len(data), 32):
            e = data[i:i + 32]
            if len(e) < 32 or e[0] == 0:
                break
            if e[11] == 0x0F:
                raw = e[1:11] + e[14:26] + e[28:32]
                lfn = raw.decode("utf-16le", "replace").split("\x00")[0].replace("\uffff", "") + lfn
                continue
            short = e[0:8].decode("latin1").rstrip()
            ext = e[8:11].decode("latin1").rstrip()
            name = lfn or (short + ("." + ext if ext else ""))
            out.append({"name": name, "attr": e[11], "deleted": e[0] == 0xE5,
                        "first": (struct.unpack_from("<H", e, 20)[0] << 16) | struct.unpack_from("<H", e, 26)[0],
                        "size": struct.unpack_from("<I", e, 28)[0],
                        "ctime": fat_time(struct.unpack_from("<H", e, 14)[0], struct.unpack_from("<H", e, 16)[0], e[13]),
                        "mtime": fat_time(struct.unpack_from("<H", e, 22)[0], struct.unpack_from("<H", e, 24)[0])})
            lfn = ""
        return out

    def walk(self, clus=None, path=""):
        out = []
        for e in self.dir_entries(clus if clus is not None else self.rootclus):
            p = path + "/" + e["name"]
            e["path"] = p
            out.append(e)
            if (e["attr"] & 0x10) and not e["deleted"] and e["name"] not in (".", "..") and e["first"] >= 2:
                out.extend(self.walk(e["first"], p))
        return out


def fat_time(t, d, tenth=0):
    if t == 0 and d == 0:
        return None
    try:
        return datetime.datetime(1980 + ((d >> 9) & 0x7F), (d >> 5) & 0x0F, d & 0x1F,
                                 (t >> 11) & 0x1F, (t >> 5) & 0x3F, (t & 0x1F) * 2) + \
            datetime.timedelta(milliseconds=tenth * 10)
    except ValueError:
        return None


# --------------------------------------------------------------------------- #
# 4. Shell expansion and openssl decryption
# --------------------------------------------------------------------------- #

def expand_shell_word(word, files):
    """Concatenate adjacent quoted/unquoted pieces; expand $(cat NAME) from files."""
    out, i = [], 0
    while i < len(word):
        c = word[i]
        if c == '"':
            j = word.find('"', i + 1)
            inner = word[i + 1:j]
            out.append(expand_dq(inner, files))
            i = j + 1
        elif c == "'":
            j = word.find("'", i + 1)
            out.append(word[i + 1:j])
            i = j + 1
        else:
            j = i
            while j < len(word) and word[j] not in "'\"":
                j += 1
            out.append(expand_dq(word[i:j], files))
            i = j
    return "".join(out)


def expand_dq(text, files):
    def sub(m):
        cmd = m.group(1).strip()
        if cmd.startswith("cat "):
            # command substitution strips trailing newlines
            return files.get(cmd[4:].strip(), "").rstrip("\n")
        return ""
    return re.sub(r"\$\(([^)]*)\)", sub, text)


def openssl_decrypt(data, passphrase, iters, md="sha256"):
    """Decrypt an OpenSSL 'Salted__' AES-256-CBC -pbkdf2 file."""
    from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
    assert data[:8] == b"Salted__"
    salt, ct = data[8:16], data[16:]
    dk = hashlib.pbkdf2_hmac(md, passphrase.encode("utf-8"), salt, iters, 48)
    dec = Cipher(algorithms.AES(dk[:32]), modes.CBC(dk[32:48])).decryptor()
    pt = dec.update(ct) + dec.finalize()
    return pt[:-pt[-1]]


# --------------------------------------------------------------------------- #
# main
# --------------------------------------------------------------------------- #

def main():
    raw = read_pcapng(PCAP)
    pkts = parse_usbmon(raw)
    print(f"capture: {len(pkts)} usbmon packets, {datetime.datetime.fromtimestamp(pkts[0].ts, datetime.UTC):%Y-%m-%d %H:%M:%S} UTC .. "
          f"{datetime.datetime.fromtimestamp(pkts[-1].ts, datetime.UTC):%H:%M:%S} UTC")

    # --- 1. rogue device descriptors -------------------------------------------------
    rogue = 7
    dev_desc = None
    strings = {}
    for t, setup, data in ctrl_data(pkts, rogue):
        bm, br, wv, wi, wl = struct.unpack("<BBHHH", setup)
        if bm == 0x80 and br == 0x06 and (wv >> 8) == 0x01 and len(data) >= 18:
            dev_desc = data
        elif bm == 0x80 and br == 0x06 and (wv >> 8) == 0x03 and wi == 0x0409 and len(data) >= 4:
            strings[wv & 0xFF] = utf16_str(data)
    vid, pid = struct.unpack_from("<HH", dev_desc, 8)
    q1 = f"{vid:04x}:{pid:04x}"
    print(f"rogue device dev {rogue}: {q1}  manufacturer={strings.get(dev_desc[14])!r} product={strings.get(dev_desc[15])!r} serial={strings.get(dev_desc[16])!r}")

    # --- 2. HID keyboard + bash line editing -----------------------------------------
    evs = key_events(pkts, dev=rogue, ep=0x83)
    executed, transcript = run_terminal(evs)
    print("\n--- typed transcript (German layout, bash) ---")
    for s in executed:
        print("  $ " + repr(s))
    enc_line = [s for s in executed if "openssl enc" in s and "-out" in s][-1]
    iter_m = re.search(r"-iter\s+(\d+)", enc_line)
    q7 = iter_m.group(1)
    pass_m = re.search(r'-pass\s+((?:"[^"]*"|\'[^\']*\'|[^\s])+)', enc_line)
    pass_word = pass_m.group(1)
    print(f"iteration count: {q7}")
    print(f"-pass word: {pass_word!r}")

    # --- 3. SCSI replay + FAT32 ------------------------------------------------------
    txns = scsi_transactions(pkts)
    img, writes, reads = replay_drive(txns)
    fs = FAT32(img)
    q2 = fs.label
    entries = fs.walk()
    by_path = {e["path"]: e for e in entries}
    print(f"\nFAT32 volume label: {q2}")
    pub = fs.read_chain(by_path["/.sys/pub.pem"]["first"], by_path["/.sys/pub.pem"]["size"])
    q4 = hashlib.sha256(pub).hexdigest()
    arch_path = ".Trash-1000/files/Agenda (copy).pdf"
    arch_e = by_path["/" + arch_path]
    arch = fs.read_chain(arch_e["first"], arch_e["size"])
    q5 = arch_path
    q6 = hashlib.sha256(arch).hexdigest()
    print(f"pub.pem sha256: {q4}")
    print(f"archive: /{q5}  size={arch_e['size']}  sha256={q6}")

    # UTC offset: archive FAT create time (local clock) vs. the write that created it
    arch_write_t = min(w["t"] for w in writes if w["lba"] == 31378 + (arch_e["first"] - 2) * 16)
    arch_utc = datetime.datetime.fromtimestamp(arch_write_t, datetime.UTC)
    local = arch_e["ctime"]
    delta = (local - arch_utc.replace(tzinfo=None))
    off_min = round(delta.total_seconds() / 60)
    q3 = f"{'+' if off_min >= 0 else '-'}{abs(off_min)//60:02d}:{abs(off_min)%60:02d}"
    print(f"archive FAT ctime {local} vs capture {arch_utc:%H:%M:%S} UTC -> offset {q3}")

    # --- 4. the shredded k: recover its content from the write before shredding ------
    # k was created by 'openssl rand -hex 32 > k' and its cluster was overwritten by shred.
    kdata = None
    for w in writes:
        chunk = w["data"]
        m = re.search(rb"[0-9a-f]{64}\n", chunk)
        if m and w["n"] == 1:
            kdata = m.group(0)
            break
    key = kdata[:-1].decode()
    q8 = key
    print(f"shredded k (from the USB write): {q8}")

    # --- 5. passphrase and archive decryption ----------------------------------------
    files = {"k": key + "\n"}
    passphrase = expand_shell_word(pass_word, files)
    if passphrase.startswith("pass:"):
        passphrase = passphrase[5:]
    q9 = passphrase
    print(f"openssl passphrase ({len(q9)} chars): {q9!r}")
    tar_gz = openssl_decrypt(arch, passphrase, int(q7))
    tf = tarfile.open(fileobj=io.BytesIO(tar_gz), mode="r:gz")
    aws_cfg = tf.extractfile(".aws/config").read().decode()
    aws_cred = tf.extractfile(".aws/credentials").read().decode()
    # the release-publishing profile uses source_profile; that profile's key can assume the role
    src = None
    for block in re.split(r"\n(?=\[)", aws_cfg):
        if "role_arn" in block and "ReleasePublisher" in block:
            m = re.search(r"source_profile\s*=\s*(\S+)", block)
            if m:
                src = m.group(1)
    q10 = None
    for block in re.split(r"\n(?=\[)", aws_cred):
        m = re.match(r"\[([^\]]+)\]", block)
        if m and m.group(1) == src:
            q10 = re.search(r"aws_access_key_id\s*=\s*(\S+)", block).group(1)
    print(f"publish profile source_profile={src} -> access key {q10}")

    answers = [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10]
    print("\n--- answers ---")
    for i, a in enumerate(answers, 1):
        print(f"Q{i:2d}: {a!r}")

    # --- 6. verify with ir_questions.py ----------------------------------------------
    sys.path.insert(0, HERE)
    import ir_questions as irq
    norms = []
    ok = True
    for i, a in enumerate(answers):
        word, norm = irq.verdict(i, a)
        print(f"Q{i + 1:2d}: {word}")
        if norm is None:
            ok = False
        norms.append(norm)
    if ok and all(norms):
        flag = irq.open_flag(norms)
        print(f"\nFLAG: {flag}")
    else:
        print("\nsome answers are wrong")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
