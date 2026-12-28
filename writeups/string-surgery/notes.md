# String Surgery - working notes

## Handout

- No files. Browser-based programming challenge (source editor + Submit button).
- Category: programming. 300 points, 116 solves, author Zemi.
- There is no flag string: the submitted source is judged against the hidden tests.

## Statement

- Mutable sequence of n integers, 1-indexed, inclusive ranges.
- q operations:
  - `R l r`: reverse subarray l..r
  - `C l r k`: rotate subarray l..r right by k positions (k may be larger than the length)
  - `M l r p`: remove subarray l..r, insert before position p of the shortened sequence (p in 1..len+1)
  - `S l r`: print sum of subarray l..r
  - `G i`: print value at position i
- Output one line per S or G; mutations produce no output.
- Constraints: 1 <= n, q <= 200000; -1e9 <= a[i] <= 1e9; 0 <= k <= 1e18; all indices valid.
- Sample: `5 6 / 1 2 3 4 5 / S 1 5 / R 2 4 / G 2 / C 1 5 2 / S 2 4 / G 1` -> `15 4 10 2`.

## Approach

- Implicit treap (FHQ): in-order traversal = sequence. Arrays Lc/Rc/sz/rv/pr/val/sm; node 0 = null.
- `upd` pulls size and sum; `app` = lazy reverse (swap children, toggle rv); `push` propagates before descending.
- `split(t, k)` -> (first k, rest); `merge(a, b)` by priority. Both O(log n) expected.
- Priorities from xorshift32 (`nxt()`), fixed seed 2463534242.
- Fast input: `getchar_unlocked` + `rd()` (handles '-' and 64-bit k).
- Operations: R = split(l-1), split(len), app, merge x2; C = kk=k%len, split, split(len-kk), swap pieces; M = split x2, merge rest, split(p-1), insert; S = split x2, print sm[b], merge; G = split(i-1), split(1), print val[b], merge.
- `long long` for val/sm/ans (sums up to 2e14), `%lld`.

## Tooling

- No local C++ compiler: tests compile and run `solve/string-surgery/solve.cpp` through the Compiler Explorer API
  (`work/string-surgery/scr/ce.py`, g++ 13.2 -O2, stdin passed in the request).
- Online compiler screenshot: Try It Online (tio.run, C++ gcc) via `scr/tio_capture.mjs` (fills #code, #input,
  clicks #run, waits for #output, saves PNG + element rects JSON) and `scr/annotate_tio.py` (yellow boxes + labels).
- Code walkthrough figures: `scr/make_code_figs.py` renders the source with line numbers, coloured highlight
  bands and numbered explanation boxes (04-code-1.png lines 1-88, 05-code-2.png lines 90-144, 03-treap.png concept).

## Tests (`work/string-surgery/scr/test_solve.py`)

- sample -> 15,4,10,2 OK.
- 10 edge cases OK: single element (R/G, C by 1e18), rotate by 0/len/1, move to front/end/onto itself,
  move single element, reverse then rotate, negative values and big sums.
- 60 random cases (n <= 10, q <= 25, k <= 1e18) vs naive Python list simulation: all OK.
- medium n=q=3000 vs naive: OK (1119 output lines, 2.5 s compile+run).
- large n=q=200000: 6.8 MB stdin, 7.2 s round trip, exec 768 ms; final `S 1 n` equals the initial total sum.

## Artifacts

- `solve/string-surgery/solve.cpp` (accepted program, 144 lines).
- `work/string-surgery/scr/`: `ce.py`, `test_solve.py`, `tio_capture.mjs`, `annotate_tio.py`, `make_code_figs.py`, probes.
- `work/string-surgery/out/`: `sample.in`, `test_run.txt`, `tio_sample.png`, `tio_sample.json`.
- `writeups/string-surgery/assets/`: `01-challenge.png`, `02-dialog-format.png`, `03-treap.png`, `04-code-1.png`,
  `05-code-2.png`, `06-online-compiler.png`, `raw/`.

## Status

- [x] statement read; sample checked by hand (15, 4, 10, 2)
- [x] implicit treap + lazy reverse implemented and accepted
- [x] online compiler run (tio.run) with sample stdin/stdout captured
- [x] code walkthrough figures with highlighted blocks and explanations
- [x] sample, 10 edge cases, 60 random + medium + large tests pass (Compiler Explorer API)
- [x] write-up, notes, figures
