# Dead Reckoning

**Category:** Programming
**Author or team:** zham (0xZen)
**Tools:** C++, Compiler Explorer, tio.run

## Challenge

> A courier network contains weighted, two-way roads. You have one express pass that can be used on at most one road. When used, that road costs floor(weight / 2) instead of its normal weight.
>
> Find the cheapest route from the start node to the destination.
>
> **Input**
>
> The first line contains four integers: n, m, s and t.
>
> - n: number of nodes, numbered 1 through n.
> - m: number of undirected roads.
> - s: starting node.
> - t: destination node.
>
> The next m lines each contain u, v and w: an undirected road between u and v with positive weight w.
>
> You may use the express pass zero or one times, on any single road in your route.
>
> **Output**
>
> Print one integer: the minimum possible route cost. Print -1 if the destination is unreachable.
>
> **Constraints**
>
> 1 <= n <= 100000, 0 <= m <= 200000, 1 <= w <= 1000000000.

The sample from the statement:

```
5 6 1 5
1 2 10
2 5 10
1 3 2
3 4 2
4 5 20
2 3 3
```

The sample output given in the statement is:

```
10
```

Programming, 200 points, 128 solves, author Zemi. Like Bad Ledger there is no handout: the challenge is a browser form with a source editor and a Submit button, judged against hidden tests, so the accepted program is the answer.

![the Dead Reckoning dialog, part 1: statement and input format](assets/01-challenge.png)

![the Dead Reckoning dialog, part 2: constraints, sample input and output, source editor](assets/02-dialog-format.png)

## What I tried

Tried Dijkstra on the plain graph first. The express pass halves one road, so the state is (node, pass used) and the layered graph handles it.

## Solution

### Modeling the express pass

The pass can be spent on at most one road, so the relevant state is not just the current node: it also matters whether the pass is still available. Split every node into two states:

- `(v, 0)`: at node v, the express pass has not been used yet;
- `(v, 1)`: at node v, the express pass has already been used.

Each undirected road `(u, v, w)` becomes transitions in this layered graph:

- `(u, 0) -> (v, 0)` at cost `w` (drive normally, keep the pass);
- `(u, 1) -> (v, 1)` at cost `w` (drive normally, pass already gone);
- `(u, 0) -> (v, 1)` at cost `w // 2` (spend the pass on this road).

The same transitions exist in the other direction because the roads are two-way. The start is `(s, 0)` with distance 0, and the answer is `min(dist[(t, 0)], dist[(t, 1)])`: the pass may be used zero times, which is why both target states are candidates.

All costs are non-negative (`w >= 1`, so `w // 2 >= 0`), so Dijkstra's algorithm is correct on this graph of `2 * (n + 1)` states and at most `6m` directed transitions.

![the layered state graph: two copies of every node and the normal and express transitions](assets/03-model.png)

The tempting shortcut is to run one Dijkstra, take the shortest route and halve its heaviest road. That is wrong, because the best route with the pass can be a route that was not the shortest without it. A small example: a direct road `s-t` of weight 12, and a detour `s-a-t` with weights 5 and 5. The ordinary shortest route is the detour at cost 10 (with the pass, 7), but spending the pass on the direct road costs 6. Only the layered search finds that, because it compares states with and without the pass at every node.

### The accepted code, section by section

The accepted Python program is `solve/dead-reckoning/solve.py`, 53 lines. The figure below shows the executable part (lines 14-53, the docstring at the top is skipped) with each block highlighted and explained in the matching numbered box:

![annotated code: read input, adjacency list, layered dist array, heap pop, normal edge, express edge, answer](assets/04-code.png)

- **1. Read the input.** One `sys.stdin.buffer.read().split()` call gets all tokens quickly; the first four numbers are `n, m, s, t`.
- **2. Adjacency list.** Each undirected road is appended in both directions as `(neighbour, weight)`.
- **3. Layered distance array.** State `(v, used)` is encoded as `2 * v + used`, giving `2 * (n + 1)` entries. The start is `(s, 0)` at distance 0, and the heap stores `(distance, state)`.
- **4. Pop and decode.** Standard Dijkstra: pop the smallest distance, skip stale heap entries, then `u = st >> 1` and `used = st & 1`.
- **5. Drive normally.** Every road can be used without the pass: `(u, used) -> (v, used)` at cost `+w`, so the layer bit does not change.
- **6. Spend the express pass.** Only from `used == 0`: `(u, 0) -> (v, 1)` at cost `+w // 2`. The destination state has bit 1, so the pass can never be used twice.
- **7. Answer.** The pass may stay unused, so the answer is `min(dist[(t,0)], dist[(t,1)])`; if both are still `inf`, print `-1`.

Details that matter:

- Input is read in one `sys.stdin.buffer.read().split()` pass, so 600,004 integers are parsed quickly.
- The adjacency list is shared by both layers; the layer only changes the cost and the next state bit.
- `w // 2` is integer division, so odd weights round down and a weight of 1 becomes a free road (cost 0). There are no negative edges, so Dijkstra still applies.
- `s == t` gives `dist[(s, 0)] = 0`, so the answer is 0 (the empty route, pass unused).
- Comparing `ans == float("inf")` is safe because every reachable distance is an integer.

Complexity: `O((n + m) log n)` time and `O(n + m)` memory, comfortably inside `n <= 100000`, `m <= 200000`.

### Running it in an online compiler

There is no Kali terminal needed for a programming challenge: the accepted Python source was pasted into Try It Online (tio.run, Python 3) with the sample input as stdin, and the output is `10`:

![Try It Online: the accepted Python source, the sample stdin and the stdout 10](assets/05-online-compiler.png)

The sample works out as route `1-3-2-5`: `2 + 3 + 10 = 15` without the pass, and spending the pass on the `2-5` road (10 becomes 5) gives 10. The other candidate routes are 14 (`1-3-4-5` with the pass on `4-5`) and 15 (`1-2-5` with the pass on either road), so 10 is the minimum.

### Testing

A test script in `work/dead-reckoning/scr/test_solve.py` checks the solver against more than the sample:

- nine edge cases: `s == t` (0), no roads (`-1`), a single road of weight 1 (pass makes it 0), weights 2 and 7 (halving rounds down), an unreachable destination (`-1`), a detour that beats the direct road, parallel roads, and the pass on the heavy road of a two-road chain;
- 300 random small graphs (`n <= 8`, `m <= 12`, `w <= 30`) compared with a brute-force enumerator over every simple path and every possible pass placement;
- the maximum constraints: `n = 100000`, `m = 200000` (a chain plus random roads), which finished in 4.87 s including process start and input transfer;
- a 100000-node chain with one road of weight 1e9, where the pass must halve that road: 99998 edges of weight 1 plus 500000000 = 500099998.

The full test output from the last run is:

```
Dead Reckoning - tests
solver : solve/dead-reckoning/solve.py
sample : expected 10, got 10  OK
edge   : s == t                           expected 0    got 0    OK
edge   : no roads, s != t                 expected -1   got -1   OK
edge   : single edge w=1 (pass -> 0)      expected 0    got 0    OK
edge   : single edge w=2 (pass -> 1)      expected 1    got 1    OK
edge   : single edge w=7 (pass -> 3)      expected 3    got 3    OK
edge   : unreachable                      expected -1   got -1   OK
edge   : detour is cheaper                expected 2    got 2    OK
edge   : parallel edges                   expected 1    got 1    OK
edge   : pass on the big road             expected 54   got 54   OK
stress : 300 random graphs (n <= 8, m <= 12, w <= 30) vs brute-force path enumeration: all OK
max    : n=100000, m=200000, answer 3730983235, 4.87 s (including process start)
chain  : n=100000 chain, expected 500099998, got 500099998  OK
RESULT: sample, edge cases, 300 random stress graphs, max-size and chain tests all passed
```

### Solver and verification

The source was submitted through the challenge form and accepted. Solver: `solve/dead-reckoning/solve.py`. The test script and logs are in `work/dead-reckoning/`.

## Why it worked

- "At most one special edge" is the classic layered-graph trick: duplicate every node for each state of the special resource, here `used in {0, 1}`, and run ordinary Dijkstra.
- Halving the heaviest road of the ordinary shortest path is not always optimal; the pass can make a longer route cheaper, so the search has to compare states with and without the pass at every node.
- `w // 2` rounds down, so weight 1 becomes 0; zero-cost edges are fine for Dijkstra, only negative edges would break it.
- Both target states are candidates because the pass may stay unused; for `s == t` the answer is 0.
- Comparing `ans == INF` with `float("inf")` is safe here because every reachable distance is an integer.
- Programming challenges read better with an online compiler run and a highlighted code walkthrough than with a Kali terminal: the code, the input and the output are all in one picture.

## Flag

No flag string for this challenge. The source submitted through the challenge form was accepted; the solver is in `solve/dead-reckoning/`.
