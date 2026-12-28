# ternary-ring - working notes

## Handout

- Single file `ternary-ring`, 2,727,208 bytes, Linux x86-64 ELF.
- `file`-style header: ELF 64-bit LSB executable, dynamically linked, with `.interp`, `.symtab` and DWARF.
- GHC 9.6.6 Haskell binary (`.debug-ghc-link-info`, producer string in DWARF).
- Source paths in DWARF: `/home/z/my-project/work/tring/src/{Ternary.hs,VM.hs,challenge.hs}`; `Program` module has static data only.
- Strings of interest: `Yep!`, `Nope.`, `usage: ternary-ring <flag>`, `Program`, and the 65-character charset `abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_{}`.
- Show/Read constructor names: `Mul`, `Add`, `AddK`, `Rot`, `Lut`.

## Modules and functions (from symbol table / DWARF)

- Ternary: `tritAt`, `toTrits` (11 trits, little-endian), `ofTrits`, `fAdd`, `fSub`, `fMul` (`mulRaw`, `reduce21`), `fInv`, `fPow`, `rotl`, `rotr`, `lut3`, `lutTable`.
- VM: `nRegs = 12`, `charset`, `flagToRegs`, `evalOp`, `evalVM`, `ringVerify`, constructors `Mul`, `Add`, `AddK`, `Rot`, `Lut`.
- Program: `prog` (240 instructions), `lut` (27 trits), `targets` (12 six-tuples).
- Main (challenge.hs): argument handling, prints `Yep!` or `Nope.`, usage message.

## Field

- GF(3^11), modulus x^11 = 1 + 2*x^2 (over GF(3), 2 = -1).
- Element encoding: 11 base-3 trits, t0 least significant, integer 0..3^11-1 (3^11 = 177147).
- `tritAt i x = (x / 3^i) mod 3`; `toTrits` returns [t0..t10]; `ofTrits` sums t_i * 3^i.
- `fAdd`/`fSub` are trit-wise mod 3.
- `fMul`: schoolbook multiply, then for degree d from 21 down to 11: c = C[d]; C[d-11] += c; C[d-9] += 2c (mod 3).
- `rotl k x`: cyclic rotation of the 11 trits by k mod 11 (worker `Ternary_zdwrotl_info`, called from the VM `Rot` branch).
- `lut3 table a b c = table !! ((a mod 3) + 3*(b mod 3) + 9*(c mod 3))`.

## Static Program data (from .data closures)

- `Program_prog_closure` at 0x625660 is the head cons cell of a 240-element list.
- Instruction closures use info pointers: Mul 0x413d98, Add 0x413db8, AddK 0x413dd8, Rot 0x413df8, Lut 0x413e18. Fields are boxed Int# closures (I# info 0x48dc10); register indices 0..11 live at 0x636528 + 16*k.
- 240 instructions = 20 sweeps of 12 lanes = 4 rounds of (Add, Rot a, Lut, Mul, Rot b).
  - Add [i, i, i+1]: r[i] = r[i] + r[(i+1) mod 12]
  - Rot [i, i, k]: r[i] = rotl(r[i], k)
  - Lut [i, i, i+2, i+5]: r[i] = lut3(lut, r[i], r[(i+2) mod 12], r[(i+5) mod 12])
  - Mul [i, i, i+5]: r[i] = r[i] * r[(i+5) mod 12]
  - Round rotations: (a, b) = (7, 2), (7, 8), (1, 10), (9, 2).
- `Program_lut_closure` at 0x6262c0: 27 trits:
  [2, 1, 0, 1, 1, 2, 1, 2, 0, 2, 0, 1, 1, 0, 0, 1, 0, 2, 1, 1, 0, 2, 0, 1, 0, 2, 0]
- `Program_targets_closure` at 0x625f60: list of 12 six-tuples (Z6T info 0x48d990) of GF(3^11) elements:
  0:  [23510, 100833, 147058, 71245, 148791, 128500]
  1:  [69870, 80096, 126862, 167425, 95531, 83564]
  2:  [57728, 83464, 133643, 43497, 5781, 147815]
  3:  [113614, 56241, 119861, 57545, 177104, 15166]
  4:  [75522, 107165, 159273, 102880, 33449, 61487]
  5:  [89391, 129311, 124455, 41582, 75413, 171405]
  6:  [2969, 157781, 38689, 82377, 143147, 16778]
  7:  [55178, 16996, 42567, 124541, 107095, 22310]
  8:  [34032, 60137, 123539, 47326, 52746, 85624]
  9:  [95904, 146600, 145753, 120519, 94761, 12933]
  10: [6437, 50227, 110016, 16894, 139645, 47037]
  11: [84543, 59709, 4123, 148969, 98461, 26894]

## flagToRegs

- Checks length == 33 (`cmp rbx, 0x21` at 0x412820; anything else errors).
- For each character, finds its index in the 65-character charset, writes it as 4 base-3 trits.
- 33 * 4 = 132 trits = 12 registers * 11 trits, little-endian trits per register.
- Known flag `idk{y0u_f0rg3d_7h3_73rn4ry_r1ng5}` gives registers:
  [65861, 143802, 163481, 38584, 24144, 152304, 163791, 38683, 116086, 172602, 9955, 141509].

## ringVerify

- VM.hs lines 55-56: walks the 12 target six-tuples, loads the six coefficients (Int closures) per lane and checks a quadratic form linking register l and its neighbour (l+1) mod 12. 12 equations, 6 coefficients each (constant, two linear, three quadratic terms).
- Solve the 12 quadratic equations over GF(3^11) for the post-program registers, then invert the 240-instruction program (Add -> subtract, Mul -> multiply by inverse, Rot -> opposite rotation, Lut -> reverse lookup/backtrack) to get the initial registers, unpack to 132 trits, group into 4-trit base-3 values and index the charset.
- The recovered key is the flag below; running the binary on it prints `Yep!`.

## Flag

`idk{y0u_f0rg3d_7h3_73rn4ry_r1ng5}`

## Files

- `solve/ternary-ring/solve.py` + `solve/ternary-ring/art/ternary-ring`: ELF closure decoder, GF(3^11) helpers, flag packing, prints the program sweeps, LUT and targets.
- `work/ternary-ring/scr/disasm_util.py`, `recdis.py`: capstone-based disassembly helpers with DWARF line annotations.
- `work/ternary-ring/scr/try_sim.py`, `try_sim2.py`: GF(3^11) simulation experiments.
- `work/ternary-ring/scr/show_flag.py`: flag/register packing display.
- `work/ternary-ring/scr/make_dialog.py`: annotated challenge dialog (yellow box around the description, title bar).
- `work/ternary-ring/scr/annotate_term.py`: yellow call-out boxes and right-margin labels on the terminal renders (same style as the other write-ups).
- `writeups/ternary-ring/Ternary-Ring.md`, `notes.md`, `assets/{01-challenge,02-program,03-flag}.png`, `assets/raw/{01-dialog,02-program,03-flag}.png`.
