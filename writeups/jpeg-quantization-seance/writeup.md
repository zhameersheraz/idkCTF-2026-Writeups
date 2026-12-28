# JPEG Quantization Seance

**Category:** Forensics
**Author or team:** zham (0xZen)
**Tools:** Python 3

## Challenge

> The image previews cleanly, but its quantization tables have a second opinion.

Forensics, 300 points, 57 solves, author zemi. One handout, `portrait.jpg`, 2,953 bytes. It opens fine as a 1x1 grayscale image whose only pixel is black, so the preview gives nothing away.

![the JPEG Quantization Seance challenge dialog](assets/01-challenge.png)

## What I tried

Looked inside the 1x1 JPEG. The 39 DQT tables each hold 64 copies of one byte; XORing consecutive table bytes gives the flag.

## Solution

### Inside the JPEG

There is no EXIF, no APPn, no COM segment and no data after EOI. The file is just a header-heavy JPEG:

```
SOI  FF D8
39 x ( DQT  FF DB 00 43 00 <64 copies of one byte>
       DRI  FF DD 00 04 00 08 )
SOF0 FF C0 00 0B 08 00 01 00 01 01 01 11 00    8-bit, 1x1, 1 component
SOS  FF DA 00 08 01 01 00 00 3F 00
scan 00
EOI  FF D9
```

Each DQT segment is 69 bytes and defines table 0 as 8-bit (`Pq/Tq = 0x00`). Instead of a real 8x8 quantization table, all 64 entries are the same byte. The DRI segment after every DQT sets the restart interval to 8, and nothing else changes between the 39 pairs.

The size adds up: `2 + 39 * (69 + 6) + 13 + 10 + 1 + 2 = 2953` bytes.

![portrait.jpg: SOI, 39 x (DQT + DRI), SOF0 1x1, SOS, 1 scan byte, EOI](assets/02-structure.png)

### The 39 table bytes

Taking the repeated byte from each of the 39 DQT tables in file order gives:

```
69 0d 66 1d 6c 19 2d 43 37 68 1c 28 4a 26 15 66 39 4e 26 17
64 14 27 55 0a 68 5b 2f 58 6b 58 36 69 1a 79 4d 23 50 2d
```

As text that is mostly control characters, so the table bytes are not the flag directly. The first byte is `0x69` = `i`, which looks like the start of `idk{`. XORing consecutive bytes confirms it:

```
0x69 ^ 0x00 = 0x69  'i'
0x0d ^ 0x69 = 0x64  'd'
0x66 ^ 0x0d = 0x6b  'k'
0x1d ^ 0x66 = 0x7b  '{'
```

So each table is the running XOR of the flag up to that character (`v[i] = v[i-1] ^ flag[i]`, with `v[-1] = 0`), and decoding is the XOR difference between consecutive tables:

```
flag[i] = v[i] ^ v[i-1]     (v[-1] = 0)
```

The "second opinion" of the quantization tables is the XOR of one table with the table before it. All 39 blocks decoded in order:

```
idx   v[i]  v[i-1]  xor  char      idx   v[i]  v[i-1]  xor  char
 0     69     00     69   i         20    64     17     73   s
 1     0d     69     64   d         21    14     64     70   p
 2     66     0d     6b   k         22    27     14     33   3
 3     1d     66     7b   {         23    55     27     72   r
 4     6c     1d     71   q         24    0a     55     5f   _
 5     19     6c     75   u         25    68     0a     62   b
 6     2d     19     34   4         26    5b     68     33   3
 7     43     2d     6e   n         27    2f     5b     74   t
 8     37     43     74   t         28    58     2f     77   w
 9     68     37     5f   _         29    6b     58     33   3
10     1c     68     74   t         30    58     6b     33   3
11     28     1c     34   4         31    36     58     6e   n
12     4a     28     62   b         32    69     36     5f   _
13     26     4a     6c   l         33    1a     69     73   s
14     15     26     33   3         34    79     1a     63   c
15     66     15     73   s         35    4d     79     34   4
16     39     66     5f   _         36    23     4d     6e   n
17     4e     39     77   w         37    50     23     73   s
18     26     4e     68   h         38    2d     50     7d   }
19     17     26     31   1
```

![the 39 quantization tables: each table byte XOR the previous one gives one flag character](assets/03-tables.png)

### Solver and verification

The decoded 39-character string is the flag:

![terminal: solver output, 39 DQT tables, XOR difference, flag](assets/04-solver.png)

I wrote `solve/jpeg-quantization-seance/solve.py` to repeat the solve (attached): it parses the JPEG markers, checks that every DQT table is 64 copies of one byte, takes the 39 table bytes, XORs each with the previous one, verifies that the prefix XOR of the flag reproduces all 39 bytes and checks the flag. My working notes are in `notes.md`.

## Why it worked

- A JPEG can legally carry any number of DQT segments for the same table id; a decoder only needs the last definition before the scan, so extra tables are free hiding space. Here there are 39 DQT tables for a 1x1 image, which is the giveaway.
- All 64 entries of each table are the same byte, so each table really carries just one byte of data; the repeated value is the signal, not noise.
- The table bytes are not the flag text: they are the running XOR (prefix XOR) of the flag, so the flag is the XOR difference between consecutive tables (`v[i] ^ v[i-1]`, with the first table XORed against zero).
- The first table byte `0x69` = `i` matching the flag prefix was enough to guess the differential XOR; the next three differences immediately produced `d`, `k`, `{`.
- The 39 DRI segments (restart interval 8) and the single zero scan byte are filler that keeps the file a valid, previewable 1x1 JPEG.

## Flag

```
idk{qu4nt_t4bl3s_wh1sp3r_b3tw33n_sc4ns}
```
