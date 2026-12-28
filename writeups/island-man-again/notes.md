# Come on.. not Island Man again! - misc/forensics, 300 - working ledger

## 2026-12-27 - intake

- Event: idktheCTF 2026.
- Challenge: **Come on.. not Island Man again!**, misc/forensics, 300 points, 135 solves, author zemi.
- Handout: `contracts.pdf` (13,920,338 bytes, 95 pages).
- Description: "Investigate the Epstein contacts PDF for hidden data he may have stored inside."
- Player supplied the confirmed flag and path: `idk{41n7_n0_w4y_th3_b1g_5te1n_c0mm1t3d}`.

## PDF layout

- Metadata: PDF 1.7, creator Draw, producer LibreOffice 25.2.7.2 (X86_64), created 2026-02-01.
- 95 pages, each a scanned page image with an OCR text layer: 92 images 1584x1224 JPEG, last three handwritten pages 1039x1344 JPEG.
- 98 image XObjects, 4,839 StructElem, 5,285 objects, 222 streams. No embedded files (`embfile_count` 0), `/Annots` empty, no JavaScript, no links, XMP only has LibreOffice producer/dates.
- All JPEGs are progressive SOF2 with only APP0/DQT/DHT/SOS; no EXIF/COM, no trailing bytes after FFD9.
- OCR text layer matches the visible names on the redacted pages; page 95 is handwritten gibberish.

## Page 94 clue

- Page 94 (index 93) has five content streams (5281, 5280, 5282, 5283, 5285) and an extra `/helv` Helvetica font (5284).
- Stream 5283 draws a white box over a redaction bar; stream 5285 draws `[<584f525f4b455920474849534c41494e45>]TJ` = `XOR_KEY GHISLAINE` in black.
- Page text layer: `XOR_KEY GHISLAINE`.

## Trailer comment

- At the end of the file, after `trailer` and `startxref 13814282`, before `%%EOF`:
  `% /Hidden (343c262121222c2229263a2d3c23337d7c)`
- Hex decode: 17 bytes `34 3c 26 21 21 22 2c 22 29 26 3a 2d 3c 23 33 7d 7c`.
- XOR with repeating key `GHISLAINE` -> `stormcellardoor42`.

## Appended blob

- After `%%EOF`: newline `0a`, then 133 more bytes starting `8c 0d 04 09 03 0a 5f 3a 16 6d b6 ba 82 98 ff d2 74 01 48 4a ...` (134 bytes after the marker including the newline).
- Tried direct XOR / add / sub with GHISLAINE, stormcellardoor42, MD5/SHA1/SHA256/SHA512 digests and hex forms, RC4, zlib/gzip headers, bit shifts: no readable output. It is not raw XOR ciphertext.
- First byte after the newline, `0x8c`, is an OpenPGP old-format packet header: tag 3 (Symmetric-Key Encrypted Session Key Packet), length 0x0d = 13 bytes: `04 09 03 0a 5f 3a 16 6d b6 ba 82 98 ff` (version 4, AES-256, iterated+salted S2K, SHA-512, salt, count). Next byte `0xd2` is a new-format tag 18 packet (SEIPD).
- `gpg --batch --pinentry-mode loopback --passphrase stormcellardoor42 --decrypt hidden.gpg`:
  `gpg: AES256.CFB encrypted data`, `gpg: encrypted with 1 passphrase` ->
  `vqx{96a2_a5_j9l_gu8_o6t_0gr6a_p5zz6g8q}`.
- Note: gpg must get the blob starting at 0x8c; starting at the newline gives "no valid OpenPGP data found". Under MSYS gpg, use a GNUPGHOME without a drive-letter/backslash path.

## ROT13 + ROT5

- ROT13 letters: v->i, q->d, x->k; ROT5 digits: 9->4, 6->1, 2->7, 5->0, 8->3, 0->5.
- `vqx{96a2_a5_j9l_gu8_o6t_0gr6a_p5zz6g8q}` -> `idk{41n7_n0_w4y_th3_b1g_5te1n_c0mm1t3d}`.
- Matches the player's flag.

## Artifacts

- `solve/island-man-again/solve.py`: extracts the key from page text, XORs /Hidden, slices the OpenPGP blob, runs gpg, applies ROT13/ROT5, verifies the flag.
- `work/island-man-again/scr/`: `inspect_pdf.py`, `scan1.py`, `scan_images.py`, `jpeg_segments.py`, `hidden_text_scan.py`, `structure_scan.py`, `probe.py` (stage transcripts), `make_evidence.py` (log -> terminal render -> highlighted PNG), `make_chain.py`.
- `work/island-man-again/out/`: `hidden.gpg`, `decrypted.txt`, `page94_180.png`, `page94_crop.png`, `inspect.log`, `trailer.log`, `gpg.log`, `rot.log`, `run.log`, `solve_run.txt`, `*_raw.png` renders.
- `writeups/island-man-again/assets/`: `01-challenge.png`, `02-page94-clue.png`, `03-inspect.png`, `04-trailer.png`, `05-gpg.png`, `06-rot.png`, `07-chain.png`, `08-solver.png`, `raw/`.

## Status

- [x] PDF structure and images scanned, page 94 clue found
- [x] trailer comment XOR -> passphrase
- [x] OpenPGP blob decrypted with gpg -> vqx{...}
- [x] ROT13/ROT5 -> flag, verified
- [x] write-up, notes, solver, figures
