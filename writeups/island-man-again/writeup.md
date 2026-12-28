# Come on.. not Island Man again!

**Category:** Forensics
**Author or team:** zham (0xZen)
**Tools:** Python 3, gpg

## Challenge

> Investigate the Epstein contacts PDF for hidden data he may have stored inside.

Misc/forensics, 300 points, 135 solves, author zemi. The handout is `contracts.pdf`, 13,920,338 bytes and 95 pages. The metadata says PDF 1.7, creator Draw, producer LibreOffice 25.2.7.2 (X86_64), created 2026-02-01.

![the Come on.. not Island Man again! challenge dialog](assets/01-challenge.png)

## What I tried

Searched the 95-page PDF for text and hidden data. Page 94 carries the XOR key, the trailer comment the passphrase and an appended OpenPGP blob.

## Solution

### Inside the PDF

The 95 pages are scanned page images with an OCR text layer on top: 92 images are 1584x1224 JPEGs and the last three handwritten pages are 1039x1344 JPEGs. The file has 98 image XObjects, 4,839 structure elements and 5,285 objects. There are no embedded files, no annotations (`/Annots` is empty), no JavaScript, no links, and no XMP fields beyond the LibreOffice metadata.

I extracted all 98 image streams and checked their JPEG segments: every one is a plain progressive JPEG (SOF2) with only APP0, DQT, DHT and SOS markers, no EXIF or COM segments and no bytes after the EOI marker. The OCR text layer matches the names visible on the redacted pages, so the text layer does not leak the redacted names.

The first anomaly is page 94. Unlike the other pages it has five content streams and an extra Helvetica font, and its text layer contains a line that is not part of the scan:

```
XOR_KEY GHISLAINE
```

The page has a white box drawn over one of the redaction bars, with that text in black. That is the key for the next layer.

![page 94: the white box over a redaction bar reads XOR_KEY GHISLAINE](assets/02-page94-clue.png)

The same text is in the page text layer and in the extra content stream (stream 5285, drawn with the added Helvetica font). The page also differs from the other 94 pages in having five content streams instead of one.

![terminal: PDF inspection, page 94 has five content streams and the text layer ends with XOR_KEY GHISLAINE](assets/03-inspect.png)

### The trailer comment

At the end of the file, after the trailer and `startxref`, there is a PDF comment right before `%%EOF`:

```
% /Hidden (343c262121222c2229263a2d3c23337d7c)
%%EOF
```

The comment holds 17 bytes of hex. XORing them with the page 94 key `GHISLAINE` as a repeating key gives the passphrase:

```
343c262121222c2229263a2d3c23337d7c  XOR  GHISLAINE  ->  stormcellardoor42
```

![terminal: the trailer comment /Hidden (hex) and its XOR with GHISLAINE giving stormcellardoor42](assets/04-trailer.png)

XORing the bytes after `%%EOF` directly with `GHISLAINE` or with `stormcellardoor42` gives random-looking bytes, so the appended data is not a plain XOR ciphertext.

### The appended OpenPGP blob

Immediately after `%%EOF` there is a newline (`0x0a`) followed by 133 more bytes:

```
0a 8c 0d 04 09 03 0a 5f 3a 16 6d b6 ba 82 98 ff d2 74 01 48 4a ...
```

Starting at the `0x8c` byte, this is an OpenPGP message. `0x8c` is an old-format packet header with tag 3 (Symmetric-Key Encrypted Session Key Packet) and a 13-byte body (`04 09 03 0a ...`: version 4, AES-256, iterated and salted S2K), followed at `0xd2` by a new-format tag 18 packet (Symmetric-Key Encrypted Integrity Protected Data). `gpg` identifies it as AES256.CFB encrypted data with one passphrase.

The passphrase from the trailer comment decrypts it:

```
$ gpg --batch --pinentry-mode loopback --passphrase stormcellardoor42 --decrypt hidden.gpg
vqx{96a2_a5_j9l_gu8_o6t_0gr6a_p5zz6g8q}
```

The blob has to start at `0x8c`, not at the newline after `%%EOF`; starting at the newline gives `gpg: no valid OpenPGP data found`.

![terminal: the 133-byte OpenPGP blob after %%EOF, gpg reports AES256.CFB and prints vqx{...}](assets/05-gpg.png)

### ROT13 + ROT5

The plaintext is still encoded: `vqx{...}` becomes `idk{...}` under ROT13 on letters, and the digits are shifted by ROT5 (9 to 4, 6 to 1, 2 to 7, 5 to 0, 8 to 3, 0 to 5). The result is the flag.

![terminal: ROT13 on letters and ROT5 on digits turn vqx{...} into idk{...}](assets/06-rot.png)

![the solve chain: trailer comment, passphrase, OpenPGP blob, ROT13/ROT5, flag](assets/07-chain.png)

### Solver and verification

The decoded 64-character string is the flag:

![terminal: solver output, from the XOR passphrase to the decrypted blob and the flag](assets/08-solver.png)

I wrote `solve/island-man-again/solve.py` to repeat the solve (attached): it reads `contracts.pdf`, pulls the XOR key from the page text (`XOR_KEY GHISLAINE`), XORs the `/Hidden` trailer comment to recover `stormcellardoor42`, slices the OpenPGP blob after `%%EOF` starting at `0x8c`, decrypts it with `gpg` in a temporary home using the passphrase, applies ROT13 to letters and ROT5 to digits and checks the flag. My working notes are in `notes.md`.

## Why it worked

- A PDF trailer can carry a plain-text comment before `%%EOF`, and readers ignore bytes appended after `%%EOF`; both are easy places to hide data without breaking the document.
- The page 94 clue is real text in an added content stream, so it also shows up in the OCR text layer even though it is drawn in a white box over a redaction bar.
- A 17-byte hex comment XORed with a 9-byte key is enough to hide a passphrase; the key was visible on the page and the comment was in the trailer.
- The appended blob looked like random bytes until the first byte after the newline was read as an OpenPGP old-format packet header (`0x8c`, tag 3). `gpg` then handled the AES-256 session key and the integrity-protected data packet.
- ROT13 on letters plus ROT5 on digits (ROT18) keeps the `{...}` shape and turns `vqx{...}` into `idk{...}`.

## Flag

```
idk{41n7_n0_w4y_th3_b1g_5te1n_c0mm1t3d}
```
