# Garbage Day

**Category:** Programming
**Author or team:** zham (0xZen)
**Tools:** C++, Compiler Explorer, tio.run

## Challenge

> You are implementing a tiny deterministic memory allocator. The memory arena contains addresses from 0 through capacity - 1. Initially, the entire arena is one free block.
>
> The allocator uses **first fit by increasing address**.
>
> **Input**
>
> The first line contains capacity q.
>
> Each of the next q lines is one operation:
>
> - `A id size alignment`: Allocate size bytes with the requested alignment.
> - `F id`: Free the allocation with identifier id.
> - `Q`: Print allocator statistics.
>
> For an allocation, examine free intervals in increasing starting-address order. For a free interval `[start, end)`, compute the smallest address `x >= start` that is divisible by alignment.
>
> The allocation fits if `x + size <= end`. Use the first free interval where it fits.
>
> When an allocation succeeds, the alignment gap before it and the unused suffix after it remain free intervals. On failure, print -1.
>
> An allocation ID may be active only once. A duplicate active ID fails with -1.
>
> For `F id`, print OK if the ID is currently allocated, free its interval, and coalesce any adjacent free intervals. If the ID is not active, print -1.
>
> For `Q`, print four integers: `free_bytes largest_free_block free_block_count allocated_blocks`.
>
> **Output**
>
> Print one line for each operation, in order.
>
> - A: Allocated address or -1.
> - F: OK or -1.
> - Q: Four allocator statistics.
>
> **Constraints**
>
> - 1 <= capacity <= 1000000000
> - 1 <= q <= 10000
> - 1 <= size <= capacity
> - alignment is a power of two, between 1 and 1048576.
> - IDs contain 1 to 24 non-whitespace characters.

The sample from the statement:

```
32 6
A x 8 16
A y 8 16
Q
F x
A z 12 8
Q
```

The sample output given in the statement is:

```
0
16
16 8 2 2
OK
0
12 8 2 2
```

Programming, 300 points, 110 solves, author Zemi. Like the other programming challenges there is no handout: the statement, a browser source editor and a Submit button, judged against hidden tests, so the accepted program is the answer.

![the Garbage Day dialog, part 1: statement and the three operations](assets/01-challenge.png)

![the Garbage Day dialog, part 2: constraints, sample input and output, source editor](assets/02-dialog-format.png)

## What I tried

Read the allocator rules and simulated the free list. Sorted intervals, coalescing on free, and the four query values.

## Solution

### The allocator model

The arena is kept as a list of disjoint free intervals `[start, end)` sorted by start, initially the single interval `[0, capacity)`. Allocations are kept in a small table of `(id, address, size, active)` entries.

**Allocation.** Scan the free intervals in increasing address order. For `[start, end)` the first address that satisfies the alignment is

```
x = ceil(start / alignment) * alignment = (start + alignment - 1) / alignment * alignment
```

The request fits in this interval if `x + size <= end`; the first interval that fits is used (first fit). The used range `[x, x + size)` is cut out, so the interval is replaced by up to two free pieces:

- the alignment gap `[start, x)`, if `x > start`;
- the unused suffix `[x + size, end)`, if `x + size < end`.

A failed allocation prints `-1` and leaves the free list untouched. A duplicate active ID also fails before any scan.

**Free.** If the ID is active, its interval `[addr, addr + size)` is inserted into the free list in sorted position and coalesced with the next interval (if it starts exactly at the new end) and with the previous one (if it ends exactly at the new start). Both merges can happen for the same free, so a hole surrounded by free memory becomes one block again.

**Statistics.** `free_bytes` is the sum of all free interval lengths, `largest_free_block` the maximum length, `free_block_count` the number of intervals, `allocated_blocks` the number of active allocations.

![Garbage Day: the sample arena, alignment gap, first fit, free list and coalescing](assets/03-allocator.png)

With `q <= 10000`, the free list has at most `1 + 2q <= 20001` intervals (every allocation can split one interval into two), so a flat array of `2 * M = 20010` entries with linear scans is plenty: `O(q^2)` simple operations, far under a second in C++.

### The accepted code, section by section

The accepted C++ program is `solve/garbage-day/solve.cpp`, 114 lines. The two figures below show the whole file with each block highlighted and explained in the matching numbered box.

### Part 1: free-list arrays, `find()`, setup and `A` (lines 1-68)

![annotated code, part 1: free-list arrays, find(), setup and the A operation](assets/04-code-1.png)

- **1. Free list and allocation table.** `fs`/`fe` hold the free intervals `[fs[i], fe[i])` sorted by address and `fn` is their count; `ids`, `as_`, `asz`, `act` store each allocation's ID, address, size and active flag (`an` entries). Everything is `long long` where addresses are involved because `capacity` can be `10^9`.
- **2. `find(id)`.** A linear scan over the active allocations; used for the duplicate check in `A` and to locate the allocation in `F`.
- **3. Setup.** Read `capacity` and `q`; the arena starts as one free interval `[0, capacity)`.
- **4. Read the operation; duplicate check.** For `A`, read `id`, `size` and `alignment`; if the ID is already active, print `-1` and skip.
- **5. First fit with alignment.** Scan free intervals in increasing address; `x = (fs[i] + al - 1) / al * al`; the request fits when `x + size <= fe[i]`.
- **6. Split the interval.** The used range `[x, x+size)` is cut out and the gap `[s, x)` and suffix `[x+size, e)` (zero, one or two pieces) stay free; the array is shifted right or left to make room or close the gap.
- **7. Record and print.** Store ID, address and size, mark the allocation active, print `x`; if no interval fit, print `-1`.

### Part 2: `F` (insert and coalesce) and `Q` (lines 69-114)

![annotated code, part 2: F with insert and both coalescing steps, and Q statistics](assets/05-code-2.png)

- **1. `F`: find and deactivate.** Unknown or already inactive IDs print `-1`; otherwise clear `act[k]` and rebuild the allocation's interval `[s, e)`.
- **2. Insert sorted by start.** Find the first free interval whose start is after `s`, shift the tail right and insert `[s, e)`.
- **3. Coalesce with the next block.** If the next interval starts exactly at `e`, extend this one to its end and shift the tail left.
- **4. Coalesce with the previous block.** If the previous interval ends exactly at `s`, extend it to `e` and remove this one. Doing next first and previous second means a hole with free neighbours on both sides becomes one block in one free.
- **5. `Q`: statistics.** Sum the interval lengths, take the maximum, count the intervals (`fn`) and the active allocations; print the four integers.

### Running it in an online compiler

The accepted source was run in Try It Online (tio.run, C++ gcc) with the sample input. The output matches the statement line for line: `0`, `16`, `16 8 2 2`, `OK`, `0`, `12 8 2 2`.

![Try It Online: the accepted C++ source, the sample stdin and the sample stdout](assets/06-online-compiler.png)

The sample by hand: `A x 8 16` puts x at 0 (`[0,8)`, free `[8,32)`); `A y 8 16` rounds 8 up to 16, so y is at 16 (`[16,24)`, free `[8,16)` and `[24,32)`), giving `Q = 16 8 2 2`. `F x` frees `[0,8)` and coalesces it with `[8,16)` into `[0,16)`. `A z 12 8` fits in `[0,16)` at 0 (`[0,12)` used, `[12,16)` free), so `Q = 12 8 2 2`.

### Testing

The test script `solve/garbage-day/run_tests.py` (which runs `work/garbage-day/scr/test_solve.py`) compiles and runs the accepted source through the Compiler Explorer (godbolt.org) API with `g++ 13.2 -O2` and compares the output with a naive Python allocator that keeps the free list as a list of intervals:

- the sample;
- ten edge cases: alignment gap before an allocation, no fit because of alignment, duplicate active ID and reuse after free, freeing an unknown or inactive ID, coalescing with next then previous, full arena, `size == capacity` with alignment, size 1 at the far end, alignment 1 filling holes, a 24-character ID with capacity `10^9`;
- 60 random allocator traces (`capacity <= 64`, `q <= 40`);
- a medium case `q = 3000`, `capacity = 10^6`, fully compared with the naive allocator;
- a large case `q = 10000`, `capacity = 10^9` with sizes up to 5,000,000 and alignments up to `2^20`: 141 ms of execution time, and the test script replays the naive allocator to check every output line that the site returned (the site truncates stdout at about 30 KB, so the first 2745 of the 10000 lines were compared, all equal).

The full test output from the last run is:

```
Garbage Day - tests (Compiler Explorer API, g++ 13.2 -O2)
solver : solve/garbage-day/solve.cpp
sample : expected 0,16,16 8 2 2,OK,0,12 8 2 2 -> OK
edge   : alignment gap before allocation              OK
edge   : no fit because of alignment                  OK
edge   : duplicate active id then reuse after free    OK
edge   : free unknown or inactive id                  OK
edge   : coalesce with next then previous             OK
edge   : full arena                                   OK
edge   : size equals capacity with alignment          OK
edge   : size 1 at the far end                        OK
edge   : alignment 1 fills holes exactly              OK
edge   : 24-character id and capacity 1e9             OK
stress : 60 random allocator traces (capacity <= 64, q <= 40) vs naive simulation: all OK
medium : q=3000, capacity 10^6 vs naive simulation: OK (3000 output lines, 1.4 s round trip)
large  : q=10000, capacity 10^9, exec 141 ms, 2745 output lines checked against the naive allocator (stdout truncated by the site): OK
total time 47 s; RESULT: sample, 10 edge cases, 60 random + 1 medium + 1 large test all passed
```

### Solver and verification

The source was submitted through the challenge form and accepted. Solver: `solve/garbage-day/solve.cpp`. Test scripts, capture scripts and figure sources are in `work/garbage-day/`.

## Why it worked

- First fit with alignment is a single scan: for each free interval in address order compute `x = (start + al - 1) / al * al` and take the first one with `x + size <= end`.
- Cutting `[x, x+size)` out of `[s, e)` leaves zero, one or two free intervals; tracking `cnt` and shifting the array by `cnt - 1` handles all three cases uniformly.
- Freeing must coalesce on both sides. Doing the next merge first and the previous merge second keeps the indices correct without recomputing them.
- The free list size is bounded by `1 + 2q <= 20001`, so `M = 10005` allocations and `2 * M` free intervals are enough and `O(q^2)` linear scans are fast for `q <= 10000`.
- Addresses, sizes and statistics need `long long`: `capacity` is up to `10^9` and `free_bytes` can reach `capacity`.
- Alignment gaps and suffixes must stay in the free list; ignoring the gap would return unaligned addresses or lose memory for later first-fit scans.

## Flag

No flag string for this challenge. The source submitted through the challenge form was accepted; the solver is in `solve/garbage-day/`.
