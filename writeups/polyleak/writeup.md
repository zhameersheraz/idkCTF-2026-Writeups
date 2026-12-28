# Polyleak

**Category:** Crypto
**Author or team:** zham (0xZen)
**Tools:** Python 3, SageMathCell, CyberChef, FactorDB

## Challenge

> Håstad needs several ciphertexts, and Bleichenbacher needs a million queries. Everywhere I search, three leaks are not enough. Can you prove that they are?

Crypto, 200 points, 62 solves, author pork_roast/Highest-Climber. Two handouts, `generate.py` and `output.txt`.

![the Polyleak challenge dialog](assets/01-challenge.png)

`output.txt` gives a 2048-bit RSA modulus `N`, a ciphertext `ct = x^65537 mod N`, nine 64-bit coefficients `a` to `i`, three leak values, and a 1025-bit prime `modulus`. `generate.py` shows exactly what was computed:

```
leak1 = (a*x^4 + b*y^4 + c*x^3*y) % p
leak2 = (d*x^3 + e*y^3 + f*x^2*z) % p
leak3 = (g*z^2 + h*x*y + i*y^2) % p
ciphertext = pow(x, 65537, N)
```

The unknown `x` is the flag padded to 128 bytes with random bytes, while `y` and `z` are random 1024-bit values. The leak modulus `p` is a separate 1025-bit prime, unrelated to `N` (`gcd(p, N) = 1`). The equations live in `GF(p)`, not modulo `N`. FactorDB returns status `C` for `N`, so the RSA modulus itself is not the opening.

## What I tried

Tried eliminating variables by hand first. leak2 is linear in z; substituting into leak3 and taking the resultant gives a degree-24 polynomial with three roots.

- Håstad's broadcast attack does not apply: there is one RSA ciphertext, not several, and `e = 65537` is not small.
- Bleichenbacher's attack does not apply: the challenge exposes no decryption oracle, so there are no padding queries to make.
- Factoring `N` is not the route: `N` is a 2048-bit semiprime, and FactorDB returns status `C` (composite), listing only `N` itself.
- Solving `leak2` or `leak3` alone does not determine `x`: `leak2` contains both `y^3` and `x^2*z`, and `leak3` is quadratic in `z`.
- Assuming a degree-24 polynomial has 24 roots is wrong: `R` has only three roots in `GF(p)`; the rest of its degree is in higher-degree factors.
- SymPy's generic `factor_list` over `GF(p)` hit `OverflowError` because its random splitting code calls `random.uniform(0, p)` with a 1025-bit `p`. SageMathCell's univariate `roots()` worked, and the local script uses a small gcd plus Cantor-Zassenhaus root finder instead.

## Solution

### Summary and the path that worked

Three equations in three unknowns should have finitely many solutions, and they do. `leak2` is linear in `z`, so `z` can be written in terms of `x` and `y` and substituted into `leak3`. That leaves two polynomial equations in `x` and `y`. Their resultant with respect to `y` is a univariate polynomial `R(x)` of degree 24. `R` has only three roots in `GF(p)`, and exactly one of them satisfies `x^65537 = ct (mod N)`. That root is the 128-byte block containing the flag followed by random padding.

The two named attacks are jokes here. Håstad's broadcast attack needs several ciphertexts of the same message under a small exponent; this challenge has one ciphertext and `e = 65537`. Bleichenbacher's attack needs a padding oracle; there is none. The three leaks are enough because the system has finitely many solutions, and RSA selects the right one.

### The three leaks

The handout uses `random(bits) = (1 << (bits - 1)) | secrets.randbits(bits - 1)`, so `y` and `z` are full 1024-bit values, not small unknowns. `x` is `int.from_bytes(flag + token_bytes(128 - len(flag)), "big")`, so it is exactly 128 bytes with the flag at the start.

The coefficients `a` to `i` are 64 bits each. None of them is zero, and the leading coefficients `b` in `leak1`, `e` in `leak2` and `g` in `leak3` are all invertible modulo `p`. That matters for the elimination and for the degree count.

The first useful observation is that the three leaks are not independent RSA equations. Only `leak1` involves `x` without `z`, and `leak2` is linear in `z`, so `z` can be eliminated without guessing anything. The whole problem then becomes a system in `x` and `y` only.

### Eliminating z and building the resultant

![eliminate z, then take the resultant in y: the resultant has degree 24](assets/02-elimination.png)

`leak2` is linear in `z`, so solve it directly over `GF(p)`:

```
z = (leak2 - d*x^3 - e*y^3) * (f*x^2)^-1   (mod p)
```

Substituting that into `leak3` and multiplying through by `(f*x^2)^2` clears the denominator:

```
E1(x,y) = a*x^4 + b*y^4 + c*x^3*y - leak1
E2(x,y) = g*(leak2 - d*x^3 - e*y^3)^2
          + (h*x*y + i*y^2 - leak3)*(f*x^2)^2
```

`E1` has degree 4 in `y`. `E2` has degree 6 in `y`, from the square of the cubic `y` term. Both are polynomials in `y` over `GF(p)[x]`. Their resultant with respect to `y`,

```
R(x) = Res_y(E1, E2)
```

is a univariate polynomial in `x`. Its degree is at most `4 * 6 = 24`, and in this instance it is exactly 24.

I evaluated the resultant at 60 small values `x = 0, 1, ..., 59` by forming the 10 x 10 Sylvester matrix and taking its determinant modulo `p`. Twenty-five points determine a polynomial of degree at most 24, so I interpolated `R` from the first 25 points and checked the other 35. All 35 matched, which confirms the degree and the interpolation.

### Solving the resultant online with SageMathCell

The core algebra needs a CAS. SageMathCell is a public Sage notebook that can run the elimination, the resultant and the finite-field root finding without installing Sage locally. The core of the cell is below; the long constants are pasted from `output.txt`.

```
R.<x> = PolynomialRing(GF(p))
S.<y> = PolynomialRing(R)
X = S(x)
E1 = a*X^4 + b*y^4 + c*X^3*y - L1
T  = L2 - d*X^3 - e*y^3
E2 = g*T^2 + (h*X*y + i*y^2 - L3)*(f*X^2)^2
res = E1.resultant(E2)
print(res.degree(), len(res.roots(multiplicities=False)))
```

One Sage detail was worth catching. Calling `E1.resultant(E2, y)` in the multivariate ring `GF(p)[x, y]` raised `NotImplementedError: Resultants of multivariate polynomials over prime fields with characteristic > 2^29 is not implemented`. Building `E1` and `E2` in `GF(p)[x][y]` instead makes `E1.resultant(E2)` a univariate resultant over `GF(p)[x]`, and that works.

![SageMathCell: degree 24, three roots in GF(p), and the single RSA-matching root](assets/03-sagecell.png)

The cell printed degree 24, 3 roots in `GF(p)`, the RSA root starting `0x69646b7b37683353...`, `128 = flag 64 + padding 64`, and the flag. The screenshot is the actual SageMathCell output with the editor scrolled to the end of the cell.

### The three roots, the RSA check and the byte layout

The degree is 24, but that is only an upper bound on the number of roots. Over `GF(p)`, `R` has exactly three roots:

```
root 0   0x1fe7d04112ab33e7...   1021 bits   x^65537 mod N != ct
root 1   0x69646b7b37683353...   1023 bits   x^65537 mod N == ct
root 2   0xb986e036e0fad1ac...   1024 bits   x^65537 mod N != ct
```

The middle root starts with the ASCII bytes `idk{`, which is already a good sign. The other two roots fail the RSA check, so there is no ambiguity about which block is `x`. The remaining 21 degrees of `R` sit in higher-degree factors that have no roots in `GF(p)`.

![three roots, one RSA match, and the 128-byte layout: 64 flag bytes plus 64 padding bytes](assets/04-roots-bytes.png)

The winning root is 128 bytes. The flag ends at the first `}`, at byte 64, so the remaining 64 bytes are the `secrets.token_bytes(128 - len(flag))` padding from `generate.py`. The padding starts `8fa8cc12d5f8e7f6e126a62885e4e31f...` and is not part of the flag.

For a full check, I lifted the winning `x` back to `y` and `z`: solve `E1(x, y) = 0` for `y` (degree 4), then recover `z` from `leak2`. One pair `(y, z)` exists, and with it all three leak equations evaluate to the published values. That verifies the solution inside the original system, not just the RSA equation.

### Reading the flag with CyberChef

The resultant and roots are too large for CyberChef, but the last step is a simple decode. The matching root is 128 bytes, or 256 hex characters. Loading those hex characters into CyberChef's `From Hex` operation shows the flag at the start of the output and the 64 random padding bytes immediately after it.

![CyberChef From Hex: the flag is bytes 0 to 63, then 64 bytes of random padding](assets/05-cyberchef.png)

The output starts with `idk{7h3S3_tHR33_L3ak5_4rE_En0u6h!?_385690a87949f27c407b51827a9e}` and then turns into non-printable garbage. That is expected: the bytes after the closing brace are random, not another message. The CyberChef input counter shows 256 hex characters and the output is 128 bytes.

### Files and evidence

The six figures in `assets/` are the annotated challenge dialog, the elimination/resultant diagram, the SageMathCell capture, the roots-and-bytes diagram, the CyberChef `From Hex` capture, and the local solver terminal. Originals are in `assets/raw/`. The solver is `solve/polyleak/solve.py`; the SageMathCell script is `work/polyleak/scr/sage_polyleak.sage`; the figure builder is `work/polyleak/scr/make_figs.py`; the terminal transcript is `work/polyleak/out/run.log`.

### Solver and verification

The flag printed by the solver is the following 64-byte string:

The flag reads "these three leaks are enough", followed by the random-looking suffix. It is 64 bytes, matching the first half of the 128-byte block.

![terminal: local solver output, resultant degree 24, three roots, one RSA match, all three leaks verified, flag](assets/06-solver.png)

I wrote `solve/polyleak/solve.py` to repeat the solve (attached): it it parses `output.txt`, evaluates the Sylvester resultant at 60 points, interpolates degree 24 from 25 of them, checks the remaining 35, finds the roots in `GF(p)` with `gcd(R, x^p - x)` and Cantor-Zassenhaus, tests each root against `x^65537 mod N`, lifts the winner to `(y, z)`, verifies all three leaks, decodes the 128 bytes and checks the flag against the expected value. My working notes are in `notes.md`.

## Why it worked

- A system of three polynomial equations in three unknowns can be fully determined even when every individual equation is underdetermined. Eliminating one variable is often enough to turn it into a resultant problem.
- `leak2` being linear in `z` is the whole opening. Without that, eliminating `z` would produce a much larger expression, and the resultant degree would be worse.
- The resultant degree is `deg_y(E1) * deg_y(E2) = 4 * 6 = 24`, but the number of roots in `GF(p)` is usually much smaller. Always check the actual root count rather than assuming the degree.
- Evaluating a resultant at many small points and interpolating is a simple way to recover it without symbolic multivariate algebra. The extra evaluation points are a free consistency check.
- SageMathCell is useful when a local Sage install is not available, but ring choice matters: a multivariate resultant over a huge prime field can be unimplemented, while the univariate resultant over `GF(p)[x]` works.
- The RSA ciphertext is the final selector, not the main attack. It does not help factor `N`; it only picks the one root of `R` that is the padded flag block.

## Flag

```
idk{7h3S3_tHR33_L3ak5_4rE_En0u6h!?_385690a87949f27c407b51827a9e}
```
