# Nighttime Shift - working notes

## Handout

- No files. Browser-based programming challenge (source editor + Submit button).
- Category: programming. 500 points, 114 solves, author Zemi.
- No flag string: the submitted source is judged against the hidden tests.

## Statement

- n jobs, T time slots; slot t has capacity capacity[t].
- Job i: release r, deadline d, preferred p, move_cost mv, skip_cost sk.
  - assign to one slot t with r <= t <= d and remaining capacity: penalty |t - p| * mv
  - skip: penalty sk
- Each job at most once; a slot receives at most capacity[t] jobs.
- Output: minimum total penalty and the maximum number of scheduled (assigned) jobs among minimum-penalty schedules.
- Constraints: 1 <= n <= 500, 1 <= T <= 200, 0 <= capacity[t] <= n, 1 <= r <= d <= T, 1 <= p <= T, 0 <= mv, sk <= 100000.
- Sample: 3 3 / 1 1 1 / (1,2,1,2,10) (1,3,2,1,10) (2,3,3,2,4) -> 0 3.

## Approach

- Min-cost flow network: S -> job (cap 1, cost 0); job -> slot t in [r,d] (cap 1, cost |t-p|*mv*K);
  job -> SK (cap 1, cost sk*K+1); slot t -> SNK (cap capacity[t], cost 0); SK -> SNK (cap n, cost 0).
  K = 1024.
- Max flow is always n (every job has a skip edge), so SSP sends n units.
  total = K * penalty + skipped, skipped <= 500 < K -> minimizes penalty first, then skipped (maximizes scheduled).
- Decode: penalty = total / K, skipped = total % K, scheduled = n - skipped.
- SSP with Johnson potentials (initial 0, all forward costs >= 0); Dijkstra on reduced costs with a lazy binary heap;
  pot[v] += dist[v] for reached vertices; augment via pe[] with x = to[e^1]; f is always 1.
- V = n + T + 3 <= 703; forward arcs <= n*T + 2n + T + 1 = 101201 (202402 directed) < MAXE 260000;
  at most 500 augmentations.

## Heap sizing finding

- Accepted code sizes the lazy heap arrays hp/hk to MAXV*4 = 3200. A Dijkstra can push up to O(E) duplicates:
  full-window p=1, capacity-1 instances peak at 4624 (n=300, T=150) and 5740 (n=500, T=200) entries -> out-of-bounds writes.
- Accepted code: SIGSEGV on Compiler Explorer for both (exit 139). ASan: global-buffer-overflow WRITE of size 8 in push
  (line 20) called from main (line 70); report saved in out/asan.txt (input out/heap300.in).
- Fixed copy solve_fixed.cpp changes only hp[MAXV*4] -> hp[MAXE] and hk[MAXV*4] -> hk[MAXE] and passes every test.
- The original source was accepted by the judge (114 solves): hidden tests did not trigger the overflow.

## Tooling / presentation (programming category: online compiler + code walkthrough, no Kali)

- Tests: Compiler Explorer API (`scr/ce.py`, `scr/test_solve.py`; g++ 13.2 -O2): brute force (tiny), SPFA reference with
  lexicographic (penalty, skipped) tuple costs, analytic large instances, instrumented heap-peak probe.
- Online run: Try It Online (tio.run, C++ gcc) sample -> 0 3 in 0.236 s -> assets/08-online-compiler.png
  (`work/string-surgery/scr/tio_capture.mjs`, `work/annotate_tio.py`).
- Code walkthrough: `scr/make_figs.py` (shared `work/code_figs_cpp.py`) -> 05-code-1.png (lines 1-36),
  06-code-2.png (lines 37-57), 07-code-3.png (lines 58-96); diagrams 03-flow.png and 04-scaling.png;
  dialogs 01-challenge.png / 02-dialog-format.png via `scr/make_dialog.py`.

## Tests (`scr/test_solve.py`, last run 267 s)

- sample OK on accepted and fixed; 10 edge cases OK.
- 60 random cases (n <= 5, T <= 4) vs brute force: all OK.
- 12 random cases (n <= 14, T <= 8) vs SPFA reference: all OK.
- medium n=40, T=20 vs SPFA: OK (758 15, exec 31 ms).
- largeA zero costs full windows: 0 300 (346 ms); largeB identical jobs closest slots: 28011257 220 (284 ms);
  largeC identical jobs max costs: 49900000 2 (513 ms, fixed 530 ms).
- largeD random n=500, T=200: 12880403 408 (fixed exec 1089 ms, accepted same output).
- largeE n=300, T=150 analytic 28314521 25: fixed OK, accepted SIGSEGV, peak heap 4624 vs 3200.
- largeF n=500, T=200 analytic 48240014 28: fixed OK, accepted SIGSEGV, peak heap 5740 vs 3200.

## Artifacts

- `solve/nighttime-shift/solve.cpp` (accepted, 96 lines, reformatted: indentation + wrapped long lines, logic unchanged).
- `solve/nighttime-shift/solve_fixed.cpp` (hp/hk sized MAXE).
- `solve/nighttime-shift/run_tests.py`.
- `work/nighttime-shift/scr/`: `ce.py`, `test_solve.py`, `make_dialog.py`, `make_figs.py`.
- `work/nighttime-shift/out/`: `sample.in`, `heap300.in`, `asan.txt`, `test_run.txt`, `tio_sample.png/.json`.
- `writeups/nighttime-shift/assets/`: `01-challenge.png`, `02-dialog-format.png`, `03-flow.png`, `04-scaling.png`,
  `05-code-1.png`, `06-code-2.png`, `07-code-3.png`, `08-online-compiler.png`, `raw/`.

## Status

- [x] statement read; sample checked by hand
- [x] min-cost flow model + K = 1024 tie-break understood
- [x] online compiler run (tio.run) captured
- [x] code walkthrough figures with highlighted blocks, flow and scaling diagrams
- [x] sample, 10 edge cases, 60 brute-force, 12 SPFA, medium, 3 analytic large tests pass on accepted code
- [x] heap-stress tests expose hp/hk[MAXV*4] overflow; fixed copy passes all
- [x] write-up, notes, figures
