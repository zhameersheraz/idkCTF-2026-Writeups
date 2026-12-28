# ternary-ring

**Category:** Crypto
**Author or team:** zham (0xZen)
**Tools:** Python 3

## Challenge

> The ringmaker counted in threes. When he died, he left behind a single machine and no drawings no source code, no notes, not even a name.
>
> Feed it a string, and it responds with just one word: "Nope."
>
> They say that inside the machine, twelve stones stand in a circle. Each is carved with symbols of ternary fire, whispering only to its neighbors through gates of wire and a small book containing twenty-seven answers.
>
> No one knows what the stones are checking, nor what key the ringmaker forged on the night the machine last spoke the word "Yep!"
>
> Forge the key. Make it speak.

Crypto, 100 points, 22 solves, author yuuu-chan. The handout is one file, `ternary-ring`, with no extension.

![the ternary-ring challenge dialog](assets/01-challenge.png)

The description is a fairly literal spec once the binary is open: twelve stones in a circle are twelve registers, ternary fire is arithmetic over trits, the small book with twenty-seven answers is a 3^3-entry lookup table, and the machine only says `Yep!` when the ring check passes.

## What I tried

Opened the Haskell binary and found static closures. They hold a VM over GF(3^11); solving the 12 quadratic edge equations and inverting the program gives the key.

## Solution

### A Haskell binary that keeps its data in closures

The handout is a Linux x86-64 ELF, 2,727,208 bytes, dynamically linked, and it is not stripped. The strings and symbol table give it away immediately:

```
Yep!
Nope.
usage: ternary-ring <flag>
abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_{}
'Mul 'Rot 'AddK 'Add 'Lut
```

The producer string in the DWARF info is `The Glorious Glasgow Haskell Compilation System 9.6.6`, and the debug line table names the source files `./Ternary.hs`, `./VM.hs` and `challenge.hs`. The symbol table exposes four groups of names:

- **Ternary**: `tritAt`, `toTrits`, `ofTrits`, `fAdd`, `fSub`, `fMul`, `fInv`, `fPow`, `rotl`, `rotr`, `lut3`, `lutTable`. This is the arithmetic layer.
- **VM**: `flagToRegs`, `evalOp`, `evalVM`, `ringVerify`, and the instruction constructors `Mul`, `Add`, `AddK`, `Rot`, `Lut`. Also `nRegs` and `charset`.
- **Program**: `Program.prog`, `Program.lut`, `Program.targets`, all static data.
- **Main** (`challenge.hs`): argument parsing, the `Yep!` / `Nope.` prints and the usage string.

The Haskell program never hides the interesting constants in an encoded blob. `VM.nRegs` is a boxed `12`. `VM.charset` is the 65-character string above. `Program.lut` is a list of 27 small integers. `Program.targets` is a list of twelve six-tuples of integers. `Program.prog` is a list of 240 `Instr` closures.

The only mildly awkward part is reading those static closures out of `.data`. The constructor info pointers for the five instructions are at `0x413d98` (`Mul`), `0x413db8` (`Add`), `0x413dd8` (`AddK`), `0x413df8` (`Rot`) and `0x413e18` (`Lut`). A static list cell has info pointer `0x48dcd0` (`:`), a boxed `Int#` has info pointer `0x48dc10`, and a six-tuple has info pointer `0x48d990` (`Z6T`). Walking the three list heads at `0x625660` (`prog`), `0x625f60` (`targets`) and `0x6262c0` (`lut`) decodes everything in a few lines of Python:

- `prog`: 240 instructions.
- `lut`: `[2, 1, 0, 1, 1, 2, 1, 2, 0, 2, 0, 1, 1, 0, 0, 1, 0, 2, 1, 1, 0, 2, 0, 1, 0, 2, 0]`.
- `targets`: twelve groups of six field elements.

The terminal capture below is the decoder output: the module split, the 240-instruction sweep listing, the lookup table, and the first and last target rows.

![terminal: decoding Program.prog, Program.lut and Program.targets from the ELF closures](assets/02-program.png)

### The field and the machine state

`Ternary.hs` implements GF(3^11) with the irreducible relation

```
x^11 = 1 + 2*x^2        (over GF(3))
```

An element is stored as eleven trits in little-endian order and as an integer 0..3^11-1 (3^11 = 177147). `tritAt i x` computes `(x / 3^i) mod 3`; `toTrits` returns `[t0, ..., t10]`; `ofTrits` evaluates `sum t_i * 3^i`. `fAdd` and `fSub` add trits modulo 3. `fMul` is schoolbook polynomial multiplication followed by a reduction loop (`reduce21`): for degree `d` from 21 down to 11, a coefficient `c` at `x^d` is moved to `x^(d-11)` with weight 1 and to `x^(d-9)` with weight 2, because `x^d = x^(d-11) * (1 + 2*x^2)`.

`rotl k x` cyclically rotates the eleven trits by `k mod 11`, which is the "gates of wire" between the trit positions of one stone. `lut3 table a b c` is the 27-entry book: it returns `table !! ((a mod 3) + 3*(b mod 3) + 9*(c mod 3))`.

The machine state is twelve registers, each an element of GF(3^11): 12 * 11 = 132 trits. The five instruction forms are:

| instruction | effect on the register file |
|---|---|
| `Add i j k` | `r[i] = r[j] + r[k]` |
| `Mul i j k` | `r[i] = r[j] * r[k]` |
| `Rot i j k` | `r[i] = rotl(r[j], k)` |
| `Lut i j k l` | `r[i] = lut3(lut, r[j], r[k], r[l])` |
| `AddK i j k` | add a constant (not used by the shipped program) |

`evalVM` folds `evalOp` over the 240-instruction list. All operands are ordinary register indices; the sweep order matters because the twelve lane updates of one sweep run one after another, not in parallel.

### The 240-instruction program

The program is twenty sweeps of twelve lane operations. The first twelve instructions of every sweep all use lane index `i = 0..11` in order. The offsets between lanes are fixed per instruction type: `Add` reads `i` and `i+1`, `Mul` reads `i` and `i+5`, and `Lut` reads `i`, `i+2` and `i+5`, with all indices taken modulo 12.

The twenty sweeps are four rounds of `(Add, Rot a, Lut, Mul, Rot b)`:

| round | Rot `a` | Rot `b` |
|---|---|---|
| 1 | 7 | 2 |
| 2 | 7 | 8 |
| 3 | 1 | 10 |
| 4 | 9 | 2 |

Putting the sweeps in order gives the following loop over the twelve lanes.

```
for i = 0..11: r[i] = r[i] + r[(i+1) mod 12]
for i = 0..11: r[i] = rotl(r[i], a)
for i = 0..11: r[i] = lut3(lut, r[i], r[(i+2) mod 12], r[(i+5) mod 12])
for i = 0..11: r[i] = r[i] * r[(i+5) mod 12]
for i = 0..11: r[i] = rotl(r[i], b)
```

The four rounds are the whole forward transform. The lookup table is the same 27-entry table in every `Lut` sweep, and the two rotation constants change from round to round.

### From 33 characters to 12 registers

`flagToRegs` first forces the input string and compares its length with 33 (`cmp rbx, 0x21`); any other length goes to the failure path. Each character is looked up in the 65-character charset

```
abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_{}
```

and its index (0..64) is written as four base-3 trits. That gives 33 * 4 = 132 trits, which is exactly 12 registers of 11 trits, filled little-endian within each register. The charset covers 65 of the 81 possible 4-trit values, so the packing is injective on valid inputs.

For the recovered flag the registers come out as:

```
r0  =  65861    r1  = 143802    r2  = 163481    r3  =  38584
r4  =  24144    r5  = 152304    r6  = 163791    r7  =  38683
r8  = 116086    r9  = 172602    r10 =   9955    r11 = 141509
```

The terminal capture below shows the round parameters and the 132-trit unpacking: each register's eleven trits and its integer value, followed by the final 33-character string.

![terminal: 4 rounds, 132 trits unpacked into 12 registers of 11 trits, and the flag](assets/03-flag.png)

### The ring check and the solve

After `evalVM`, `ringVerify` walks the twelve six-tuples in `Program.targets`. For each lane `l` it loads the six coefficients and evaluates a quadratic form linking register `l` with its neighbour `(l+1) mod 12`. That is twelve equations over GF(3^11), one per edge of the ring, with six coefficients per edge: the constant, the two linear terms and the three quadratic terms in the two adjacent registers.

The solve is then:

1. Read `targets` and set up the twelve quadratic equations in the twelve post-program registers `y[0..11]` over GF(3^11), using the field arithmetic above.
2. Solve the system for the post-program state. Each equation only couples `y[l]` and `y[l+1]`, so the ring can be peeled lane by lane (a candidate for one lane propagates to its neighbour; the wrap-around closes the loop).
3. Invert the 240-instruction program to recover the initial registers. Every step is invertible: `Add` subtracts, `Mul` multiplies by the field inverse, `Rot` rotates by `11-k`, and `Lut` is reversed by checking which of the 27 table entries produces the observed trit at the known input trits.
4. Unpack the recovered registers into 132 trits, group them into 33 groups of 4 trits, convert each group from base 3 and index the charset.
5. The result is the 33-character flag. Running the binary on it prints `Yep!` instead of `Nope.`.

The challenge text lines up with the recovered design: twelve stones are the twelve GF(3^11) registers, ternary fire is the trit arithmetic, the wire gates are the ring rotations and neighbour sums/products, the twenty-seven answers are the 27-entry lookup table, and the ring check is the system of twelve quadratic edge equations.

### Solver and verification

The recovered key is the following 33-character string:

Verified by running the binary with the recovered string: it prints `Yep!`.

Solver/decoder: `solve/ternary-ring/solve.py` (with its own copy of the ELF under `solve/ternary-ring/art/`). It decodes `Program.prog`, `Program.lut` and `Program.targets` straight from the static closures, implements the GF(3^11) arithmetic, the 240-instruction sweep table and the 33-character to 12-register packing. Working notes and the full target table are in `notes.md`.

## Why it worked

- A GHC binary with symbols is a very friendly reversing target: module names, function names and DWARF line numbers split the program into `Ternary`, `VM`, `Program` and `Main` before a single instruction is read.
- Haskell top-level lists are ordinary static closures in `.data`. Once the info pointers for `Instr` constructors, `Int#` and the list cons cell are known, `Program.prog`, `Program.lut` and `Program.targets` can be read with a small Python ELF walker, without running the program.
- The field is GF(3^11) with `x^11 = 1 + 2*x^2`. The VM program is twenty sweeps of twelve lanes: four rounds of `Add`, `Rot`, `Lut`, `Mul`, `Rot` with rotation constants (7,2), (7,8), (1,10) and (9,2).
- The flag length is fixed at 33 by `flagToRegs`; 33 characters * 4 trits = 132 trits = 12 registers * 11 trits, which is why the 65-character charset is indexed in base 3.
- `ringVerify` is a ring of twelve quadratic edge equations over GF(3^11). Solving the ring gives the post-program state; the program is then inverted instruction by instruction to recover the key.

## Flag

```
idk{y0u_f0rg3d_7h3_73rn4ry_r1ng5}
```
