# Temporary Friends

**Category:** Programming
**Author or team:** zham (0xZen)
**Tools:** C++, Compiler Explorer, tio.run

## Challenge

> A social network changes over time. Friendships can be added and removed, and you must answer connectivity queries about the network at the exact moment each query appears.
>
> The graph is undirected. Parallel edges and self-loops are allowed.
>
> **Input**
>
> The first line contains n q, the number of vertices and operations. Vertices are numbered from 1 through n.
>
> Each of the next q lines is one of:
>
> - `+ id u v`: Add an undirected edge with identifier id between u and v.
> - `- id`: Remove the currently active edge with identifier id.
> - `? u v`: Print YES if u and v are connected, otherwise NO.
> - `S u`: Print the size of the connected component containing u.
> - `C`: Print the current number of connected components.
>
> An edge ID is unique throughout one test case. Every removal refers to an active edge. Every addition uses an ID that has not appeared before.
>
> **Output**
>
> Print one line for every query operation (?, S, or C), in the same order.
>
> **Constraints**
>
> - 1 <= n <= 200000
> - 1 <= q <= 200000
> - All vertices are valid.

The sample from the statement:

```
5 7
C
+ e1 1 2
? 1 2
+ e2 2 3
S 1
- e1
C
```

The sample output given in the statement is:

```
5
YES
3
4
```

Programming, 400 points, 101 solves, author Zemi. Dialog only (two overlapping screenshots), a browser source editor and a Submit button; the accepted program is the answer.

![the Temporary Friends dialog, part 1: statement, input and operations](assets/01-challenge.png)

![the Temporary Friends dialog, part 2: operations, output, constraints, sample input and output](assets/02-dialog-format.png)

## What I tried

Tried recomputing connectivity on every query; too slow. A segment tree over time with a rollback DSU answers each query offline.

## Solution

### Offline dynamic connectivity

A DSU can add edges but not remove them. Here every operation is known in advance, so the whole timeline can be processed offline:

1. Every edge `id` is active on one contiguous interval of operation indices: from its `+` at time `est` to its `-` at time `eend` (the last active slot is `eend = remove_time - 1`), or to `q - 1` if it is never removed.
2. Build a segment tree over the time axis `[0, q-1]`. Insert each edge into the `O(log q)` nodes whose ranges cover its active interval.
3. Run a DFS over the segment tree with a rollback DSU: when entering a node, union all edges stored at that node; at a leaf `t`, the DSU contains exactly the edges active at time `t`, so answer the query there; when leaving the node, undo the unions made at that node.

The rollback DSU has no path compression (that would change many parents at once and be hard to undo). Union by size attaches the smaller root `b` under the larger root `a`, records `b` on a stack, and decrements the component count. Rollback pops the stack in reverse order: `par[b] = b`, `sz[a] -= sz[b]`, `comps++`. Because the stack is LIFO, when a merge is undone every later merge (including merges that moved `a` under another root) has already been undone, so `par[b]` is again the `a` it was attached to.

Each edge is stored in `O(log q)` nodes, and each stored edge costs one find pair when its node is entered, so the total work is `O((q + e) log q)` with `e <= q`, and memory is `O(q log q)`.

![Temporary Friends: edge lifetimes over time, the segment tree over the sample, and the rollback DFS](assets/03-offline.png)

The sample timeline: `e1` is active at times 1..4 and `e2` at times 3..6. The tree on `[0,6]` stores `e1` at `[2,3]` and `[4,5]`, and `e2` at `[4,6]` and `[3,3]`; along the root-to-leaf path for time 4 the DSU sees `e1` and `e2`, while at time 0 it sees no edge.

### The accepted code, section by section

The accepted C++ program is `solve/temporary-friends/solve.cpp`, 145 lines. Three figures show the whole file with each block highlighted and explained in the matching numbered box.

### Part 1: arrays, edge-ID hash map, segment-tree insert (lines 7-53)

![annotated code, part 1: input arrays, FNV-1a hash map put/get, and ins() for the segment tree](assets/04-code-1.png)

- **1. Arrays and the edge-ID hash table.** `op[i]` is the command letter at time `i`, `qa`/`qb` hold query arguments, `eu`/`ev` the edge endpoints and `est`/`eend` the first and last active time. `keys`/`vals` is an open-addressing table (`HS = 2^19`) mapping an edge ID string to its edge index.
- **2. `hsh()`.** 32-bit FNV-1a: start at `2166136261`, for every byte do `h ^= byte` and `h *= 16777619`.
- **3. `put(id, e)`.** Linear probing to the first empty slot, copy the ID string with `malloc` + `memcpy`, store the edge index.
- **4. `get(id)`.** Probe until the key matches (return the edge index) or an empty slot is reached (return -1).
- **5. `ins()`.** Adds edge `e` to the segment-tree nodes covering `[a, b]` inside `[l, r]`. On a fully covered node, `mode == 0` only counts entries (`start[node + 1]++`), while `mode == 1` writes `e` into `ent[fillp[node]++]`. The two passes let one flat array hold every node's slice.

### Part 2: rollback DSU and the DFS over time (lines 55-91)

![annotated code, part 2: rollback DSU find, dfs apply, leaf answers, recursion, and rollback](assets/05-code-2.png)

- **1. Rollback DSU arrays and `find`.** `par`, `sz`, the undo stack `stk` with pointer `sp`, and `comps`. `find` walks to the root without path compression so every union can be undone.
- **2. `dfs`: apply this node's edges.** For each edge in `[start[node], start[node+1])`, find both endpoints; if different, union by size (smaller root `b` under `a`), `comps--`, and push `b` on the stack.
- **3. Leaf: answer the query.** `?` prints YES or NO from the two roots, `S` prints `sz[find(u)]`, `C` prints `comps`; mutation positions print nothing.
- **4. Recurse.** Left child `[l, m]`, right child `[m+1, r]`.
- **5. Rollback.** Pop every merge recorded at this node: `par[b] = b`, `sz[a] -= sz[b]`, `comps++`, restoring the exact DSU state from before the node.

### Part 3: parsing, building the tree in two passes, running the DFS (lines 93-145)

![annotated code, part 3: parse operations, count and fill the segment tree, initialise the DSU and run dfs](assets/06-code-3.png)

- **1. Allocate arrays; read n and q.** One `calloc` per array of `q + 1` entries.
- **2. Parse the q operations.** `+ id u v` creates edge `ne` with `est = i`, `eend = -1`, and `put(id, ne)`; `- id` looks the ID up and closes the interval at `eend = i - 1`; `?` and `S` store their arguments; `C` needs none.
- **3. First pass: count entries per node.** `nodes = 4q + 4`; every edge with interval `[est, eend]` (or `[est, q-1]` when never removed) calls `ins` in mode 0. A prefix sum turns the counts into `start[]` offsets; `ent` is allocated and `fillp[]` is set to each node's slice start.
- **4. Second pass: fill `ent[]`.** The same `ins` in mode 1 writes each edge index into its nodes' slices.
- **5. Initialise the DSU and run `dfs`.** `par[i] = i`, `sz[i] = 1`, `comps = n`, then `dfs(1, 0, q-1)` answers every query in time order.

### Running it in an online compiler

The accepted source was run in Try It Online (tio.run, C++ gcc) with the sample input; the output is `5`, `YES`, `3`, `4`, exactly the sample output:

![Try It Online: the accepted C++ source, the sample stdin and the sample stdout](assets/07-online-compiler.png)

The sample by hand: `C` starts at 5 components; `+ e1 1 2` joins 1 and 2 so `? 1 2` is YES; `+ e2 2 3` makes `{1,2,3}` so `S 1` is 3; `- e1` leaves only `2-3`, so the components are `{1}`, `{2,3}`, `{4}`, `{5}` and `C` prints 4.

### Testing

The test script `solve/temporary-friends/run_tests.py` (which runs `work/temporary-friends/scr/test_solve.py`) compiles and runs the accepted source through the Compiler Explorer (godbolt.org) API with `g++ 13.2 -O2` and compares the output with a naive Python simulation that rebuilds a DSU from the active edges on every query:

- the sample;
- eight edge cases: self-loop only, parallel edges where removing one keeps the vertices connected, removing a bridge splits the component, add/remove/add with a new ID, `n = 1`, a 24-character edge ID, a component that grows then shrinks, disconnected vertices with `C` before and after;
- 60 random traces (`n <= 8`, `q <= 40`);
- a medium case `n = 300`, `q = 3000`, fully compared with the naive simulation;
- a large case `n = 200000`, `q = 172283` (random adds, removes and queries): 243 ms of execution time, 2407 query lines, and the final `C` equals the component count of the remaining active edges computed independently in Python.

The full test output from the last run is:

```
Temporary Friends - tests (Compiler Explorer API, g++ 13.2 -O2)
solver : solve/temporary-friends/solve.cpp
sample : expected 5,YES,3,4 -> OK
edge   : self loop only                                 OK
edge   : parallel edges: removing one keeps them connected OK
edge   : removing a bridge splits the component         OK
edge   : add, remove, add again with a new id           OK
edge   : n = 1                                          OK
edge   : 24-character edge id                           OK
edge   : component grows then shrinks                   OK
edge   : disconnected vertices, C before and after      OK
stress : 60 random traces (n <= 8, q <= 40) vs naive DSU rebuild: all OK
medium : n=300, q=3000 vs naive DSU rebuild: OK (735 output lines, 3.3 s round trip)
large  : n=200000, q=172283, 2407 query lines, 9.0 s round trip, exec 243 ms, final C=191240 vs 191240: OK
total time 41 s; RESULT: sample, 8 edge cases, 60 random + 1 medium + 1 large test all passed
```

### Solver and verification

The source was submitted through the challenge form and accepted. Solver: `solve/temporary-friends/solve.cpp`. Test scripts, capture scripts and figure sources are in `work/temporary-friends/`.

## Why it worked

- Dynamic connectivity is hard online, but offline it becomes easy: every edge is active on one interval `[est, eend]`, and a segment tree over time plus a rollback DSU answers every query in `O((q + e) log q)`.
- The rollback DSU must skip path compression; union by size plus a stack of attached roots is enough, and LIFO order makes the undo exact.
- Building the per-node edge lists in a flat array needs two passes (count, prefix sums, fill), which avoids `vector` overhead and keeps memory at `O(q log q)` ints.
- Closing an interval at `i - 1` (not `i`) is what makes the edge inactive at the removal slot itself; edges never removed stay active through `q - 1`.
- Edge IDs are strings, so an open-addressing FNV-1a table (`HS = 2^19`) maps them to edge indices in expected `O(1)`.
- Self-loops and parallel edges need no special handling: a self-loop's find pair is equal (no union), and parallel edges are separate indices that union or do nothing.

## Flag

No flag string for this challenge. The source submitted through the challenge form was accepted; the solver is in `solve/temporary-friends/`.
