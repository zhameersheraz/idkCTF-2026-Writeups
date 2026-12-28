# M1cro$oft - rev, 500 - working ledger

## 2026-12-27 - intake

- Event: idktheCTF 2026.
- Challenge: **M1cro$oft**, rev, 500 points, 112 solves, author Multiflora_Rose.
- Handout: `m1crosoft.xlsx` (184,852 bytes), one sheet `Terminal`.
- Description: "The hardware simulator license has expired, but the spreadsheet still holds a trace of the transmission. Recover it. Flag format: idk{<64 lowercase hexadecimal characters>}".
- Player supplied the confirmed flag: `idk{791e4da650212d4b62bcf3e3775643945cfafb0338933f8edae8ba9e83c0034f}`.

## Workbook

- `unzip -l`: 6 XML parts, no VBA, no external links. `xl/worksheets/sheet1.xml` is 1.6 MB.
- Visible cells: B2 title, B4:E4 RESET/TARGET/LANE/BATCH, B5=1, C5=0, D5=0, E5=0, B7 CLOCK, C7 STATUS, H7 FRAMES, B8=B19, C8 status formula, H8=F19, B9 SESSION, B10 TEXTJOIN(K22:K55) when COUNTIF(L22:L55,1)=32, B12 instructions, B14 ROUTE (A/B), B15 = 64 A characters.
- 19,437 cells, 15,660 hidden rows.
- Column B rows 29..720: 692 master DFFs (`MOD(B18,162)>=83` loads D input).
- Column B rows 721..1412: 692 slave DFFs (`MOD(B18,162)<78` copies master B(r-692)).
- Column B rows 1413..15678: 14,266 gates: 6,681 NAND, 6,474 NOR, 1,111 NOT.
- Column J rows 22..3703: 3,682 ROM entries, values {0, 4, 5, 6, 7}; 98 zeros, 64 of them at indices 57*f (0..63) and 34 at the end (3648..3681).

## Clocking and I/O

- B18: 162 ticks per frame, increments until (TARGET+1)*162+79.
- B19 = frame counter = MAX(0, MIN(3682, INT((B18-79)/162)-1)).
- B20 = INDEX(J22:J3703, INT(B18/162)) for frames 1..3681, else 0: one 3-bit symbol per frame.
- B24 = (B18<162), first frame only.
- B25/B26/B27 = symbol bits 2/1/0. B25 = valid; B26 = lane A bit; B27 = lane B bit.
- B28 = LANE. BATCH (E5) = 1: `--(MID(B15, MIN(64,MAX(1,INT((INT(B18/162)-1)/57)+1)),1)="B")`, one route char per 57 frames. BATCH = 0: MOD(INT(D5),2).
- Outputs B721..B740: E20, E18 FRAME OK, E19 FRAME ERROR, B724 strobe, D18 byte (B725..B732), F18 DRAIN, F19 FRAMES (7 bits).
- K22:K55 capture `LOWER(DEC2HEX(D18,2))` at B18 in [162k+76, 162k+79] for k=3650..3681 when D20=1 and D19=167 (both B724=1); L22:L55 set to 1.

## Netlist extraction

- Parsed sheet1.xml into cells; extracted master D inputs, gate formulas (NOT/NAND/NOR), ROM J.
- Built numpy levelized simulator (71 levels): 3682 frames x 14,266 gates, about 10 s per run.
- State Q0..Q691 = slave B721..B1412.

## Frames and lanes

- Each frame is 57 symbols: 0 sync + 56 data symbols.
- Data symbol values 4..7 = 1 | laneA<<1 | laneB; 0 = idle.
- 56 sampled bits = 7 bytes MSB first: b0..b4 payload, b5 frame index 0..63, b6 CRC-8 poly 0x07 init 0 over b0..b5.
- Frame 0 lane A: 96 42 00 be 8a 00 7a (index 00, CRC ok). Lane B: 96 42 00 be aa 00 d4 (index 00, CRC ok).
- All 64 frames on both lanes have valid CRC-8 and sequential index 0..63.
- 64 frames = 3,648 symbols; ROM ends with 34 zeros (sync J[3648], 32 drain zeros, one spare).

## First runs (all dead ends)

- ROUTE = A*64, BATCH=1: 64 FRAME OK, 0 FRAME ERROR, F19=64, DRAIN (F18)=0, B724 never 1, K/L empty, SESSION empty.
- ROUTE = B*64, ABAB..., BATCH=0 LANE=0/1: same 64 FRAME OK, no DRAIN.
- Flipping a payload bit in frame 0 changes the two write slots (address), so lane choice matters to the buffer.
- A frame with a bad CRC gives FRAME ERROR. A frame with wrong index (b5 != expected) gives FRAME ERROR and no writes.
- A frame whose two write addresses collide gives FRAME ERROR and no writes.

## Buffer and write model

- 32-byte buffer = 256 state bits Q93..Q100, Q129..Q328, Q594..Q641; read mux per output bit Q4..Q11 selected by Q58..Q62 (Q57=0 enable). Slot map extracted from the mux (slot -> buffer bit).
- Frames 0..47: opcode (b0>>5, b1>>5) = (4,2), b2 = 0. Two byte writes per frame into the buffer.
  - Real address A = (b0 & 31) + offset mod 32; real address B = (b1 & 31) + offset mod 32 (slot label = bitrev5(real address)).
  - Written values are derived from b3, b4 and the buffer contents (frame 0: value A = b3+b4, value B = g(b3)^b4 with g(0xbe)=0xb3; later frames show the write data also mixes with the buffer, and the same b3 gives different value B in different frames, so the exact value formula was left as a black box).
  - The rolling offset starts 0; it is updated from frame data (changing b3/b4 of frame f changes the addresses of frame f+1; setting b2 != 0 suppresses the write and leaves the offset unchanged).
- Frames 48..63: opcode (6,1). No buffer writes (even the three frames with b2=0 do not write). They run checks and raise sticky flags Q690/Q691. All-A: frame 48 sets Q690=1.
- Drain next-state logic: F19==63, Q690=Q691=0, data-dependent check at 64th frame check. With the right route F18=1 after the last data bit of frame 63.
- Capture: B724=1 for frames 3650..3681, D18 byte -> K22:K55, L22:L55=1, B10 SESSION.

## SAT solve (player)

- The only unknown is the 64-character route (one lane bit per frame).
- Model: gates as Tseitin clauses, flip-flops unrolled frame by frame, 64 route bits free, assert DRAIN / 32 capture strobes.
- Solver returned route:
  `AAAAAAABABAAAAABBBABAABBBBBBBBBBABBABABBBBABBAABAAABBAABBBABABBB` (29 A, 35 B).
- Single-character flips at positions 0, 10, 24, 47, 48, 63 keep 64 FRAME OK but lose DRAIN.

## Replay and flag

- With the route: frame 3649 FRAME OK #64, DRAIN=1; frames 3650..3681 32/32 bytes.
- Bytes: 791e4da650212d4b62bcf3e3775643945cfafb0338933f8edae8ba9e83c0034f.
- Flag: `idk{791e4da650212d4b62bcf3e3775643945cfafb0338933f8edae8ba9e83c0034f}`.
- `solve/m1crosoft/solve.py` re-extracts the netlist and replays the route; local check passes.

## Status

- [x] workbook parsed, netlist extracted, frame format decoded
- [x] all-A/B/alternating runs, buffer and check-frame analysis
- [x] SAT route and flag confirmed by replay
- [x] write-up, notes, solver, figures (yellow highlight boxes + margin labels; raw copies in assets/raw/)
