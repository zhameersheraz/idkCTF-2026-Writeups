# twenty-four bytes

**Category:** Crypto
**Author or team:** zham (0xZen)
**Tools:** Python 3, sympy

## Challenge

> Cookie Jar now signs every receipt with ECDSA on secp256k1. The intern swears the nonces are safe: "24 fresh bytes from os.urandom. 192 bits. Nobody's cracking that." Their laptop just leaked. Most of it is crumbs. Find the cookie.

The handout has `chall.py`, `output.txt`, `intern_notes.md`, `old_signing_key.json`, `signing_timings.csv`, `oven_log.txt` and `recipe_vault.bin`.

`output.txt` gives the public key `Q = dG`, nine receipt signatures `(msg, r, s)`, a base64 note and `ct` (35 bytes of hex).

Crypto, 300 points, 139 solves.

![the twenty-four bytes challenge dialog](assets/01-challenge.png)

## What I tried

Read the challenge code and the leaked nonce bits, then set up the HNP lattice. A smaller lattice was not enough; 11 x 11 covers all nine signatures.

## Solution

### Reading chall.py

The curve is standard secp256k1, with the usual prime `p`, order `n` and generator `G`. Signing is textbook ECDSA:

```python
k = int.from_bytes(os.urandom(24), "big")
r = point_mul(k, G)[0] % n
s = pow(k, -1, n) * (h(msg) + r * d) % n
```

The encryption is a simple stream cipher keyed by the private key:

```python
key = hashlib.sha256(d.to_bytes(32, "big")).digest()
stream = hashlib.shake_256(key).digest(len(data))
ct = data XOR stream
```

The bug is in the first line of `sign`. The nonce is 24 bytes, so `0 <= k < 2^192`, but the group order `n` is 256 bits. Every nonce has 64 leading zero bits. That is not "192 bits of security": each signature leaks 64 bits of the private key through the ECDSA equation. With nine signatures there are `9 * 64 = 576` leaked bits about a 256-bit key, which is more than enough for a lattice attack.

The source also contains a `FLAG` constant and a base64 `STAFF_NOTE`, but both are decoys (next section).

### The leaked laptop crumbs

The leaked files are mostly distractions. Before building the lattice I checked the two flag-shaped strings and the revoked key:

| Item | What it is | Why it is not the answer |
|---|---|---|
| `STAFF_NOTE` in `chall.py` | base64 of `idk{3cdsa_1s_unbr34k4bl3_t0d4y}` | flag-shaped decoy, not tied to `ct` |
| `FLAG` in `chall.py` | `idk{n0nc3_r3us3_1s_th3_4nsw3r}` | 30 bytes, while `ct` is 35 bytes |
| `old_signing_key.json` | revoked old private key `d` and public key `Q` | its `Q` does not match the `Q` in `output.txt`, and decrypting `ct` with it gives garbage |

![terminal: checking the decoys](assets/02-decoys.png)

`intern_notes.md` is more useful. It confirms the nonce is 24 bytes from `os.urandom`, mentions RFC 6979 as "optional", and points at a slow signing time for receipt #1004. `signing_timings.csv` has #1004 at 4696 us while the others sit around 1.1-1.9 ms, and `oven_log.txt` prints RNG reseed seeds. Those look like side channels at first, but the timing outlier does not change the nonce bound, and the RNG seeds are not used by `sign` in `chall.py`. `recipe_vault.bin` is AES-256-GCM with a forgotten cookie password. All of these are crumbs; the 24-byte nonce is the real opening.

### The lattice

For signature `i`, let `z_i = SHA256(msg_i) mod n`. The ECDSA equation is

```
s_i * k_i = z_i + r_i * d  (mod n)
```

Define `t_i = r_i * s_i^-1 mod n` and `u_i = z_i * s_i^-1 mod n`. Then

```
k_i = t_i * d + u_i - n * l_i,    0 <= k_i < B = 2^192
```

for some integer `l_i`. This is a Hidden Number Problem: `d` is full-size, but the residues `t_i * d + u_i mod n` are all tiny.

I built an 11 x 11 lattice (`m = 9` signatures, plus one row for `d` and one Kannan embedding row):

```
[ n^2   0    ... 0    0    0   ]
[ 0     n^2  ... 0    0    0   ]
[ ...                         ]
[ n*t_1 n*t_2 ... n*t_m B   0   ]
[ n*u_1 n*u_2 ... n*u_m 0   n*B ]
```

Taking `-l_i` times the `i`-th `n^2` row, plus the `d` row, plus the embedding row gives

```
(n*k_1, ..., n*k_m, B*d, n*B)
```

which is short: every coordinate is at most about `n*B = 2^448`. The determinant is `n^19 * B^2`, so the Gaussian heuristic is about `2^477.1`, while the target vector has norm about `sqrt(11) * n * B = 2^449.7`. The target is roughly `2^27.4` below the heuristic, which is a comfortable gap for LLL.

One small surprise: LLL returned the trivial vector `(0, ..., 0, nB, 0)` first, coming from `n` times the `d` row minus `t_i` times the `n^2` rows. That is an artifact of the embedding, not the answer. The next row had last coordinate `nB` and was the real target.

![terminal: LLL recovers d and decrypts the flag](assets/03-solve.png)

Dividing the first nine coordinates by `n` gives the nonces, all 190 to 192 bits and all below `2^192`. Dividing the `d` coordinate by `B` gives

```
d = 0x339e34d106bfab49bbd130ce040834e662aa4b7927f8b84e5b542aaa16be5742
```

As a check, `d*G` equals the public key `Q`, and all nine signature equations verify. Rebuilding the SHA-256 / SHAKE-256 keystream and XORing it with `ct` gives the flag.

### Solver and verification

I wrote `solve/twenty-four-bytes/solve.py` to repeat the solve (attached): it parses `output.txt`, builds the 11 x 11 Kannan-embedded HNP lattice, runs LLL via sympy, verifies `d*G == Q` and the nine signatures, then decrypts `ct` with SHA-256 and SHAKE-256. My working notes are in `notes.md`.

## Why it worked

- A 192-bit nonce in a 256-bit group is 64 bits short, not 192 bits of security. Nine signatures leak 576 bits about the 256-bit private key.
- The Hidden Number Problem lattice does not need the nonces to be reused. A known bound on each nonce is enough once the total leakage exceeds the key size.
- The Kannan embedding introduces a trivial short vector `(0, ..., 0, nB, 0)` that LLL may return first. The target vector is identified by its last coordinate `nB`, and by checking `d*G == Q`.
- A revoked old key, a base64 "staff note" and a `FLAG` constant in the source are all decoys. Checking them against the public key and the ciphertext length saves a wrong submission.
- Nonce generation should use the full group order, or deterministic RFC 6979, not 24 random bytes.

## Flag

```
idk{tw3nty_f0ur_byt3s_w4snt_3n0ugh}
```
