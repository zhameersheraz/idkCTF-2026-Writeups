# M1cro$oft

**Category:** Rev
**Author or team:** zham (0xZen)
**Tools:** Python 3, SAT solver

## Challenge

> The hardware simulator license has expired, but the spreadsheet still holds a trace of the transmission. Recover it. Flag format: idk{<64 lowercase hexadecimal characters>}

Rev, 500 points, 112 solves, author Multiflora_Rose. The handout is `m1crosoft.xlsx` (184,852 bytes), a workbook with a single sheet called `Terminal`.

![the M1cro$oft challenge dialog](assets/01-challenge.png)

There is no macro, no VBA project and no external link in the file. `unzip -l` shows six XML parts, and `xl/worksheets/sheet1.xml` alone is 1.6 MB. The visible part of the sheet is small: `RESET` (B5) = 1, `TARGET` (C5) = 0, `LANE` (D5) = 0, `BATCH` (E5) = 0, a 64-character `ROUTE (A/B)` in B15 filled with A, a `STATUS` cell (C8), a `FRAMES` cell (H8), and a `SESSION` cell (B10) that joins K22:K55 with `TEXTJOIN` once the 32 flags L22:L55 are all 1. The instruction line reads `RESET 1 -> 0, TARGET advances, LANE 0/1, recalculate`.

Everything else sits in 15,660 hidden rows.

## What I tried

Opened the workbook: it is a clocked NAND/NOR netlist. Ran the frames with the default route, then used a SAT model to recover the route bits.

## Solution

### The sheet is a netlist

Unzipping the workbook and reading the formulas row by row gives a clocked logic circuit flattened into column B:

| Rows | Count | What they are |
|---|---|---|
| B29..B720 | 692 | master D flip-flops |
| B721..B1412 | 692 | slave D flip-flops (their outputs are Q0..Q691) |
| B1413..B15678 | 14,266 | combinational gates: 6,681 NAND, 6,474 NOR, 1,111 NOT |
| J22..J3703 | 3,682 | ROM entries, values 0, 4, 5, 6, 7 |

The master latches load their next value at `MOD(B18,162) >= 83`; the slave latches copy the master at `MOD(B18,162) < 78`. The clock B18 therefore advances 162 ticks per frame, and the circuit makes one state transition per 162-tick frame. B19 is the frame counter, clamped to 0..3682.

The inputs are packed into a few cells:

- `B20 = INDEX(J22:J3703, INT(B18/162))` for frames 1..3682 (else 0): one 3-bit ROM symbol per frame.
- `B24 = (B18 < 162)`: high only on the first frame.
- `B25, B26, B27`: bits 2, 1 and 0 of the ROM symbol.
- `B28` is `LANE`: with `BATCH` = 1 it takes one character of B15 every 57 frames (`MID(B15, INT((INT(B18/162)-1)/57)+1, 1) = "B"`), with `BATCH` = 0 it is the manual `LANE` cell D5.

The outputs are the first 20 slave bits, B721..B740: E20, E18 `FRAME OK`, E19 `FRAME ERROR`, B724 (byte strobe), D18 (byte, B725..B732), F18 `DRAIN`, and F19 `FRAMES` (a 7-bit count).

### Frames, lanes and CRC-8

Each ROM frame is 57 symbols: one 0 symbol (sync) followed by 56 data symbols. A data symbol is a 3-bit value 4..7, which is `1 OR (laneA << 1) OR laneB`; the receiver samples the bit of the lane selected by B28. That gives 56 bits per frame, and 56 bits are seven bytes read MSB first:

- b0..b4: payload
- b5: frame number 0..63
- b6: CRC-8, polynomial 0x07, init 0, over b0..b5

![one ROM frame: 57 symbols, symbol layout, 7 bytes](assets/02-frame-format.png)

Frame 0 decodes to `96 42 00 be 8a 00 7a` on lane A and `96 42 00 be aa 00 d4` on lane B. Both are valid CRC-8 frames with index 00. That holds for all 64 frames on both lanes: every frame has a valid CRC-8 and the index counts 0..63. The 64 frames use 3,648 symbols; the ROM ends with 34 zeros: the sync at J[3648], the 32 zeros consumed by the drain frames, and one spare.

### Running the circuit with the default route

I extracted the netlist from the XML and implemented the 162-tick frame model in Python (`solve/m1crosoft/solve.py`). With the default `ROUTE` of 64 A characters and `BATCH` = 1 the receiver reports 64 `FRAME OK`, 0 `FRAME ERROR`, F19 = 64, and then stops: `DRAIN` (F18) never becomes 1, the byte strobe B724 is never set, K22:K55 stay empty and `SESSION` stays empty.

![terminal: all-A route gives 64 FRAME OK but no drain](assets/03-all-a.png)

The same happens with 64 B characters, with an alternating AB route, and with `BATCH` = 0 and either manual lane. `FRAME OK` is only the CRC-8 and frame-number check, and both lanes carry valid frames, so the status cell cannot tell the route apart. The route is what the receiver does with the frame contents after the CRC check.

### What the frames do to the 32-byte buffer

The capture cells are fed by a 32-byte buffer: 256 state bits (Q93..Q100, Q129..Q328, Q594..Q641) read through a 32:1 mux per bit, selected by the 5-bit counter Q58..Q62 during drain. The two opcodes split the 64 frames in two groups.

Frames 0..47 (48 frames) have `b0 >> 5 = 4`, `b1 >> 5 = 2` and `b2 = 0`. Each of them performs two byte writes into the 32-byte buffer:

- address A = `(b0 & 31) + offset` mod 32, address B = `(b1 & 31) + offset` mod 32;
- the written values are derived from b3, b4 and the current buffer contents;
- writing both bytes to the same address raises `FRAME ERROR` and suppresses the write;
- the offset is updated from the frame data, so changing a frame changes the write addresses of later frames too.

Frames 48..63 (16 frames) have `b0 >> 5 = 6` and `b1 >> 5 = 1`. They do not write the buffer. They run checks and raise sticky error flags (Q690 and Q691). In the all-A run the first of them, frame 48, already sets Q690 = 1.

The drain next-state logic checks the frame counter (F19 = 63), the sticky flags Q690 and Q691, and a data-dependent condition at the 64th frame check. When all of it passes, F18 (`DRAIN`) becomes 1 after the last data bit of frame 63. Then B724 is 1 for 32 consecutive spreadsheet frames (3650..3681), D18 carries the buffer bytes, and K22:K55 / L22:L55 fill `SESSION`.

![the 64-frame pipeline: 48 write frames, 16 check frames, 32 drain frames](assets/04-pipeline.png)

### Recovering the route with SAT

The only unknown is the 64-character route: one bit per frame, choosing lane A or lane B. That is 2^64 routes, and the 48 write frames plus the 16 check frames mix those bits through the 32-byte buffer, so guessing or local search is hopeless.

The sheet is already a Boolean netlist, so I modelled it as a SAT problem: every gate row becomes a Tseitin clause (NOT, NAND, NOR), the flip-flops are unrolled frame by frame with the 162-tick master/slave behaviour, the 64 route characters are left as free variables, and the capture condition (DRAIN and the 32 capture strobes L22:L55) is asserted. The solver returned:

```
AAAAAAABABAAAAABBBABAABBBBBBBBBBABBABABBBBABBAABAAABBAABBBABABBB
```

The route has 29 A characters and 35 B characters. Flipping any single character I tried (0-based positions 0, 10, 24, 47, 48 and 63) keeps the 64 `FRAME OK` and 0 `FRAME ERROR` status but loses the drain, which is why the status display never gives the route away.

### Solver and verification

Replaying the route through the extracted netlist gives `FRAME OK #64` with `DRAIN = 1` at frame 3649, then 32/32 captured bytes on frames 3650..3681:

```
79 1e 4d a6 50 21 2d 4b 62 bc f3 e3 77 56 43 94
5c fa fb 03 38 93 3f 8e da e8 ba 9e 83 c0 03 4f
```

`SESSION` is their 64-character hex string, so the flag is:

![terminal: the solver with the recovered route captures 32 bytes and prints the flag](assets/05-solver.png)

I wrote `solve/m1crosoft/solve.py` to repeat the solve (attached): it extracts the netlist from the workbook, replays the recovered route for the 3682 spreadsheet frames, decodes the first ROM frame on both lanes, checks the 64 FRAME OK, the DRAIN state and the 32 capture strobes, and prints the 32 bytes and the flag. The route itself is in `solve/m1crosoft/route.txt`; the SAT model that produced it treats the 64 route characters as unknowns and asserts the capture condition. My working notes are in `notes.md`.

## Why it worked

- A spreadsheet can be a netlist: this workbook has 692 master/slave flip-flops and 14,266 gates in hidden rows, no macros and no external links.
- The 162-tick frame with master loading at phase 83..161 and slave at phase 0..77 is how the sheet gets a clock out of iterative recalculation; the state advances once per frame.
- `FRAME OK` is not acceptance. Both lanes carry valid CRC-8 frames, so every frame passes the CRC and index check whichever lane is selected.
- The 3-bit ROM symbols are a valid bit plus one bit per lane, and the route is one lane bit per 57-symbol frame; 64 frames give 64 route bits.
- 64 unknown bits are far too many to brute force but small for SAT: bit-blast the gates, leave the route free and constrain the capture.
- The 16 check frames and the sticky error flag Q690 are the gate before DRAIN; the flag only appears when the 32-byte buffer satisfies them.

## Flag

```
idk{791e4da650212d4b62bcf3e3775643945cfafb0338933f8edae8ba9e83c0034f}
```
