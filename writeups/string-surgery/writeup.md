# String Surgery

**Category:** Programming
**Author or team:** zham (0xZen)
**Tools:** C++, Compiler Explorer, tio.run

## Challenge

> You are given a mutable sequence of integers. Process a stream of range operations and answer the requested queries.
>
> All positions are 1-indexed, and range endpoints are inclusive.
>
> **Input**
>
> The first line contains n q.
>
> The second line contains n integers, the initial sequence.
>
> The next q lines contain one operation each:
>
> - R l r: Reverse the subarray from l through r.
> - C l r k: Rotate the subarray from l through r to the right by k positions. k may be larger than the subarray length.
> - M l r p: Remove the subarray from l through r, then insert it before position p in the shortened sequence. After removal, valid p is from 1 through the shortened sequence length plus one.
> - S l r: Print the sum of the subarray from l through r.
> - G i: Print the value at position i.
>
> **Output**
>
> Print one line for each S or G operation, in order. Mutation operations (R, C, M) produce no output.
>
> **Constraints**
>
> 1 <= n <= 200000, 1 <= q <= 200000, -1000000000 <= a[i] <= 1000000000, 0 <= k <= 1000000000000000000. All operation indices are valid.

The sample from the statement:

```
5 6
1 2 3 4 5
S 1 5
R 2 4
G 2
C 1 5 2
S 2 4
G 1
```

The sample output given in the statement is:

```
15
4
10
2
```

Programming, 300 points, 116 solves, author Zemi. Like the other programming challenges there is no handout: the dialog is a statement plus a browser source editor and a Submit button, judged against hidden tests, so the accepted program is the answer.

![the String Surgery dialog, part 1: statement, input format and the five operations](assets/01-challenge.png)

![the String Surgery dialog, part 2: constraints, sample input and output, source editor](assets/02-dialog-format.png)

## What I tried

Tried a list for the operations first; 200,000 operations is too slow. An implicit FHQ treap with lazy reverse does each operation in log time.

## Solution

### Why an implicit treap

With `n` and `q` up to 200000, moving or reversing slices of a plain array costs `O(n)` per operation, so the worst case is `O(nq) = 4 * 10^10` element moves. The sequence needs a balanced binary tree where the position of an element is its in-order rank.

An implicit treap (the FHQ treap used here) stores one sequence element per node and nothing else as a key: the in-order traversal of the tree is the sequence itself. Each node carries:

- `Lc`, `Rc`: left and right child (0 = null);
- `sz`: subtree size, so the number of elements before a node is the size of its left subtree;
- `sm`: subtree sum, for the `S` queries;
- `pr`: a random priority; the heap property (parent priority > child priority) keeps the expected height `O(log n)`;
- `rv`: a lazy reverse flag.

Only two structural operations are needed:

- `split(t, k)` cuts the treap `t` into the first `k` in-order elements `a` and the rest `b`, in `O(log n)` expected time;
- `merge(a, b)` glues two treaps back together when every element of `a` precedes every element of `b`, again in `O(log n)`.

Reversing a range is lazy: `app(t)` swaps the two children of `t` and toggles `rv[t]` in `O(1)`; `push(t)` propagates the pending flag to the children just before the code descends into them. Every one of the five operations becomes a short sequence of splits, merges and (for `R`) one `app`:

![implicit treap: in-order sequence, split and merge, lazy reverse, and how the five operations map to them](assets/03-treap.png)

### The accepted code, section by section

The accepted C++ program is `solve/string-surgery/solve.cpp`, 144 lines. The two figures below show the whole file with each block highlighted in a different colour and explained in the matching numbered box.

### Part 1: node arrays, lazy reverse, split and merge (lines 1-88)

![annotated code, part 1: the node arrays, xorshift32, upd/app/push, split, merge and fast input](assets/04-code-1.png)

- **1. Header and capacity.** `N = 200005` gives room for `n <= 200000` nodes plus index 0, which is the null pointer of the treap.
- **2. Node arrays and RNG state.** All per-node data lives in flat global arrays indexed by node id: children, size, reverse flag, priority, value and sum. `rng` is the state of a xorshift32 generator seeded with a fixed constant, so the priorities are reproducible.
- **3. `nxt()`.** Three shifts and xors (`<< 13`, `>> 17`, `<< 5`) produce the next pseudo-random 32-bit priority for a new node.
- **4. `upd(t)`.** Pulls the aggregates from the two children: `sz = sz[left] + sz[right] + 1`, `sm = sm[left] + sm[right] + val`.
- **5. `app(t)`.** Applies a lazy reverse to a whole subtree in O(1): swap `Lc[t]` and `Rc[t]`, toggle `rv[t]`. Nothing below is visited.
- **6. `push(t)`.** If `rv[t]` is set, apply the same flip to both children with `app` and clear the flag. Called before any descent so the children are always in the right order.
- **7. `split(t, k)`.** Splits into the first `k` elements (`a`) and the rest (`b`). After `push(t)` it compares `k` with the size of the left subtree: if the left side already has `k` or more nodes, `t` belongs to `b` and the split continues into the left child; otherwise `t` belongs to `a` and the split continues into the right child with `k - sz[left] - 1`. `upd(t)` repairs size and sum on the way back.
- **8. `merge(a, b)`.** Every element of `a` precedes every element of `b`. The root is the node with the larger priority: push it, merge its inner child with the other treap, `upd` and return. Equal priorities go to `b`, which is harmless.
- **9. `gc()` and `rd()`.** Fast input: `getchar_unlocked()` plus a hand-written integer parser that skips non-digits, handles the minus sign and accumulates `x = x * 10 + digit`. It returns `long long` because `k` can be as large as `10^18`.

### Part 2: building the treap and the five operations (lines 90-144)

![annotated code, part 2: building the initial treap, opcode dispatch, and R, C, M, S, G](assets/05-code-2.png)

- **1. Building the initial treap.** After reading `n` and `q`, node `i` gets the value `a[i]`, a random priority, `sz = 1` and `sm = val[i]`. `root = merge(root, i)` appends node `i` at the right end, so after the loop the in-order traversal is exactly the input sequence.
- **2. Query loop.** For each of the `q` lines the code skips to the command letter and declares `a, b, d, e`, the four pieces every split produces.
- **3. `R l r`.** Split off `[1..l-1]` and then `[l..r]`; `app(b)` marks the range reversed; two merges put `a`, `b`, `d` back together.
- **4. `C l r k`.** `kk = k % len` (k can be 10^18, and rotating by `len` is a no-op). After isolating the range, split it at `len - kk` into `A` (first part) and `B` (last `kk` elements); `b = merge(B, A)` swaps the two blocks, which is a right rotation by `kk`.
- **5. `M l r p`.** Cut `[l..r]` out into `b` and merge the rest (`a + d`). Split the shortened rest at `p - 1` into `a` and `e`, then `root = merge(merge(a, b), e)` inserts the piece right before position `p`.
- **6. `S l r`.** Split out `[l..r]` and print `sm[b]`, the subtree sum maintained by `upd`; merge everything back. The sequence is not changed.
- **7. `G i`.** Split out the single element at position `i` and print `val[b]`, then merge back.

Two details that are easy to miss in the code:

- `split(b, len, &b, &d)` passes `b` as the input treap and `&b` as an output pointer. This is safe because the parameter `t` is passed by value and copied before `*a` or `*b` is written.
- `printf("%lld\n", ...)` is required for the 64-bit sums: a range of 200000 values near `10^9` sums to about `2 * 10^14`, far past 32-bit.

### Running it in an online compiler

There is no local C++ compiler on this machine, so the accepted source was compiled and executed in Try It Online (tio.run, C++ gcc) with the sample input as stdin. The output is `15`, `4`, `10`, `2`, exactly the sample output:

![Try It Online: the accepted C++ source, the sample stdin and the sample stdout 15 4 10 2](assets/06-online-compiler.png)

The sample by hand: the sequence starts as `[1,2,3,4,5]`. `S 1 5` prints 15. `R 2 4` gives `[1,4,3,2,5]`, so `G 2` prints 4. `C 1 5 2` rotates right by two: `[2,5,1,4,3]`, so `S 2 4` prints `5 + 1 + 4 = 10` and `G 1` prints 2.

### Testing

The test script `solve/string-surgery/run_tests.py` (which runs `work/string-surgery/scr/test_solve.py`) compiles and runs the accepted source through the Compiler Explorer (godbolt.org) API with `g++ 13.2 -O2`, and compares the output with a naive Python list simulation:

- the sample;
- ten edge cases: single element (`R`, `G`, `C` by `10^18`), rotate by 0, by `len` and by 1, move to front, to the end and onto itself, moving a single element, reverse then rotate, negative values with large sums;
- 60 random cases (`n <= 10`, `q <= 25`, `k` up to `10^18`);
- a medium case `n = q = 3000` fully compared with the naive simulation (1119 output lines);
- a large case `n = q = 200000` (stdin 6.8 MB): compile and run took 7.2 s round trip with 768 ms of execution time, and the final `S 1 n` equals the sum of the initial array, since mutations never change the multiset.

The full test output from the last run is:

```
String Surgery - tests (Compiler Explorer API, g++ 13.2 -O2)
sample : expected 15,4,10,2, got 15,4,10,2  OK
edge   : single element, R and G                    OK
edge   : single element, C by 10^18                 OK
edge   : rotate by 0 and by len                     OK
edge   : rotate right by 1 == move last to front    OK
edge   : move range to front                        OK
edge   : move range to the end                      OK
edge   : move range onto itself                     OK
edge   : move single element                        OK
edge   : reverse then rotate                        OK
edge   : negative values and big sums               OK
stress : 60 random cases (n <= 10, q <= 25, k up to 1e18) vs naive Python simulation: all OK
medium : n=3000, q=3000 vs naive simulation: OK (1119 output lines, compile+run 2.5 s)
large  : n=200000, q=200001 (501 output lines), stdin 6.8 MB, 7.2 s round trip, exec 768 ms
invariant: final S 1 n = 508959733606, sum of the initial array = 508959733606  OK
total time 37 s; RESULT: sample, 10 edge cases, 60 random + 1 medium + 1 large test all passed
```

### Solver and verification

The source was submitted through the challenge form and accepted. Solver: `solve/string-surgery/solve.cpp`. Test scripts, capture scripts and figures source are in `work/string-surgery/`.

## Why it worked

- An implicit treap stores a sequence in its in-order traversal: there is no explicit key, the position of a node is the size of its left subtree. `split` and `merge` are the only structural operations, and every one of `R`, `C`, `M`, `S`, `G` is two to four of them.
- Lazy reverse is what keeps `R` at `O(log n)`: `app` swaps two children and flips a bit, `push` forwards the flip only when the code actually walks into a child.
- `C` is just a split and a swap: split the range at `len - kk` and merge the two pieces in the opposite order. Taking `k % len` first is essential because `k` goes up to `10^18`.
- `M` reads naturally as "cut, merge the rest, split the rest at `p - 1`, insert": the position `p` is defined on the shortened sequence, which is exactly `merge(a, d)`.
- Use `long long` for values and sums (`2 * 10^14` possible), and `%lld` in `printf`; node indices and sizes fit in `int`.
- Recursion depth is expected `O(log n)` because priorities are random; a xorshift32 generator is enough to produce them without any library.
- Programming challenges do not need a Kali terminal: the accepted code, an online compiler run with stdin/stdout, and highlighted code walkthroughs explain the solution much more directly.

## Flag

No flag string for this challenge. The source submitted through the challenge form was accepted; the solver is in `solve/string-surgery/`.
