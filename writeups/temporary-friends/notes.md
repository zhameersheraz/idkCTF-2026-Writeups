# Temporary Friends - working notes

## Handout

- No files. Browser-based programming challenge (source editor + Submit button).
- Category: programming. 400 points, 101 solves, author Zemi.
- No flag string: the submitted source is judged against the hidden tests.

## Statement

- Undirected graph, n vertices (1..n), q operations; parallel edges and self-loops allowed.
- Operations:
  - `+ id u v`: add undirected edge id between u and v (id unique in the test case).
  - `- id`: remove the currently active edge id.
  - `? u v`: print YES if connected, else NO.
  - `S u`: print size of the connected component containing u.
  - `C`: print the current number of connected components.
- Output one line per query operation (?, S, C), in order.
- Constraints: 1 <= n, q <= 200000.

- Sample: 5 7 / C / + e1 1 2 / ? 1 2 / + e2 2 3 / S 1 / - e1 / C -> 5, YES, 3, 4.

## Approach

- Offline dynamic connectivity: each edge is active on one interval [est, eend] (eend = remove_time - 1, or q-1 if never removed).
- Segment tree over time [0, q-1]; each edge's interval is stored in O(log q) nodes.
- DFS over the tree with a rollback DSU (no path compression, union by size, stack of attached roots, comps counter);
  enter node: union its edges; leaf: answer query; exit: undo merges in LIFO order.
- Edge IDs -> edge index via open-addressing FNV-1a hash table (HS = 2^19).
- Two-pass flat build of per-node edge lists: mode 0 counts into start[node+1], prefix sums, allocate ent, fillp = start;
  mode 1 writes edge indices into ent[fillp[node]++].
- Complexity O((q + e) log q) unions/finds, O(q log q) memory.

## Tooling / presentation (programming category: online compiler + code walkthrough, no Kali)

- Tests: Compiler Explorer API (`scr/ce.py`, `scr/test_solve.py`; g++ 13.2 -O2) vs a naive Python DSU rebuild per query.
- Online run: Try It Online (tio.run, C++ gcc) sample -> assets/07-online-compiler.png.
- Code walkthrough: `scr/make_code_figs.py` (shared `work/code_figs_cpp.py`) -> 04-code-1.png (lines 7-53),
  05-code-2.png (lines 55-91), 06-code-3.png (lines 93-145); concept diagram 03-offline.png (timeline + tree + rollback).

## Tests (`scr/test_solve.py`)

- sample OK; 8 edge cases OK (self loop, parallel edges, bridge removal, add/remove/add, n=1, 24-char id, grow/shrink, C).
- 60 random traces (n <= 8, q <= 40) vs naive DSU rebuild: all OK.
- medium n=300, q=3000 vs naive: OK (735 output lines).
- large n=200000, q=172283: exec 243 ms, 2407 query lines, final C=191240 matches independent Python DSU on remaining edges.

## Artifacts

- `solve/temporary-friends/solve.cpp` (accepted, 145 lines).
- `work/temporary-friends/scr/`: `ce.py`, `test_solve.py`, `make_code_figs.py`.
- `work/temporary-friends/out/`: `sample.in`, `test_run.txt`, `tio_sample.png/.json`.
- `writeups/temporary-friends/assets/`: `01-challenge.png`, `02-dialog-format.png`, `03-offline.png`, `04-code-1.png`,
  `05-code-2.png`, `06-code-3.png`, `07-online-compiler.png`, `raw/`.

## Status

- [x] statement read; sample checked by hand
- [x] offline dynamic connectivity (segment tree over time + rollback DSU) implemented and accepted
- [x] online compiler run (tio.run) captured
- [x] code walkthrough figures with highlighted blocks
- [x] sample, 8 edge cases, 60 random + medium + large tests pass
- [x] write-up, notes, figures
