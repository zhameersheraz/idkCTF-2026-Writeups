# Octs are fun! - crypto, 200 - working ledger

## 2026-12-26 - intake

- Event: idktheCTF 2026.
- Challenge: **Octs are fun!**, category `crypto`, 200 points, author `Halo_1`, 190 solves.
- Description: Alice and Bob rebuilt Diffie-Hellman on the octonions mod p (8 dimensions,
  non-commutative, non-associative). Handout `octonion-dh.zip`: `description.txt`, `chall.py`, `output.txt`.
- `output.txt`: p (263-bit prime), g, A, B (8 coefficients each), ct (hex).

## Code review (chall.py)

- `o_mul` is the Cayley-Dickson octonion product (quaternions as pairs); `o_pow` is square-and-multiply.
- `A = g^a`, `B = g^b`, `shared = B^a = A^b` (asserted), `keystream = shake_256(sha256(",".join(map(str, shared)))).digest(len(ct))`,
  `ct = flag XOR keystream`.

## Attempts

- Norm trick: norm(x*y) = norm(x)*norm(y), so norm(g^a) = norm(g)^a. But norm(g) mod p = 1
  (norm(A) = norm(B) = 1 as well) -> gives nothing.
- Powers of one element are associative (Artin): check g^2 = t*g - 1 with t = 2*g[0] mod p -> holds.
  Discriminant t^2 - 4 is a non-residue mod p -> F_p[g] = F_{p^2}; A and B both lie in F_p[g]
  (checked: A = alpha + beta*g).
- Order of g: divides p^2 - 1; computed ord(g) = p + 1.
- p + 1 factored with FactorDB (factordb.com, status FF) into 15 small primes:
  2, 108947, 118171, 119699, 216641, 276323, 372871, 644257, 667549, 670379, 688531, 765659,
  862219, 883577, 1018091. B-smooth -> Pohlig-Hellman + BSGS in F_p[g].

## Solve

- a = dlog_g(A), b = dlog_g(B) mod (p+1) via Pohlig-Hellman + BSGS (max prime 1018091).
- shared = B^a = A^b (checked equal), keystream from sha256/shake_256, XOR with ct.
- Flag: `idk{0ct_s0_F4nny_1t_w@s_e4sy_e4sy_r1ght}`

## Status

- [x] derived and locally verified (shared == A^b == B^a)
- [ ] player submission confirmed
