# twenty-four bytes - crypto, 300 - working ledger

## 2026-12-26 - intake

- Event: idktheCTF 2026.
- Challenge: **twenty-four bytes**, category `crypto`, 300 points, author `Halo`, 139 solves.
- Description: Cookie Jar signs every receipt with ECDSA on secp256k1. The intern used "24 fresh bytes from os.urandom" for the nonces and calls it 192 bits. Their laptop leaked; most of it is crumbs.
- Handouts: `chall.py`, `output.txt`, `intern_notes.md`, `old_signing_key.json`, `signing_timings.csv`, `oven_log.txt`, `recipe_vault.bin`.
- `output.txt`: Q (public key), 9 receipt signatures `(msg, r, s)`, a base64 note, and `ct` (35 bytes hex).

## Code review (chall.py)

- secp256k1: p = 2^256 - 2^32 - 977, n = FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141, standard G.
- `sign`: `k = int.from_bytes(os.urandom(24), "big")`, `r = (kG).x % n`, `s = k^-1 (h(msg) + r*d) mod n`.
- 24 bytes = 192 bits, but n is 256 bits: every nonce has 64 leading zero bits.
- `encrypt`: key = sha256(d as 32 bytes), stream = shake_256(key).digest(len(data)), ct = flag XOR stream.
- `chall.py` also has `FLAG` and `STAFF_NOTE`; both are decoys (see below).

## Crumbs / attempts (none gave the flag)

- `STAFF_NOTE` base64 decodes to `idk{3cdsa_1s_unbr34k4bl3_t0d4y}`. Flag-shaped decoy.
- `chall.py` `FLAG` is 30 bytes, while `ct` is 35 bytes, so it cannot be the encrypted flag. Decoy.
- `old_signing_key.json` is revoked; its Q does not match the Q in `output.txt`, and decrypting `ct` with its d gives garbage.
- `intern_notes.md` confirms the 24-byte nonce bug, mentions the old key, the AES-GCM vault, #1004's slow signing time, oven RNG reseeds, and RFC 6979.
- `signing_timings.csv` (#1004 at 4696 us vs ~1.1-1.9 ms for the rest), `oven_log.txt` (reseed seeds), and `recipe_vault.bin` (AES-256-GCM) are side paths. The nonce line is the real hint.

## Lattice attack (Hidden Number Problem)

For each signature:

    s_i*k_i = z_i + r_i*d (mod n),  z_i = SHA256(msg_i) mod n
    k_i = t_i*d + u_i - n*l_i,      t_i = r_i/s_i, u_i = z_i/s_i (mod n)

with 0 <= k_i < B = 2^192.

Basis (m+2 = 11 rows, m = 9), with q_i rows, a d row and a Kannan embedding row:

    [ n^2   0    ... 0    0    0   ]
    [ 0     n^2  ... 0    0    0   ]
    [ ...                         ]
    [ n*t_1 n*t_2 ... n*t_m B   0   ]
    [ n*u_1 n*u_2 ... n*u_m 0   n*B ]

Combination `-l_i` times the q_i rows, plus the d row, plus the embedding row:

    (n*k_1, ..., n*k_m, B*d, n*B)

All coordinates are about n*B = 2^448. det = n^(2m+1) * B^2, det^(1/11) ~ 2^477.1,
target norm ~ sqrt(11)*n*B ~ 2^449.7, so the target is ~2^27.4 below the Gaussian heuristic.

LLL (sympy `Matrix.lll(delta=0.99)`) returned the trivial vector (0,...,0,nB,0) first,
from n times the d row minus t_i times the q_i rows. The next row had last coordinate nB
and was the target.

## Solve

- d = 0x339e34d106bfab49bbd130ce040834e662aa4b7927f8b84e5b542aaa16be5742
  = 23347481640131178916777045688090914167671650036012626210175092144393592657730
- Nonce bit lengths: [192, 190, 192, 192, 191, 192, 192, 191, 190], all < 2^192.
- d*G == Q, and all nine signature equations check out.
- Decrypt: key = sha256(d.to_bytes(32, "big")), stream = shake_256(key).digest(35), XOR with ct.
- Flag: `idk{tw3nty_f0ur_byt3s_w4snt_3n0ugh}`

## Status

- [x] derived and locally verified (d*G == Q, all signatures, flag decrypts)
- [ ] player submission confirmed
