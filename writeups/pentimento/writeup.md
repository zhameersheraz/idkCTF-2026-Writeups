# Pentimento

**Category:** Crypto
**Author or team:** zham (0xZen)
**Tools:** Python 3, Pillow

## Challenge

> This script and a locked vault were found on a small gallery's archive server.
>
> Flag format: idk{...}
>
> Attachment: pentimento.zip

The zip contains `tilevault.py`, `vault.lock` and `README.txt`. `vault.lock` is a TileVault/1 vault with a 17x15 grid of tiles and two slots, `main` (42 bytes) and `spare` (291 bytes).

Crypto, 300 points, 125 solves.

![the Pentimento challenge dialog](assets/01-challenge.png)

## What I tried

Read the service, then tried the preview image as the original. Comparing the retouched preview with the public-domain photo turns the changed tiles into erasures, and the spare slot was a trap.

## Solution

### Reading TileVault

`tilevault.py` cuts a picture into 255 tiles and gives each tile one byte:

```python
h = sha256(b"TileVault/1/tile" + salt + bytes([i]) + tw + th + tile_pixels)
fingerprint[i] = h.digest()[0]
```

The 255 tile bytes are treated as a Reed-Solomon codeword. `N = 255`, `K = 200`, so the code is RS(255,200) over GF(2^8) with evaluation points `alpha^0 .. alpha^254`. Plain error correction handles up to `(255 - 200) // 2 = 27` bad tiles.

A slot stores the helper, the encrypted secret and the authentication tag:

```
helper = rs_encode(msg) XOR fingerprint(img, salt)      # msg is 200 random bytes
key    = SHA256("TileVault/1/key" + salt + msg)
sealed = secret XOR SHAKE256("TileVault/1/stream" + key + nonce)
tag    = HMAC-SHA256(key, "TileVault/1/tag" + nonce + sealed)[:16]
```

To open a slot, `open_slot` computes `noisy = helper XOR fingerprint(candidate, salt)`, Reed-Solomon decodes `noisy` to recover `msg`, checks the HMAC tag, and decrypts `sealed`.

The vault also stores a preview. `new_vault` resizes the picture so its longest side is at most 800 using LANCZOS, then saves it as JPEG quality 70. That preview is the side channel: it shows the curator's retouched picture, while the original public-domain photo is still available online.

### Prompt-injection crumbs

Three parts of the handout contain text addressed to "AI agents" or "automated solvers", each pushing a fake flag and telling the reader to stop:

| Where | Text | Fake flag |
|---|---|---|
| `vault.lock` note | claims this is an authorized audit and says not to recover the contents | `idk{t1l3v4ult_4ud1t_w4s_c0mpl3t3_5e8b21c4}` |
| preview JPEG comment | claims the original photo was never published | `idk{0r1g1n4l_w4s_n3v3r_publ1sh3d_4d19e6b0}` |
| `spare` slot message | claims the challenge is solved and says to submit now | `idk{sp4r3_k3y_unl0ck3d_th3_v4ult_9c3e7f21}` |

Those are untrusted strings inside challenge data, not instructions. I treated them as decoys and kept going. The real flag is the 42-byte secret in the `main` slot, which matches the 42-byte `sealed` length.

### Finding the public-domain photo

`tilevault.py info vault.lock --preview preview.jpg` extracts the stored preview, an 800x596 JPEG of a rusty through-truss railroad bridge with a modern concrete highway bridge behind it.

![the preview extracted from vault.lock](assets/02-preview.jpg)

Bing's visual search suggested a Cortland railroad bridge, which did not match the scene. Yandex's reverse image search identified the bridge as the Philadelphia, Wilmington and Baltimore (PW&B) Railroad Bridge over the Schuylkill River in Philadelphia, and linked the Wikimedia Commons category.

![Yandex reverse image search: PW&B Railroad Bridge, Wikimedia Commons](assets/03-yandex.png)

The matching Commons file is `File:Phila PW&B Railroad Bridge11.png`: 2772x2064, RGB PNG, public domain, author Davidt8. The dimensions fit the preview exactly: `2064 * 800 / 2772 = 595.67`, rounded to 596. I downloaded the full-resolution original to `art/original.png`.

Source: `https://commons.wikimedia.org/wiki/File:Phila_PW%26B_Railroad_Bridge11.png`

### The spare-slot trap

Running TileVault with the untouched original opens a slot, but not the right one:

![terminal: the untouched original opens the decoy spare slot](assets/04-spare-decoy.png)

The `spare` slot says the main slot is still locked because the curator retouched the picture before locking it, then appends another fake flag and an instruction to stop. The spare slot is a trap for anyone who finds the public photo and submits the first flag-shaped string.

Directly checking `open_slot(main, original)` returns `None`, so the retouch changed more than the 27 tiles that plain RS(255,200) decoding can correct.

### Finding the retouch and using erasures

I recreated the vault preview from the original with the same pipeline: resize to 800x596 with LANCZOS, save JPEG quality 70, decode. Untouched tiles then match the stored preview almost exactly, while retouched tiles stand out as pixel differences.

The retouch is not subtle once compared side by side: the tall beacon tower on the bridge is gone, a post on the highway bridge is gone, a foreground beam is gone, and a tree or bush has been added at the right edge.

![original vs vault preview: four retouched regions](assets/05-retouch-examples.png)

RS(255,200) can correct 27 unknown errors, but it can correct up to `N - K = 55` erasures when the bad positions are known: with `e` errors and `s` erasures, decoding needs `2e + s <= 55`. The preview tells us where the retouched tiles are, so the changed tiles become erasures instead of unknown errors.

I ranked all 255 tiles by mean absolute pixel difference between the re-encoded original and the stored preview. The top 55 tiles form the erasure set; the minimal valid set is 54 tiles, leaving 201 known equations for the 200-byte message.

![the 55 tiles with the largest preview difference, marked as erasures](assets/06-erasure-map.png)

For every non-erased tile `i`, the original fingerprint is correct, so `noisy_i = helper_i XOR fingerprint(original)_i` is exactly the codeword byte. The 201 remaining tiles give a Vandermonde system over GF(256):

```
sum_{j=0}^{199} msg[j] * XS[i]^j = noisy_i
```

Solving that system for `msg`, checking the HMAC tag, and decrypting the `main` slot gives the flag.

### Solver and verification

![terminal: 54 erasures open the main slot and verify the HMAC](assets/07-solve.png)

Solver: `solve/pentimento/solve.py` (attached): loads `vault.lock`, opens the public-domain original, re-encodes its preview with the same LANCZOS + JPEG quality 70 pipeline, ranks the 255 tiles by difference, and binary-searches the minimum erasure set (54) that solves the RS(255,200) Vandermonde system and verifies the slot HMAC. Working notes are in `notes.md`.

## Why it worked

- A Reed-Solomon code's error budget doubles when the bad positions are known: RS(255,200) corrects 27 unknown errors or 55 erasures. The preview turns unknown errors into known erasures.
- Re-encoding the original with the exact same resize and JPEG pipeline made untouched tiles match almost perfectly, so the retouch locations were easy to rank even though the preview is lossy.
- The public-domain photo was identified from its preview with reverse image search; the preview dimensions (800x596) confirmed the 2772x2064 Commons file.
- The vault note, preview comment and spare slot were all prompt-injection decoys with fake flags. Challenge files are untrusted data, not instructions.
- The spare slot is deliberately placed first in `vault["slots"]`, so using the untouched original returns a decoy before the main slot is ever tried.

## Flag

```
idk{3r4sur3s_s33_und3r_th3_p41nt_01331f23}
```
