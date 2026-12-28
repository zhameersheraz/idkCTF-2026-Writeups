# Dead Reckoning - working notes

## Handout

- No files. Browser-based programming challenge (source editor + Submit button).
- Category: programming. 200 points, 128 solves, author Zemi.
- There is no flag string: the submitted source is judged against the hidden tests.

## Statement

- Undirected weighted graph: n nodes numbered 1..n, m roads, start s, destination t.
- One express pass usable on at most one road; that road costs floor(w / 2) instead of w.
  May be used zero or one times, on any single road in the route.
- Output: minimum possible route cost, or -1 if t is unreachable.
- Constraints: 1 <= n <= 100000, 0 <= m <= 200000, 1 <= w <= 1000000000.
- Sample: `5 6 1 5` with edges (1,2,10) (2,5,10) (1,3,2) (3,4,2) (4,5,20) (2,3,3) -> `10`
  (route 1-3-2-5, pass on 2-5: 2 + 3 + 5 = 10).

## Approach

- Layered graph: state `(v, used)` with `used in {0, 1}`; `2 * (n + 1)` states, encoded `2*v + used`.
- Transitions for a road (u, v, w): (u,0)->(v,0) cost w; (u,1)->(v,1) cost w; (u,0)->(v,1) cost w//2.
- Start (s, 0) at 0; answer min(dist[t,0], dist[t,1]); print -1 if both are infinity.
- Dijkstra with heapq; non-negative costs (w//2 >= 0, w=1 becomes a free road).
- O((n + m) log n) time, O(n + m) memory.

## Tests (`work/dead-reckoning/scr/test_solve.py`)

- sample -> 10.
- edge cases: s==t -> 0; no roads -> -1; single edge w=1 -> 0; w=2 -> 1; w=7 -> 3; unreachable -> -1;
  detour cheaper -> 2; parallel edges -> 1; pass on the big road -> 54.
- stress: 300 random graphs (n <= 8, m <= 12, w <= 30) against brute-force enumeration of all simple
  paths and every pass placement -> all OK.
- max: n=100000, m=200000 (chain + random roads) -> answer 3730983235, 4.87 s including process start.
- chain: n=100000, one road of weight 1e9 -> 99998 + 500000000 = 500099998, OK.

## Presentation (programming category: online compiler + code walkthrough, no Kali)

- Code walkthrough figure `04-code.png` rendered by `work/dead-reckoning/scr/make_code_fig.py` (shared
  `work/code_figs_py.py`): solve.py lines 14-53 with 7 highlighted blocks (input, adjacency, layered dist,
  pop/decode, normal edge, express edge, answer) and numbered explanation boxes.
- Online compiler run: Try It Online (tio.run, Python 3) via `work/string-surgery/scr/tio_capture.mjs`
  (`... python3`), annotated with `work/annotate_tio.py` -> `05-online-compiler.png` (sample stdin, stdout 10).
- The earlier Kali terminal renders (04-sample.png, 05-tests.png) were dropped; test results are in the
  writeup as a text block.

## Artifacts

- `solve/dead-reckoning/solve.py` (accepted program).
- `work/dead-reckoning/scr/test_solve.py` (sample, edge, stress, max-size, chain tests), `make_code_fig.py`.
- `work/dead-reckoning/out/`: `sample.in`, `sample_out.txt`, `test_run.txt`, `tio_sample.png/.json`.
- `writeups/dead-reckoning/assets/`: `01-challenge.png`, `02-dialog-format.png`, `03-model.png`, `04-code.png`,
  `05-online-compiler.png`, `raw/` (01/02 dialogs, 05-tio-raw.png/.json).

## Status

- [x] statement read, sample checked by hand (route 1-3-2-5 with pass on 2-5 -> 10)
- [x] layered-graph Dijkstra implemented
- [x] sample, 9 edge cases, 300 random stress graphs vs brute force, max-size and chain tests pass
- [x] write-up, notes, figures
