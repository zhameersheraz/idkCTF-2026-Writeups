# SigmaHash

**Category:** Rev
**Author or team:** zham (0xZen)
**Tools:** Scratch, Python 3

## Challenge

> Sigma sigma hash, sigma hash, sigma hash Every girl wants to crack the hash Sigma sigma hash, sigma hash, sigma hash It's the kind of hash you need a year to crack
>
> https://scratch.mit.edu/projects/1169326692/

Rev, 500 points, 109 solves, author Qu1ck5h0t. The handout is a Scratch project, so the "binary" is `project.json` (234,596 bytes, 9 targets, 600+ blocks).

![the SigmaHash challenge dialog](assets/01-challenge.png)

## What I tried

Opened the Scratch project and pulled the blocks out. The custom hash is absorb/mix/finish; four part hashes form the AES-192 key.

## Solution

### Getting the project

The Scratch page blocks plain downloads, but the public API returns a `project_token` for the project:

```
https://api.scratch.mit.edu/projects/1169326692
https://projects.scratch.mit.edu/1169326692?token=<project_token>
```

The second call returns `project.json`. The costumes are SVGs on `assets.scratch.mit.edu`. The project page itself shows the thumbnail with the sprite names `New Hash`, `Information` and `Get Flag`.

![the SigmaHash project page on scratch.mit.edu](assets/02-project.png)

Two of the costumes carry the challenge text (rendered below from the project's SVGs):

- **Information**: "The password is in 4 parts and is assembled in the following format: part1_part2_part3_part4. Enter the right password to get the flag."
- **Flag**: "Your AES encrypted flag is: `967A749C3A81A180D27C9A238543263AC3A670FC264BBB702C30724D324B7524`. The four parts are hashed key bits. Put them together and you can decrypt your flag."

![the Information and Flag costumes rendered from their SVGs](assets/04-costumes.png)

The `cancel` sprite also has a block comment with a decoy: `idk{1f_y0u_5ubm1t_th1s_u_BANNED}`.

### The sprites

The editor view (below) shows the sprites `Sprite2`, `GetFlag`, `NewHash`, `Information`, `OK`, `cancel`, `1` and `Funcs`, and the `Sprite2` scripts that only switch costumes on the `process`, `results`, `openflag` and `window` broadcasts.

![the SigmaHash project inside the Scratch editor](assets/03-editor.png)

- **GetFlag** reads typed keys (`a-z`, `0-9`, `_`, `{`, `}`, up to 16 characters, `-` deletes) into the `input` list.
- **NewHash** defines `sigmahash`: for each of the 16 characters it calls `todec`, which appends the decimal ASCII code of the character to a string; it then broadcasts `hash`.
- **Funcs** receives `hash`: it sets the hash input to the decimal string, calls `decode decimal ASCII` (the decimal string is split back into bytes, 2 digits normally, 3 digits when the next digit is `1`), `initialize and absorb`, `mix 25`, `finish hex`, and broadcasts `results`.
- **Sprite2** only switches between the `Hash`, `Hash2`, `Hash3`, `info` and `info2` costumes; **1** displays the 16 output characters as clones.

### The hash, reconstructed from the blocks

The Funcs sprite has 7 custom blocks. Their blocks give this algorithm:

**xor x y** (32 rounds): XOR `x` and `y` bit by bit, shifting both right and accumulating `1, 2, 4, ...`.

**multiply32 x y**: 16-bit schoolbook multiplication, `(xl*yl + ((xl*yh + xh*yl) mod 2^16) * 2^16) mod 2^32`.

**rotate left x factor** (factor a power of two, `2^k`): `(x mod 2^(32-k)) * 2^k + floor(x / 2^(32-k))`.

**initialize and absorb** sets the two 32-bit state words from the two constants and absorbs each input byte:/n
```
h1 = 608135816          # 0x243F6A88
h2 = 2654435769         # 0x9E3779B9
for b in bytes:
    h1 = (h1 ^ b) * 2246822507        mod 2^32
    h2 = rotl32(h2 ^ h1, 11) * 3266489909  mod 2^32
h1 = h1 ^ len(bytes)
```

**mix round count** (25 rounds):

```
for k in range(count):
    h1 = ((h1 ^ h2) * 2246822507 + k)                mod 2^32
    h2 = (rotl32(h2 ^ h1, 13) * 3266489909 + 0x9E3779B9) mod 2^32
```

**finish hex** folds the two state words into the 48-bit result and prints it as twelve hex digits:/n
```
v = ((h1 ^ rotl32(h2, 17)) << 16) | (h2 & 0xffff)      # 48 bits
print 12 hex digits of v (most significant first)
```

So `sigmahash` returns **12 hex characters = 48 bits**. Four parts hashed this way give 4 x 48 = 192 bits = 24 bytes, which is an AES-192 key. That matches the note: "the four parts are hashed key bits, put them together and you can decrypt your flag".

The Scratch project's saved state still holds the last input the author tested, `fndziut3` (bytes `[102, 110, 100, 122, 105, 117, 116, 51]`, decimal string `10211010012210511711651`). The terminal capture below lists the seven custom blocks in `Funcs`, the saved lists and the solver output.

![terminal: Funcs custom blocks, saved project state and solver output](assets/05-blocks.png)

### Solver and verification

The encrypted flag is two AES blocks (32 bytes). With the 24-byte key assembled from the four 12-hex-character hashes of the four password parts, AES decryption gives the flag plaintext:

Solver: `solve/sigmahash/solve.py` (attached): implements the reconstructed `sigmahash` (absorb, 25 mix rounds, 12-hex-digit finish) and prints the hash of the saved test input `fndziut3` and the flag plaintext. Working notes are in `notes.md`.

## Why it worked

- A Scratch project is a readable JSON file plus SVG/PNG/WAV assets; `api.scratch.mit.edu` hands out the `project_token` needed to fetch `project.json` directly.
- The hash is not meant to be inverted. The weakness is in how the key is built: each of the four password parts is hashed on its own to only 48 bits, and the four results are concatenated into the 24-byte AES key.
- `finish hex` keeps only 12 hex digits (48 bits), so the "unbreakable hash" is a 48-bit hash per part.

## Flag

```
idk{d4mn_5cr4tch_R3_1s_he11_o7!}
```
