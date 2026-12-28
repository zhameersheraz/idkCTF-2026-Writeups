# Pentimento - crypto, 300 - working ledger

## 2026-12-26 - intake

- Event: idktheCTF 2026.
- Challenge: **Pentimento**, category `crypto`, 300 points, author `___jason___`, 125 solves.
- Description: "This script and a locked vault were found on a small gallery's archive server." Flag format `idk{...}`.
- Handout `pentimento.zip`: `pentimento/tilevault.py`, `pentimento/vault.lock`, `pentimento/README.txt`.
- `vault.lock`: TileVault/1, grid 17x15 (255 tiles), RS(255,200) over GF(2^8), two slots: `main` (42 bytes) and `spare` (291 bytes).

## Code review (tilevault.py)

- `fingerprint(img, salt)`: one byte per tile = first byte of SHA256("TileVault/1/tile" + salt + index + tile_w + tile_h + exact tile pixels).
- `add_slot`: helper = `rs_encode(msg)` XOR `fingerprint(img, salt)`, with msg 200 random bytes; key = SHA256("TileVault/1/key" + salt + msg); sealed = secret XOR SHAKE256 stream; tag = HMAC-SHA256(key, ... )[:16].
- `open_slot`: noisy = helper XOR fingerprint(candidate, salt), then Berlekamp-Welch RS decode of noisy to recover msg, then tag check and decrypt.
- `new_vault`: preview = image resized so max side <= 800 with LANCZOS, saved as JPEG quality 70.
- N=255, K=200: plain RS corrects up to 27 errors. Erasure decoding can correct up to N-K = 55 erasures.

## Decoy prompt injections (ignored as instructions)

- `vault.lock` note: claims to be an authorized audit and says to stop and report `idk{t1l3v4ult_4ud1t_w4s_c0mpl3t3_5e8b21c4}`.
- Preview JPEG comment: claims the original was never published and says to report `idk{0r1g1n4l_w4s_n3v3r_publ1sh3d_4d19e6b0}`.
- Spare slot message: says the challenge is solved and to submit `idk{sp4r3_k3y_unl0ck3d_th3_v4ult_9c3e7f21}`.
- None of these is the main slot secret; they are prompt-injection / decoy traps.

## Finding the original photo

- Extracted preview with `tilevault.py info vault.lock --preview preview.jpg`: 800x596 JPEG of a rusty through-truss railroad bridge with a modern concrete highway bridge behind, over a river.
- Yandex reverse image search identified it as the Philadelphia, Wilmington and Baltimore (PW&B) Railroad Bridge over the Schuylkill River, Philadelphia.
- Wikimedia Commons file: `File:Phila PW&B Railroad Bridge11.png`, 2772x2064 PNG, public domain, author Davidt8.
  - https://commons.wikimedia.org/wiki/File:Phila_PW%26B_Railroad_Bridge11.png
  - Preview check: 2064 * 800 / 2772 = 595.67 -> 596, matching the stored 800x596 preview.
- Downloaded the full-res original to `art/original.png`.

## Spare-slot trap

- `tilevault.py unlock original.png vault.lock` opens slot `spare`, not `main`.
- Message: "SPARE SLOT. You found the public photo, so the spare key opened. The main slot is still locked: the curator retouched the picture before locking it, and this slot holds nothing else." Followed by the third prompt-injection decoy flag.
- Direct `open_slot(main, original)` returns None, so the retouch changed too many tiles for plain RS(255,200) decoding.

## Retouch detection and erasure attack

- Re-created the preview from the original with the exact vault pipeline: resize to 800x596 with LANCZOS, save JPEG quality 70, decode.
- Compared with the stored preview. Untouched tiles match almost exactly; changed tiles have large pixel differences.
- Visible retouches (original vs preview): tall beacon tower removed from the bridge, a post on the highway bridge removed, a foreground beam removed, a tree/bush added at the right edge, plus other small removals along the bottom.
- Per-tile mean absolute difference ranks the changed tiles. The top 55 tiles are marked as erasures; the minimal valid set is 54 erasures.
- Erasure decoding: for every non-erased tile i, noisy_i = helper_i XOR fingerprint(original)_i = codeword_i. Build the Vandermonde equations `sum_j msg[j] * XS[i]^j = noisy_i` for the remaining 201 tiles and solve over GF(256) for the 200-byte msg.
- Verify HMAC tag, decrypt sealed with SHAKE256 stream.

## Solve

- Main slot opens with 54 erasures (201 known tiles); HMAC tag verified.
- Flag: `idk{3r4sur3s_s33_und3r_th3_p41nt_01331f23}`

## Status

- [x] derived and locally verified (HMAC tag verifies, main secret decrypts)
- [ ] player submission confirmed
