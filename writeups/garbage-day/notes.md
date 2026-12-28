# Garbage Day - working notes

## Handout

- No files. Browser-based programming challenge (source editor + Submit button).
- Category: programming. 300 points, 110 solves, author Zemi.
- No flag string: the submitted source is judged against the hidden tests.

## Statement

- Deterministic allocator: arena addresses 0..capacity-1, initially one free block; first fit by increasing address.
- Operations:
  - `A id size alignment`: allocate size bytes with alignment; print address or -1.
  - `F id`: free allocation id; print OK or -1.
  - `Q`: print `free_bytes largest_free_block free_block_count allocated_blocks`.
- For free interval [start, end): x = smallest address >= start divisible by alignment; fits if x + size <= end;
  first such interval is used; gap [start, x) and suffix [x+size, end) stay free.
- Allocation ID active only once; duplicate active ID -> -1. F on inactive ID -> -1; coalesce adjacent free intervals.
- Constraints: 1 <= capacity <= 1e9; 1 <= q <= 10000; 1 <= size <= capacity; alignment power of two 1..1048576;
  IDs 1..24 non-whitespace chars.
- Sample: 32 6 / A x 8 16 / A y 8 16 / Q / F x / A z 12 8 / Q -> 0, 16, 16 8 2 2, OK, 0, 12 8 2 2.

## Approach

- Free list fs/fe sorted by start, max 1+2q <= 20001 entries (M=10005, arrays 2*M); allocation table ids/as_/asz/act.
- A: duplicate check via linear find(id); scan intervals in order; x = (fs + al - 1) / al * al; if x + size <= fe:
  replace the interval by up to two free pieces ([s,x) gap, [x+size,e) suffix), shift by cnt-1; record; print x.
- F: find active id; mark inactive; insert [addr, addr+size) by start; coalesce next then prev.
- Q: sum interval lengths, max length, fn, active count.
- long long for capacity/addresses/sizes/statistics.

## Tooling / presentation (programming category: online compiler + code walkthrough, no Kali)

- Tests: Compiler Explorer API (`scr/ce.py`, `scr/test_solve.py`; g++ 13.2 -O2) with a naive Python interval allocator.
- Online run: Try It Online (tio.run, C++ gcc) sample -> assets/06-online-compiler.png (`work/string-surgery/scr/tio_capture.mjs`,
  `work/annotate_tio.py`).
- Code walkthrough: `scr/make_code_figs.py` (shared `work/code_figs_cpp.py`) -> 04-code-1.png (lines 1-68), 05-code-2.png
  (lines 69-114); concept diagram 03-allocator.png.

## Tests (`scr/test_solve.py`)

- sample OK; 10 edge cases OK (alignment gap, alignment failure, duplicate id, free unknown/inactive, coalesce both sides,
  full arena, size==capacity with alignment, size 1 at far end, alignment 1 holes, 24-char id + capacity 1e9).
- 60 random traces (capacity <= 64, q <= 40) vs naive Python: all OK.
- medium q=3000, capacity 1e6 vs naive: OK (3000 output lines).
- large q=10000, capacity 1e9: exec 141 ms; Compiler Explorer truncates stdout at ~30 KB, the test script replayed the naive
  allocator and checked the first 2745 lines: all equal.

## Artifacts

- `solve/garbage-day/solve.cpp` (accepted, 114 lines).
- `work/garbage-day/scr/`: `ce.py`, `test_solve.py`, `make_code_figs.py`.
- `work/garbage-day/out/`: `sample.in`, `test_run.txt`, `tio_sample.png/.json`.
- `writeups/garbage-day/assets/`: `01-challenge.png`, `02-dialog-format.png`, `03-allocator.png`, `04-code-1.png`,
  `05-code-2.png`, `06-online-compiler.png`, `raw/`.

## Status

- [x] statement read; sample checked by hand
- [x] free-list allocator implemented and accepted
- [x] online compiler run (tio.run) captured
- [x] code walkthrough figures with highlighted blocks
- [x] sample, 10 edge cases, 60 random + medium + large tests pass
- [x] write-up, notes, figures
