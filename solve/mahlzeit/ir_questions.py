#!/usr/bin/env python3
"""Mahlzeit: the incident team's questions.

Answer all ten to unlock the flag.

    python3 ir_questions.py                       ask the questions one by one
    python3 ir_questions.py --answers FILE        check a file, one answer per line

Needs Python 3.8 or newer with hashlib.scrypt, which every build linked
against OpenSSL 1.1 or newer has. Nothing else to install.
"""
import argparse
import hashlib
import hmac
import re
import sys
import unicodedata

QUESTIONS = [
    "What VID:PID does the rogue device claim? (like 1234:abcd)",
    "What is the volume label of its drive?",
    "What UTC offset is the workstation's clock set to? (like +05:30)",
    "What is the SHA-256 of the public key file the payload used?",
    "Which file, as a path from the root of the drive, holds the stolen archive?",
    "What is the SHA-256 of that file as it was left on the drive?",
    "What PBKDF2 iteration count did the payload use?",
    "What key was in the shredded file?",
    "What exact passphrase did openssl use? (case-sensitive)",
    "Which AWS access key ID can assume the release-publishing role?",
]

SALTS = [
    bytes.fromhex("6d64297f42ce52687e667ed35629d06d"),
    bytes.fromhex("7dd607341b7a1b1923977d8a4640825c"),
    bytes.fromhex("4eda5ec45c4372632ab5a853b55eca4c"),
    bytes.fromhex("45fb185c5db69d52dd43f2354de3444d"),
    bytes.fromhex("83eae9690ee87e5e9b02cd6da2350378"),
    bytes.fromhex("0f7a83904f12301798ad2ae4137c8fac"),
    bytes.fromhex("d55d48f6f06610bf4a70c89e6c2066e6"),
    bytes.fromhex("566f978f9fec1d61517a6dc071651a0f"),
    bytes.fromhex("80a6d9fd7aa5d08e93c447b66a59be73"),
    bytes.fromhex("69808845e714482025865e3558fa87b2"),
]
DIGESTS = [
    bytes.fromhex("213c2f939f23791f9014a7b7e1c9fea7659dbd49cbb9d2348e5b260f1218594f"),
    bytes.fromhex("53b773c26da5301a97d97cbd6844cc51202f134116980e1bf49d9f06cb718eef"),
    bytes.fromhex("ab87fe9c2ca4a39d825785efae4be96776bf966d1b3845471334a4f23beae46d"),
    bytes.fromhex("be29f398023aa19d868bfab1a5d747ebb45d5b5fe4717a8021400f840314c178"),
    bytes.fromhex("3e14884640e445609c51c4ac23f2d3ffc171eefd73140a88258fde3b5c5b5d78"),
    bytes.fromhex("c48d2c6b18dc289681c26c83b4cbbde95db08edb0fd5bf3630a060f0d9aca7b0"),
    bytes.fromhex("0e37d463fc0144376fcdc0f34e9448d6a52b36968b885576122bc7d2bf674694"),
    bytes.fromhex("e9a5aa389bbded4efb37ce97f49f0df1faa5a284ac877af06fb40b8977a12698"),
    bytes.fromhex("ae944e2195a811124ba5aaafd65430ba2039bd6ad0976cd3339755e0e563d3e1"),
    bytes.fromhex("ceb57630fc5f1080c44aefcd4e69b931d27b065fd8554b93d559305e893911d4"),
]
FLAG_SALT = bytes.fromhex("08c5aaed1738ce349a605490b55b6fd5")
FLAG_BOX = bytes.fromhex("9360e5ed3df768738ecd8e0dfe0f27150cbacfad2cfa4d12d418abee1d53ce09dae92a162e84aafa2d5d2dc543c1228368f883919e737282a24a11c164a9ca39b9565e896e9fcff5bbeaa8258007b0ec7e40d2eef0")


# ----- normalization: what counts as the same answer ---------------------------------

def _vid_pid(s):
    m = re.fullmatch(r"(?:0x)?([0-9a-f]{4})\s*[:/_-]?\s*(?:0x)?([0-9a-f]{4})", s.lower())
    return "%s:%s" % m.groups() if m else None


def _label(s):
    return s.upper() or None


def _utc_offset(s):
    s = re.sub(r"^(utc|gmt)", "", re.sub(r"\s+", "", s).lower())
    m = re.fullmatch(r"([+-]?)(\d{1,2})(?::?(\d{2}))?(?::00)?h?", s)
    if not m:
        return None
    hours, minutes = int(m.group(2)), int(m.group(3) or 0)
    if hours > 14 or minutes > 59:
        return None
    return "%s%02d:%02d" % (m.group(1) or "+", hours, minutes)


def _sha256(s):
    flat = re.sub(r"\s+", "", s).lower()
    if re.fullmatch(r"[0-9a-f]{64}", flat):
        return flat
    # a line pasted from sha256sum or openssl dgst: take the one hash in it
    found = re.findall(r"(?<![0-9a-f])[0-9a-f]{64}(?![0-9a-f])", s.lower())
    return found[0] if len(found) == 1 else None


def _path(s):
    s = s.replace("\\", "/")
    if s.startswith("./"):
        s = s[2:]
    if s.startswith("/"):
        s = s[1:]
    return s.lower() or None


def _integer(s):
    s = re.sub(r"[\s,_.']", "", s)
    return str(int(s)) if re.fullmatch(r"\d+", s) else None


def _exact(s):
    if s.startswith("pass:"):  # openssl's source prefix, not part of the passphrase
        s = s[5:]
    return unicodedata.normalize("NFC", s.strip()) or None


def _key_id(s):
    s = re.sub(r"^aws_access_key_id\s*[=:]\s*", "", s, flags=re.I).upper()
    return s if re.fullmatch(r"[A-Z0-9]{16,128}", s) else None


NORMALIZE = [_vid_pid, _label, _utc_offset, _sha256, _path, _sha256, _integer, _sha256,
             _exact, _key_id]
HINTS = ["Answer like 1234:abcd.", "Answer with the label.", "Answer like +05:30.",
         "Answer with 64 hex digits.", "Answer with a path like dir/file.ext.",
         "Answer with 64 hex digits.", "Answer with a whole number.",
         "Answer with 64 hex digits.", "Answer with the passphrase.",
         "Answer with 16 or more letters and digits."]


def normalize(i, answer):
    """The canonical form of an answer to question i (counted from 0), or None.
    Answers get pasted from terminals and editors, so a run of blanks is one space."""
    s = re.sub(r"\s+", " ", answer.strip())
    if len(s) >= 2 and s[0] == s[-1] and s[0] in "'\"`":
        s = s[1:-1].strip()
    return NORMALIZE[i](s)


# ----- checking ------------------------------------------------------------------------

def digest(norm, salt):
    return hashlib.scrypt(norm.encode("utf-8"), salt=salt, n=1 << 14, r=8, p=1,
                          maxmem=1 << 26, dklen=32)


def flag_keys(norms):
    k = hashlib.scrypt("\n".join(norms).encode("utf-8"), salt=FLAG_SALT, n=1 << 15, r=8,
                       p=1, maxmem=1 << 26, dklen=64)
    return k[:32], k[32:]


def keystream(key, n):
    out, counter = bytearray(), 0
    while len(out) < n:
        out += hashlib.sha256(key + counter.to_bytes(8, "big")).digest()
        counter += 1
    return bytes(out[:n])


def check(i, answer):
    """The normalized answer if it is right, else None."""
    norm = normalize(i, answer)
    if norm is None:
        return None
    return norm if hmac.compare_digest(digest(norm, SALTS[i]), DIGESTS[i]) else None


def open_flag(norms):
    enc, mac = flag_keys(norms)
    box, tag = FLAG_BOX[:-32], FLAG_BOX[-32:]
    if not hmac.compare_digest(hmac.new(mac, box, hashlib.sha256).digest(), tag):
        return None
    return bytes(a ^ b for a, b in zip(box, keystream(enc, len(box)))).decode("utf-8")


# ----- the two ways in -------------------------------------------------------------------

def read_answers(path):
    with open(path, "rb") as f:
        raw = f.read()
    if raw.startswith((b"\xff\xfe", b"\xfe\xff")):  # PowerShell 5.1 writes UTF-16
        return raw.decode("utf-16")
    try:
        return raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        print("%s is not UTF-8, so it was read as Windows-1252." % path, file=sys.stderr)
        return raw.decode("cp1252", errors="replace")


def verdict(i, answer):
    """('correct', norm), ('wrong', None), or a reason it was not checked."""
    if not answer.strip():
        return "no answer", None
    if normalize(i, answer) is None:
        return "can't read that. " + HINTS[i], None
    norm = check(i, answer)
    return ("correct", norm) if norm else ("wrong", None)


def from_file(path):
    lines = read_answers(path).splitlines()
    lines = (lines + [""] * len(QUESTIONS))[:len(QUESTIONS)]
    right = []
    for i, answer in enumerate(lines):
        word, norm = verdict(i, answer)
        print("Q%d: %s" % (i + 1, word))
        right.append(norm)
    return right


def interactive():
    print("Mahlzeit: %d questions. Press Enter on an empty line to skip one." % len(QUESTIONS))
    right = []
    for i, question in enumerate(QUESTIONS):
        norm = None
        while True:
            try:
                answer = input("\nQ%d. %s\n> " % (i + 1, question))
            except EOFError:
                print()
                return None
            if not answer.strip():
                print("Skipped.")
                break
            word, norm = verdict(i, answer)
            if norm:
                print("Correct.")
                break
            if word == "wrong":
                print("Not right. Try again, or press Enter to skip.")
            else:
                print("I can't read that. %s Try again, or press Enter to skip." % HINTS[i])
        right.append(norm)
    return right


def main(argv=None):
    if not hasattr(hashlib, "scrypt"):
        print("This Python has no hashlib.scrypt. Use a Python 3.8+ built with OpenSSL 1.1 "
              "or newer (python.org, Homebrew and Linux distributions all are; Apple's "
              "/usr/bin/python3 is not).", file=sys.stderr)
        return 2
    ap = argparse.ArgumentParser(description="Mahlzeit: the incident team's questions.")
    ap.add_argument("--answers", metavar="FILE",
                    help="check FILE, one answer per line in question order")
    args = ap.parse_args(argv)
    try:
        right = from_file(args.answers) if args.answers else interactive()
    except OSError as e:
        print("Can't read %s: %s" % (args.answers, e.strerror or e), file=sys.stderr)
        return 2
    if right is None:
        return 1
    if all(right):
        flag = open_flag(right)
        if flag is None:
            print("All answers check out, but the flag did not decrypt. Tell an organizer.",
                  file=sys.stderr)
            return 3
        print("\nAll %d right. Flag: %s" % (len(QUESTIONS), flag))
        return 0
    print("\n%d of %d right. The flag needs all of them."
          % (sum(1 for r in right if r), len(QUESTIONS)))
    return 1


if __name__ == "__main__":
    sys.exit(main())
