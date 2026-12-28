#!/usr/bin/env python3
"""esrever (idktheCTF, misc 100) - Atbash decode.

The description is written backwards:
    ".desrever fo dnik siht ton tub ,desrever s'ti"
reads "it's reversed, but not this kind of reversed." So ciphertext.txt is not
string-reversed; it is alphabet-reversed (Atbash: a<->z, b<->y, ...).

ciphertext.txt:
    rwp{Z_g0_A_4mw_a_G0_z_yu0wvu3u75yuzv9yzy3u738483y200wux71y30742}
"""

from pathlib import Path

HERE = Path(__file__).resolve().parent


def atbash(text: str) -> str:
    out = []
    for ch in text:
        if "a" <= ch <= "z":
            out.append(chr(ord("z") - (ord(ch) - ord("a"))))
        elif "A" <= ch <= "Z":
            out.append(chr(ord("Z") - (ord(ch) - ord("A"))))
        else:
            out.append(ch)
    return "".join(out)


def main() -> None:
    ciphertext = (HERE / "ciphertext.txt").read_text(encoding="utf-8").strip()
    description = ".desrever fo dnik siht ton tub ,desrever s'ti"

    print("description reversed:", description[::-1])
    print("ciphertext:", ciphertext)
    flag = atbash(ciphertext)
    print("atbash:", flag)
    assert flag.startswith("idk{") and flag.endswith("}")
    print("flag:", flag)


if __name__ == "__main__":
    main()
