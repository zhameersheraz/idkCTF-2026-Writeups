# Smooth_Paint - working notes

## Handout

- Dialog: "I love to paint my keys a silky smooth yellow." Crypto, 200 pts, 65 solves,
  author pork_roast/Highest-Climber.
- `encrypt.py`: 2048-bit prime `modulus`, generator `g`, `a, b = secrets.randbelow(p-3)+2`,
  `A = g^a`, `B = g^b`, `shared = A^b`, `key = sha256(str(shared).encode())`,
  AES-256-ECB + PKCS#7, prints modulus, g, A, B, ciphertext hex.
- `output.txt`: p, g, A, B are 617-digit numbers; ciphertext is 160 hex chars = 80 bytes
  (5 AES blocks). So the padded plaintext is 80 bytes and the flag is 64 bytes.

## First look at p - 1

- p is 2048 bits. `p - 1` is even; `(p - 1) / 2` is a 2047-bit composite.
- FactorDB API and page: status CF ("Composite, factor known"), `2 x 9763546084...6179680309<616>`,
  id #1100000016679598063, 617 digits, created 2026-12-26. Only the factor 2 is known there.
- Trial division up to 2,000,000: only 2 divides p - 1. The remaining 2047-bit cofactor has
  no prime factor below 2e6.
- `sympy.factorint(p - 1)` did not finish in 3 minutes (run twice, both killed). With no
  small factors found by trial division, its Pollard rho is stuck on a large cofactor.
- ECM: `primefac.secm` with B1=50..11000. First script only split the cofactor and put
  composite divisors back without recursing (bug, kept finding 158..380-bit composite
  divisors). Recursive splitter: 63 splits in 14.3 s, 65 distinct primes:
  - 2 (2 bits)
  - 63 primes of 32 bits (2586746677 .. 4280773439)
  - one 52-bit prime Q = 3916668333707357
  - product equals p - 1.
- Online cross-check: SageCell `list(factor(p - 1))` finished in 8 s:
  `distinct primes: 65`, `32-bit primes: 63`, `bits: [2, 32, 52]`,
  `largest two: [4280773439, 3916668333707357]`, `product ok: True`.
  (SageCell's `sum(generator)` is symbolic and failed; used `len([...])`, and `q.nbits()`
  on Sage integers instead of `int(q).nbits()`.)

## Order of g

- `g^((p-1)/q) != 1` for every one of the 65 primes, so `ord(g) = p - 1`. g is a primitive root.

## Pohlig-Hellman

- For each q | p-1: `Gq = g^((p-1)/q)`, `Hq = A^((p-1)/q)`, solve `Gq^x = Hq` mod q.
- 64 small factors (2 and the 63 32-bit primes): BSGS with `m = isqrt(q) + 1 <= 65536`.
  gmpy2 scratch run: 29.1 s for all 64. Every x verified with `pow(Gq, x, p) == Hq`.
- x_small = CRT of the 64 small logs = 2985426826418592221020944002859947965019061474473743715683771157001336751224222463378893917118224644822613907119075257356617949811538139769670998907896029744001208073467753996781041040544970335161665762653026083744898345363497994635261094822492689934204497361082608401393768257439904363519262426049947355429211659863233726133958611415057793314045144723123279860978334875424599658889815824737490855226125058550776167288744464642019694551389137006364871888051061112448484177117560374847255496793028533036554363389861795195330872953153844414550117378133771638015294192518595692295962289419853260182811676
  (M_small = (p-1)/Q has 1996 bits).
- 52-bit factor Q: `G = g^((p-1)/Q)`, `H = A^((p-1)/Q)`.
  - BSGS needs `M = 2^26 = 67,108,864` baby steps. The C++ code (Montgomery CIOS,
    32 x 64-bit limbs) uses a 2^27-slot open-addressing table, 8 bytes/slot = 1 GiB.
  - No g++ on this Windows box; compiled the C++ with `python -m ziglang c++ -O3`
    (Zig 0.17.1 / clang 22.1.8, target x86_64-windows-gnu). First link built the mingw
    CRT cache and took minutes; later compiles took ~9 s.
  - `./bsgs.exe baby`: 5m03.7s, wrote tab.bin = 1,073,741,824 bytes.
  - `./bsgs.exe giant`: 3m11.98s, printed `41811858 37062789`.
  - End-to-end solver run: 64 small logs 136.7 s, baby table 405.4 s, giant steps 189.2 s
    (about 12 minutes total; the box was busier during the baby table). The session paused
    after the baby table, so the giant step was run in the same temp dir with the existing
    tab.bin and the final lines were appended to `work/smooth-paint/out/run.log`.
  - x_Q = 41811858 * 2^26 + 37062789 = 2805946329172101, verified `G^x_Q == H`.
  - Alternative tried: pure-Python Pollard rho with gmpy2. On a 32-bit factor it took
    875,150 tortoise steps / 11.3 s (about 4.3 us per walk step), so the 52-bit factor
    would take hours in Python. Dropped it; the C++ BSGS is the right tool.

## CRT gotcha

- First combine used `a = x_small + M_small * x_Q` directly. `pow(g, a, p) == A` was False.
  That is wrong because x_small is a residue mod M_small and x_Q is a residue mod Q.
- Correct: `t = ((x_Q - x_small) * inv(M_small, Q)) mod Q`, `a = x_small + M_small * t`.
  Then `pow(g, a, p) == A` is True. a is 2048 bits, a < p - 1.
- a = 19480709414038802859440875873782558544223514218820544155439031986228054859430866803927716474000101860056510955450292462426303334580027886152743193233558254393395821040334309375704924124698846866281295050172706116144599096661495849413139678757260343323129919657390214394412922476570447965609165247385765191729204823970970993133954665177225823568968527635644965419250884781528330386995557849118694515539329598774047582238009140626479228282806583032410608228191249768621247197712281786479910371968229472615749007754351009582527001427576247521035913404639725456495225432845277790429905795263862257631683675952652665299962

## Shared secret and flag

- `shared = B^a mod p` (616 digits):
  5656229539558169512266125150312468791507788582151638436492716166073943311490008415831680430410873934361491902746227341283573618424786435271998405511643865901738100735742472750589513910693133486325284785515370280924827358469657006731200462194061635873951440528909594225304612782709569421759625692754560466794439237409334974914390244332617959997113257431052329221245325000260730686339114057344506510919499561218656902487358739768660540115418893227152865962386372769159388557768710093395791036028964670225169491250932382042543576046961938053313130598979402803486495340815496894500511390856736301856045178728863886536782
- `key = sha256(str(shared).encode()).hexdigest()`:
  989e4e6706db412de845271a02e1fa844bd51684682a0f1bc149bdb15fac62b8
- AES-256-ECB decrypt of the 80-byte ciphertext with PKCS#7 unpad gives 64 bytes:
  `idk{4_Gr0Up_15_0N1y_A5_5Tr0nG_4S_1t5_14rG35t_PR1m3_5d4b7040fd61}`

## Online checks

- CyberChef step 1: input = decimal shared secret, `SHA2` size 256 -> the 64-hex key above.
- CyberChef step 2: input = ciphertext hex, `From Hex` -> `AES Decrypt` with key, IV empty,
  mode ECB, input Raw, output Raw -> the flag.
- Solver `solve/smooth-paint/solve.py` runs the whole chain: small BSGS in Python, the
  52-bit BSGS in embedded C++ (g++ or zig c++ fallback), CRT, SHA-256, AES-ECB.
