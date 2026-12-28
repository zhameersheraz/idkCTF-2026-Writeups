# poisoned symbol server

**Category:** Rev
**Author or team:** zham (0xZen)
**Tools:** Python 3, readelf, objdump

## Challenge

> The symbol map is helpful in exactly the way a malicious symbol server would be helpful. Hints: - "Parse the block table before trusting the function names."

Rev, 300 points, 23 solves, author zemi. Two handouts:

- `binary.bin`, 315 bytes.
- `symbols.map`, 1,292 bytes: 38 lines of `<hex address> validate_<op>_block_h<hex>`.

![the poisoned symbol server challenge dialog](assets/01-challenge.png)

## What I tried

Compared the symbol map with the binary. All 38 names disagree with the block table; sorting by address and inverting each operation gives the flag.

## Solution

### The poisoned symbol map

`symbols.map` lists 38 addresses from `0x1000` to `0x14a0` in steps of `0x20`, each with a name like `validate_xor_block_h179a`, `validate_rol_block_h16e9` or `validate_add_block_h1aa8`. The names look like exactly what a symbol server would hand a debugger, and the `_h<hex>` suffix looks like a per-function hash tag (it is not a CRC32 or MD5 prefix of the name or address).

The catch is that every single name is wrong. The real operation for each address is stored in the block table inside `binary.bin`, and when the two are compared, **0 of 38** function names agree with the block table:

```
0x1000  symbols.map: validate_xor_block_h01f9   block table: type 2 = ROL
0x1020  symbols.map: validate_xor_block_h0cab   block table: type 1 = ADD
0x1040  symbols.map: validate_add_block_h0f3d   block table: type 0 = XOR
0x1060  symbols.map: validate_add_block_h03f9   block table: type 2 = ROL
...
```

Decoding with the map's claimed operations produces gibberish (only 11 of 38 characters are printable), which is the "malicious symbol server" trap: the names are poisoned, the block table is the truth.

### binary.bin layout

`binary.bin` is 315 bytes: an 11-byte header followed by 38 records of 8 bytes each (`11 + 38 * 8 = 315`).

```
header (11 bytes):
  50 53 59 4d 31   magic "PSYM1"
  26               record count = 38
  00 44 ee 9f ca   reserved / build bytes

record (8 bytes):
  addr   uint32 little-endian
  type   1 byte: 0 = XOR, 1 = ADD, 2 = ROL
  a      1 byte
  b      1 byte
  pad    1 byte (always 0x00)
```

The records start at offset 11 and are sorted by address (`0x1000`, `0x1020`, ..., `0x14a0`). In that order the types form the repeating pattern `210210210...`: 13 ROL blocks, 13 ADD blocks and 12 XOR blocks.

![binary.bin: 11-byte header, 8-byte records, and the three decode rules](assets/02-format.png)

### Decoding the block table

Sort the 38 records by address. Each block is one character, and the stored value `b` is the encoded character:

```
type 0  XOR:  b = a ^ c        ->  c = a ^ b
type 1  ADD:  b = (a + c) & ff ->  c = (b - a) & ff
type 2  ROL:  b = rol(c, a)    ->  c = ror(b, a)
```

The first three blocks in address order decode like this:

```
0x1000  type 2 ROL  a=01  b=d2  ->  ror(0xd2, 1) = 0x69 = 'i'
0x1020  type 1 ADD  a=cb  b=2f  ->  (0x2f - 0xcb) & 0xff = 0x64 = 'd'
0x1040  type 0 XOR  a=f5  b=9e  ->  0xf5 ^ 0x9e = 0x6b = 'k'
```

All 38 blocks decoded in address order:

```
idx  addr  type  op   a   b   char
 0   1000   2   ROL  01  d2   i
 1   1020   1   ADD  cb  2f   d
 2   1040   0   XOR  f5  9e   k
 3   1060   2   ROL  06  de   {
 4   1080   1   ADD  d7  4a   s
 5   10a0   0   XOR  a3  da   y
 6   10c0   2   ROL  06  5b   m
 7   10e0   1   ADD  9a  fc   b
 8   1100   0   XOR  3c  0c   0
 9   1120   2   ROL  02  b1   l
10   1140   1   ADD  e7  5a   s
11   1160   0   XOR  3e  61   _
12   1180   2   ROL  07  b1   c
13   11a0   1   ADD  a6  da   4
14   11c0   0   XOR  c0  ae   n
15   11e0   2   ROL  07  af   _
16   1200   1   ADD  19  7b   b
17   1220   0   XOR  10  23   3
18   1240   2   ROL  01  be   _
19   1260   1   ADD  d4  47   s
20   1280   0   XOR  fb  cb   0
21   12a0   2   ROL  04  36   c
22   12c0   1   ADD  a4  d5   1
23   12e0   0   XOR  3c  08   4
24   1300   2   ROL  01  d8   l
25   1320   1   ADD  d2  31   _
26   1340   0   XOR  22  11   3
27   1360   2   ROL  07  37   n
28   1380   1   ADD  5a  c1   g
29   13a0   0   XOR  92  a3   1
30   13c0   2   ROL  05  cd   n
31   13e0   1   ADD  fb  2e   3
32   1400   0   XOR  7e  4d   3
33   1420   2   ROL  06  9c   r
34   1440   1   ADD  2e  5f   1
35   1460   0   XOR  77  19   n
36   1480   2   ROL  06  d9   g
37   14a0   1   ADD  90  0d   }
```

Re-encoding the flag characters with the same table reproduces `b` for all 38 blocks.

![all 38 blocks sorted by address, one flag character per block](assets/03-table.png)

### Solver and verification

The decoded 38-character string is the flag:

![terminal: solver output, 0/38 names agree, poisoned map gives gibberish, block table gives the flag](assets/04-solver.png)

I wrote `solve/poisoned-symbol-server/solve.py` to repeat the solve (attached): it parses the 11-byte header and 38 records of `binary.bin`, sorts by address, compares the block types with the claimed operations in `symbols.map`, decodes each block with the block table, checks the re-encoding of all 38 characters and the flag. My working notes are in `notes.md`.

## Why it worked

- A symbol server is just a name-to-address lookup; if its names are attacker-controlled, every name is a hint you cannot trust. The description says it directly: parse the block table before trusting the function names.
- The two files share the same 38 addresses, which makes the map look consistent; the disagreement is only in the operation names, and it is total (0/38 agree).
- The `_h<hex>` suffix on each symbol name is a red herring: it is not a CRC32 or MD5 prefix of the name or address, and nothing in the decode depends on it.
- The 11-byte header is `PSYM1` + count + 5 reserved bytes; the record table starts at offset 11, which is easy to miss if you assume a 16-byte aligned header.
- The three operations are simple invertible byte maps (XOR, add mod 256, rotate left), so the decode is just the inverse of each: XOR, subtract mod 256, rotate right.

## Flag

```
idk{symb0ls_c4n_b3_s0c14l_3ng1n33r1ng}
```
