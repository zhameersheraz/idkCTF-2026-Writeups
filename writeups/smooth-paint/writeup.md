# Smooth_Paint

**Category:** Crypto
**Author or team:** zham (0xZen)
**Tools:** Python 3, FactorDB, SageMathCell, CyberChef, primefac

## Challenge

> I love to paint my keys a silky smooth yellow.

Crypto, 200 points, 65 solves, author pork_roast/Highest-Climber. Two handouts: `encrypt.py` and `output.txt`.

![the Smooth_Paint challenge dialog](assets/01-challenge.png)

`encrypt.py` is a Diffie-Hellman handshake over the multiplicative group of a **2048-bit prime field**, followed by AES-256-ECB. `output.txt` has the modulus `p`, the generator `g`, the two public values `A` and `B`, and the ciphertext as 160 hex characters (**80 bytes, five AES blocks**). The numbers `p`, `g`, `A` and `B` are all **617-digit values**.

## What I tried

Tried factoring p-1 with FactorDB first; it only knew 2. ECM and SageCell factor it, then Pohlig-Hellman gives the shared secret.

## Solution

### Reading encrypt.py

The handout is short and does exactly this:

- pick `a` and `b` independently from `[2, p - 3]`;
- compute `A = g^a mod p` and `B = g^b mod p`;
- compute the shared secret `shared = A^b mod p` (which equals `B^a mod p`);
- derive the key as `key = SHA256(str(shared).encode()).digest()`;
- encrypt the flag with AES-256-ECB and PKCS#7 padding, and print `p, g, A, B, ciphertext`.

So recovering the flag means recovering Alice's exponent **`a = log_g(A) mod p`**. Once `a` is known, `shared = B^a mod p`, the key is one SHA-256 away, and AES-ECB decryption is immediate. The description's "silky smooth" is the hint: **`p - 1` is smooth**, so the discrete logarithm splits into small pieces.

### Factoring p - 1

`p` is 2048 bits. `p - 1` is even, and `(p - 1) / 2` is a 2047-bit composite. I first pasted `p - 1` into FactorDB. The page shows status **CF** ("Composite, factor known") and **only the factor 2**:

**`2 x 9763546084...6179680309<616>`**, marked partial. The entry was created on 2026-12-26, but the **616-digit cofactor is unresolved** there.

![FactorDB: p-1 is only 2 x C616, status CF (partial)](assets/02-factordb.png)

Trial division up to **2,000,000** found only the factor 2, so the remaining cofactor has no prime factor below two million. A local `sympy.factorint(p - 1)` did not finish in three minutes (I tried it twice and stopped it both times): with no small factor to find by trial division, its Pollard rho is stuck on a large cofactor. ECM is the right tool for a 32-bit factor. Using `primefac.secm` with increasing bounds, and recursing on every divisor, split the cofactor in **14.3 seconds** into **65 distinct primes**:

```
p - 1 = 2 * q_1 * ... * q_63 * Q
Q = 3916668333707357          (52 bits)
q_i = 63 primes of 32 bits, from 2586746677 to 4280773439
```

The product of the 65 primes equals `p - 1` exactly. As an online cross-check, SageMathCell factored `p - 1` in **8 seconds** and printed the same shape: **65 distinct primes**, **63 of them 32 bits**, and **one 52-bit prime**. The largest two are **`4280773439`** and **`3916668333707357`**, and the product check is **`True`**.

![SageCell factors p-1 in 8 seconds: 65 primes, 63 of 32 bits and one of 52 bits](assets/03-sagecell.png)

I also checked the order of `g`: `g^((p - 1) / q) != 1 mod p` for every one of the 65 primes, so **`ord(g) = p - 1`**. `g` is a primitive root and Pohlig-Hellman applies to every factor.

### The path that worked: Pohlig-Hellman

Because `p - 1` is squarefree, the discrete log `a = log_g(A)` splits into one discrete log modulo each prime `q | p - 1`:

```
G_q = g^((p - 1) / q) mod p,   H_q = A^((p - 1) / q) mod p
x_q = log_{G_q}(H_q) mod q
```

Then `a` is the CRT combination of the 65 residues `x_q`.

The **64 small factors** (the prime 2 and the 63 primes of 32 bits) are trivial for baby-step giant-step: **`m = ceil(sqrt(q)) <= 65,536`**, so each log needs at most **65,536 table entries**. In a scratch run with gmpy2 all 64 took **29.1 seconds**, and every residue satisfied `G_q^x_q = H_q`. The attached solver uses plain Python integers for this part; its 64 small logs took **136.7 seconds**.

The only expensive piece is the **52-bit prime `Q = 3916668333707357`**. Generic baby-step giant-step needs **`M = 2^26 = 67,108,864` baby steps**. The given solver does this in C++ with Montgomery multiplication over 32 64-bit limbs and an open-addressing table of **`2^27` 8-byte slots, which is 1 GiB**. I had no `g++` on this Windows machine, so I compiled the same `bsgs.cpp` with Zig's clang wrapper (`python -m ziglang c++ -O3`); the C++ source is unchanged.

The standalone BSGS run built the table in **5 minutes 3.7 seconds** and wrote a **1,073,741,824-byte** `tab.bin`; its giant-step run finished in **3 minutes 11.98 seconds**. The attached solver's own run (Figure 06) took **405.4 seconds** for the baby table and **189.2 seconds** for the giant steps, with the same result. Both runs printed:

```
41811858 37062789
```

That gives **`x_Q = 41811858 * 2^26 + 37062789 = 2805946329172101`**, and `G_Q^x_Q = H_Q` verifies. The attached solver automates both steps and prints the timings; its progress capture is in Figure 06 and its final output is in Figure 07.

I also tried a pure-Python Pollard rho with gmpy2, to avoid the 1 GiB table. On a 32-bit factor it needed **875,150 tortoise steps** and **11.3 seconds** (about 4.3 microseconds per walk step). Scaling that to a 52-bit order means **hours in Python**, so I dropped it and kept the C++ BSGS.

### What was ruled out

- **FactorDB for the full factorization**: it only has `2 x C616` (status CF, partial).
- **`sympy.factorint(p - 1)`**: did not finish in three minutes; its Pollard rho stalls on the 52-bit cofactor.
- **Pure-Python Pollard rho with gmpy2**: 11.3 seconds for a 32-bit factor scales to hours for 52 bits.
- **Naive CRT `a = x_small + M_small * x_Q`**: fails `g^a == A` (see section 5).

### CRT, the shared secret and the key

The **first CRT attempt was wrong**: I combined `a = x_small + M_small * x_Q` directly, where `x_small` is the CRT residue modulo `M_small = (p - 1) / Q` and `x_Q` is the residue modulo `Q`. That gave **`pow(g, a, p) != A`**. The residues live modulo different moduli, so the combination needs the correction term:

```
t = ((x_Q - x_small) * M_small^(-1)) mod Q
a = x_small + M_small * t
```

With that correction, **`pow(g, a, p) == A` is `True`**. `a` is **2048 bits** and `0 <= a < p - 1`. The solver prints it, and the shared secret follows as `shared = B^a mod p`, a **616-digit number**:

```
5656229539558169512266125150312468791507788582151638436492716166073943311490008415831680430410873934361491902746227341283573618424786435271998405511643865901738100735742472750589513910693133486325284785515370280924827358469657006731200462194061635873951440528909594225304612782709569421759625692754560466794439237409334974914390244332617959997113257431052329221245325000260730686339114057344506510919499561218656902487358739768660540115418893227152865962386372769159388557768710093395791036028964670225169491250932382042543576046961938053313130598979402803486495340815496894500511390856736301856045178728863886536782
```

The key is **SHA-256 of the decimal string** of that number, not of its raw integer bytes:

```
key = 989e4e6706db412de845271a02e1fa844bd51684682a0f1bc149bdb15fac62b8
```

With the key, the **80-byte ciphertext** decrypts under AES-256-ECB and PKCS#7 unpadding to the **64-byte flag**.

### Decrypting online in CyberChef

The last two steps are easy to reproduce in CyberChef, which is also a useful independent check that the recovered shared secret and key are right.

First, paste the 616-digit decimal shared secret into CyberChef and run **`SHA2` with size 256**. The output is the **64-hex-character key**.

![CyberChef: SHA2-256 of the decimal shared secret gives the 32-byte AES key](assets/04-cyberchef-sha2.png)

Then paste the ciphertext hex into CyberChef and run **`From Hex` followed by `AES Decrypt`** with the key above, an empty IV, mode **ECB**, and Raw input/output. The output is the flag.

![CyberChef: From Hex and AES Decrypt (ECB) with the SHA-256 key gives the flag](assets/05-cyberchef-aes.png)

Both CyberChef outputs **match the local solver exactly**: the SHA2 output is `989e4e67...5fac62b8`, and the AES output is the flag below.

### Solver and verification

The decrypted flag is the following **64-character string**:

It reads **"a group is only as strong as its largest prime"**: the 2048-bit modulus looks strong, but the largest prime factor of `p - 1` is only **52 bits**, so the discrete log costs about **`2^26` operations** rather than `2^1024`.

### Evidence

The annotated challenge dialog is `01-challenge.png`; the FactorDB and SageCell factorization checks are `02-factordb.png` and `03-sagecell.png`; the two CyberChef steps are `04-cyberchef-sha2.png` and `05-cyberchef-aes.png`; and the highlighted solver captures with yellow boxes and labels are `06-bsgs.png` and `07-solver.png`.

I wrote **`solve/smooth-paint/solve.py`** to repeat the solve (attached): it parses `output.txt`, checks the 65-prime factorization of `p - 1`, runs Pohlig-Hellman with BSGS for the 64 small factors, compiles and runs the embedded C++ BSGS for the 52-bit factor (g++ or the Zig fallback, 1 GiB table), combines the residues with CRT, verifies `g^a == A`, computes `shared = B^a`, derives the key with SHA-256 of its decimal string, and decrypts AES-256-ECB. The run takes about **twelve minutes** on this machine, almost all of it in the 52-bit BSGS. My working notes are in `notes.md`.

![terminal: the solver running the 64 small logs and the 52-bit BSGS, with yellow boxes and labels](assets/06-bsgs.png)

![terminal: the final CRT check, shared secret, key and decrypted flag, with yellow boxes and labels](assets/07-solver.png)

## Why it worked

- **The modulus size is not the security level.** The largest prime factor of the group order is: here `p - 1` has 63 factors of 32 bits and one of 52 bits, so the whole 2048-bit discrete log falls to a **52-bit one**.
- FactorDB had `p - 1` (the entry was created on 2026-12-26) but **only the factor 2**. "Smooth" does not mean "already factored in public databases"; **SageCell factored it online in 8 seconds**, and local ECM did it in **14 seconds**.
- **`sympy.factorint` was the wrong tool here**: trial division found nothing below two million, and its Pollard rho stalls on a 52-bit cofactor. **ECM finds 32-bit factors immediately**.
- **Pohlig-Hellman makes 64 of the 65 logs trivial** (BSGS with `m <= 2^16`). The remaining **52-bit log is the real work**: `2^26` baby steps, a **1 GiB table**, and roughly **ten minutes of C++ BSGS** in the full solver run on this machine.
- A **pure-Python Pollard rho** avoids the table but is far too slow: 11.3 seconds for a 32-bit factor scales to **hours** for 52 bits.
- **CRT over squarefree moduli needs the correction term** `((x_Q - x_small) * M_small^(-1)) mod Q`; adding `M_small * x_Q` directly is wrong and fails the `g^a == A` check.
- **The AES key is SHA-256 of the decimal string** of the shared secret (`str(shared).encode()`), not of the integer in big-endian bytes. The handout spells this out.
- **The description's "silky smooth yellow" is the hint** for the whole challenge: smooth `p - 1`, and a flag about the group being only as strong as its largest prime.

## Flag

```
idk{4_Gr0Up_15_0N1y_A5_5Tr0nG_4S_1t5_14rG35t_PR1m3_5d4b7040fd61}
```
