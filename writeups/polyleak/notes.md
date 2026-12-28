# Polyleak - crypto, 200 - working ledger

## 2026-12-28 - intake

- Event: idktheCTF 2026.
- Challenge: **Polyleak**, crypto, 200 points, 62 solves, author pork_roast/Highest-Climber.
- Handouts: `generate.py` and `output.txt` (15 lines: N, ciphertext, a..i, leak1..leak3, modulus).
- Description: "Håstad needs several ciphertexts, and Bleichenbacher needs a million queries. Everywhere I search, three leaks are not enough. Can you prove that they are?"
- Flag recovered locally: `idk{7h3S3_tHR33_L3ak5_4rE_En0u6h!?_385690a87949f27c407b51827a9e}`.

## Numbers

- N: 2048 bits.
- ciphertext = x^65537 mod N.
- modulus p: 1025 bits, prime, unrelated to N (`gcd(p, N) = 1`).
- a..i: nine 64-bit random coefficients.
- x = int.from_bytes(flag + secrets.token_bytes(128 - len(flag)), "big"), so x is 128 bytes.
- y and z: random 1024-bit values from `random(1024)`.
- Flag is 64 bytes; padding is 64 bytes.
- Padding starts `8fa8cc12d5f8e7f6e126a62885e4e31f`.

## Equations

```
leak1 = a*x^4 + b*y^4 + c*x^3*y           (mod p)
leak2 = d*x^3 + e*y^3 + f*x^2*z           (mod p)
leak3 = g*z^2 + h*x*y + i*y^2             (mod p)
ciphertext = x^65537 mod N
```

- leak2 is linear in z: `z = (leak2 - d*x^3 - e*y^3) * (f*x^2)^-1 mod p`.
- Substitute into leak3 and clear `(f*x^2)^2`:
  - `E1(x,y) = a*x^4 + b*y^4 + c*x^3*y - leak1`
  - `E2(x,y) = g*(leak2 - d*x^3 - e*y^3)^2 + (h*x*y + i*y^2 - leak3)*(f*x^2)^2`
- deg_y(E1) = 4, deg_y(E2) = 6, so `R(x) = Res_y(E1, E2)` has degree 24.
- Evaluated R at 60 small x values via a 10x10 Sylvester determinant; 25 points interpolate degree 24; 35/35 extra points match.

## Roots and RSA

- R has 3 roots in GF(p):
  - 0x1fe7d04112ab33e7... (1021 bits), rsa=no
  - 0x69646b7b37683353... (1023 bits), rsa=YES
  - 0xb986e036e0fad1ac... (1024 bits), rsa=no
- Winning x is 128 bytes: `flag` (64 bytes) + 64 random padding bytes.
- Lifted y = 0x802bbbeac4fcfd7a..., z = 0x83ce65f3cc2db66a...
- With that (x, y, z), leak1, leak2 and leak3 all evaluate to the published values.
- Solver time: about 15 s, standard library only.

## Failed attempts / detours

- Håstad: needs several ciphertexts of the same message with a small e; here e = 65537 and there is one ciphertext.
- Bleichenbacher: needs a padding oracle; none is provided.
- Factoring N: 2048-bit semiprime; FactorDB API returns status C (composite), listing only N itself (no nontrivial factor).
- Trying to solve leak2 or leak3 alone leaves too many unknowns.
- Assumed degree 24 meant up to 24 roots; in GF(p) there are only 3.
- SymPy `factor_list` over GF(p) raised `OverflowError: int too large to convert to float` because `gf_random` calls `random.uniform(0, p)` with a 1025-bit p. Switched to SageMathCell and a custom gcd/Cantor-Zassenhaus root finder.

## Online tools

- SageMathCell (`https://sagecell.sagemath.org/`): online Sage cell runs the elimination, resultant, roots and RSA check.
  - `R.<x> = PolynomialRing(GF(p)); S.<y> = PolynomialRing(R); X = S(x)`
  - `E1.resultant(E2)` over `GF(p)[x]` works; `E1.resultant(E2, y)` in `GF(p)[x,y]` raises NotImplementedError for characteristic > 2^29.
  - Output: degree 24, 3 roots in GF(p), RSA root 0x69646b7b37683353..., bytes 128 = flag 64 + padding 64, FLAG line.
  - Screenshot: `assets/03-sagecell.png`; code: `work/polyleak/scr/sage_polyleak.sage`; output: `work/polyleak/out/sagecell_output.txt`.
- CyberChef (`https://gchq.github.io/CyberChef/`): `From Hex` on the 256 hex characters of the winning 128-byte root.
  - Output starts with the flag, then 64 random padding bytes.
  - Screenshot: `assets/05-cyberchef.png`; URL in `work/polyleak/out/cc_url.txt`.

## Artifacts

- `solve/polyleak/solve.py`: self-contained solver, reads `solve/polyleak/output.txt`.
- `solve/polyleak/output.txt`, `solve/polyleak/generate.py`: copies of the handouts.
- `work/polyleak/scr/make_figs.py`: builds all six figures.
- `work/polyleak/scr/sage_polyleak.sage`: SageMathCell script.
- `work/polyleak/out/run.log`: solver transcript used for the terminal render.
- `work/polyleak/out/solve_raw.txt`: raw solver output.
- `work/polyleak/out/sagecell_output.txt`: SageMathCell output.
- `work/polyleak/out/x.hex`: winning root as 128 bytes of hex.
- `work/polyleak/out/cc_url.txt`: CyberChef recipe URL.

## Status

- [x] parsed handout and identified the three-equation system
- [x] eliminated z and built the degree-24 resultant
- [x] recovered roots in GF(p), matched RSA, lifted y and z
- [x] decoded 64-byte flag + 64-byte padding
- [x] SageMathCell online run, CyberChef decode, solver terminal render
- [x] write-up, notes, README/CONTEXT/challenges.json updated
