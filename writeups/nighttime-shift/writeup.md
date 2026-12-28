# Nighttime Shift

**Category:** Programming
**Author or team:** zham (0xZen)
**Tools:** C++, Compiler Explorer, tio.run

## Challenge

> A data center must schedule maintenance jobs into discrete time slots. Each slot has a limited capacity.
>
> Every job must either be assigned to one valid slot or skipped with a penalty.
>
> Your goal is to minimize the total penalty. If multiple schedules have the same minimum penalty, choose one that schedules the largest number of jobs.
>
> **Input**
>
> The first line contains n T, the number of jobs and the number of time slots.
>
> The second line contains T non-negative integers. The t-th integer is the capacity of time slot t.
>
> The next n lines each contain five integers:
>
> `release deadline preferred move_cost skip_cost`
>
> For each job, choose exactly one of these options:
>
> 1. Assign it to one integer time slot t satisfying release <= t <= deadline. The slot must have remaining capacity. The assignment penalty is abs(t - preferred) * move_cost.
> 2. Skip the job. The penalty is skip_cost.
>
> A job can be assigned at most once. A slot can receive no more jobs than its capacity.
>
> **Output**
>
> Print two integers:
>
> `minimum_total_penalty maximum_scheduled_jobs_among_minimum_penalty_schedules`
>
> The second value is the number of jobs assigned to slots, not the number skipped.
>
> **Constraints**
>
> - 1 <= n <= 500
> - 1 <= T <= 200
> - 0 <= capacity[t] <= n
> - 1 <= release <= deadline <= T
> - 1 <= preferred <= T
> - 0 <= move_cost, skip_cost <= 100000

The sample from the statement:

```
3 3
1 1 1
1 2 1 2 10
1 3 2 1 10
2 3 3 2 4
```

The sample output given in the statement is:

```
0 3
```

Programming, 500 points, 114 solves, author Zemi. Dialog only (two overlapping screenshots), a browser source editor and a Submit button; the accepted program is the answer.

![the Nighttime Shift dialog, part 1: statement, input, options and the start of the output section](assets/01-challenge.png)

![the Nighttime Shift dialog, part 2: output, constraints, sample input and output, source editor](assets/02-dialog-format.png)

## What I tried

Modeled jobs and slots as a flow problem. Penalties are scaled by 1024 so the tie-break (maximize scheduled jobs) is one scalar cost.

## Solution

### Min-cost flow model

Every job makes exactly one decision: go to a slot in its window or be skipped. That is a flow of one unit per job through a small network:

| edge | capacity | cost |
|---|---|---|
| S -> job i | 1 | 0 |
| job i -> slot t, for release_i <= t <= deadline_i | 1 | abs(t - preferred_i) * move_cost_i * K |
| job i -> SK (skip node) | 1 | skip_cost_i * K + 1 |
| slot t -> SNK | capacity[t] | 0 |
| SK -> SNK | n | 0 |

`S = 0`, jobs are `1..n`, slots are `n+1..n+T`, `SK = n+T+1`, `SNK = n+T+2`, so `V = n+T+3 <= 703`. Because every job has a skip edge and `SK -> SNK` has capacity `n`, a flow of `n` units always exists, and every flow of `n` units assigns each job either to one allowed slot or to `SK`. Minimizing the flow cost therefore minimizes the total penalty.

The program uses successive shortest augmenting paths with Johnson potentials: potentials start at 0 because every forward cost is non-negative, each Dijkstra runs on reduced costs `cost + pot[u] - pot[v]`, and after each round `pot[v] += dist[v]` for every reached vertex. At most `n = 500` units are sent (every `S -> job` edge has capacity 1, so the bottleneck `f` is always 1), and the graph has at most `n*T + 2n + T + 1 = 101201` forward arcs (`202402` directed arcs), which fits `MAXE = 260000`.

![Nighttime Shift: the sample as a min-cost flow network, with edge types, the objective and the chosen flow](assets/03-flow.png)

### Encoding the tie-break in one scalar cost

The statement asks for two things in order: minimum total penalty first, and among those schedules the maximum number of assigned jobs. The code folds both into one integer by scaling penalties by `K = 1024` and adding `+1` to every skip edge:

```
total cost = 1024 * (total penalty) + (number of skipped jobs)
```

Since a job can be skipped at most once, `skipped <= n <= 500 < 1024 = K`, so the low part never carries into the penalty part. Minimizing the total cost is exactly lexicographic minimization of `(penalty, skipped)`, and minimizing skipped jobs is the same as maximizing scheduled jobs. Decoding at the end is:

```
penalty   = total / 1024
skipped   = total % 1024
scheduled = n - skipped
```

The +1 is what makes a tie go the right way: moving a job at penalty 5 costs `5 * 1024 = 5120`, skipping it at the same penalty costs `5 * 1024 + 1 = 5121`, so the flow schedules the job. A lower penalty always wins first: `4 * 1024 = 4096 < 5121`. The largest possible total is `500 * 199 * 100000 * 1024` plus 500, about `1.02e13`, well inside `long long`.

![Nighttime Shift: the K = 1024 scaling, the +1 tie-break, the decoding and the 64-bit bound](assets/04-scaling.png)

### The accepted code, section by section

The accepted C++ program is `solve/nighttime-shift/solve.cpp`, 96 lines. The submitted text was reformatted (indentation added and the few very long lines wrapped); the logic is unchanged. Three figures show the whole file with each block highlighted and explained in the matching numbered box.

### Part 1: limits, edge arrays, add(), binary heap (lines 1-36)

![annotated code, part 1: macros, residual graph arrays, add(), push() and pop() of the binary heap](assets/05-code-1.png)

- **1. Limits and edge arrays.** `MAXV 800` covers `n + T + 3 <= 703` nodes and `MAXE 260000` covers the `<= 202402` directed arcs. `K = 1024LL` scales penalties, `INF` is the distance sentinel. `to/nx/cap/cost/hd` store the residual graph in flat arrays, `ec` is the arc count.
- **2. `add(u, v, c, w)`.** Adds the forward arc and its twin at `e ^ 1` with capacity 0 and cost `-w`, so augmentation updates `cap[e] -= f`, `cap[e ^ 1] += f` and `x = to[e ^ 1]` walks back to the previous vertex.
- **3. Dijkstra arrays and the binary heap.** `dist` is the reduced distance, `pot` the Johnson potential, `pe[v]` the arc that entered `v`. `hk/hp` is a binary min-heap of `(distance, vertex)` pairs with size `hn`. The arrays hold `MAXV * 4 = 3200` entries; lazy duplicates can exceed that (section 6), so the fixed copy sizes them `MAXE`.
- **4. `push(k, v)`.** Insert at the end and sift up while the parent key is larger.
- **5. `pop(&k, &v)`.** Take the root, move the last element to the top, decrement `hn`, sift down choosing the smaller child. Stale duplicates are skipped in the main loop by `if (d > dist[u]) continue;`.

### Part 2: read input and build the network (lines 37-57)

![annotated code, part 2: node ids, source to job, job to slot with scaled move cost, skip edge with +1, slots to sink](assets/06-code-2.png)

- **1. Read n, T, capacities; node ids.** `capv[t]` is the capacity of slot t; `S = 0`, `SK = n + T + 1`, `SNK = n + T + 2`, `V = n + T + 3`; `hd[]` is reset to -1.
- **2. Job loop; source -> job.** Read `release deadline preferred move_cost skip_cost`; add `S -> i` with capacity 1 and cost 0.
- **3. Job -> allowed slots.** For each `t` from release to deadline: capacity 1, cost `abs(t - preferred) * move_cost * K`.
- **4. Job -> SK.** Capacity 1, cost `skip_cost * K + 1`; the extra +1 is the tie-break.
- **5. Slots and skip node -> sink.** `slot t -> SNK` with capacity `capv[t]` when positive; `SK -> SNK` with capacity `n`. All forward costs are non-negative, so the initial potentials can stay 0.

### Part 3: min-cost max-flow loop and decoding (lines 58-96)

![annotated code, part 3: Dijkstra with potentials, potential update, path augmentation, decoding total](assets/07-code-3.png)

- **1. Start an augmentation.** `dist[S] = 0`, all other distances `INF`, `pe = -1`, then push `(0, S)`.
- **2. Dijkstra on reduced costs.** Pop the closest vertex, skip stale entries (`d > dist[u]`), and relax every residual arc with `cap[e] > 0` using `nd = d + cost[e] + pot[u] - pot[to[e]]`. Potentials keep every reduced cost non-negative.
- **3. Stop when the sink is unreachable; update potentials.** `dist[SNK] >= INF` ends the loop. Otherwise `pot[v] += dist[v]` for every reached `v`, and `pot[SNK] - pot[S]` is the true shortest-path cost.
- **4. Augment and add the cost.** Walk back from `SNK` with `pe[]` and `x = to[e ^ 1]` to find the bottleneck `f` (always 1 here), update residual capacities along the path, and add `f * (pot[SNK] - pot[S])` to `total`.
- **5. Decode and print.** `skipped = total % K`, `pen = total / K`, then print `pen` and `n - skipped`.

### Running it in an online compiler

The accepted source was run in Try It Online (tio.run, C++ gcc) with the sample input; the output is `0 3`, exactly the sample output:

![Try It Online: the accepted C++ source, the sample stdin and the sample stdout 0 3](assets/08-online-compiler.png)

The sample by hand: capacities are 1 1 1. Job 1 (window 1..2, preferred 1) goes to slot 1 for 0, job 2 (window 1..3, preferred 2) goes to slot 2 for 0, job 3 (window 2..3, preferred 3) goes to slot 3 for 0. Total penalty 0 with all 3 jobs scheduled, so the output is `0 3`. The run took 0.236 s real time in tio.run.

### Testing

The test script `solve/nighttime-shift/run_tests.py` (which runs `work/nighttime-shift/scr/test_solve.py`) compiles and runs the source through the Compiler Explorer (godbolt.org) API with `g++ 13.2 -O2` and compares it with independent references:

- the sample;
- ten edge cases: capacity 0 forces a skip, capacity 1 at the preferred slot, all capacities zero, capacity larger than n, zero move and zero skip costs (tie-break schedules the maximum), move cost equal to skip cost (scheduling wins the tie), skip cheaper than moving, moving cheaper than skipping, a window that excludes the preferred slot, and a single job with maximum cost values;
- 60 random cases (`n <= 5`, `T <= 4`) against a brute force over every assignment;
- 12 random cases (`n <= 14`, `T <= 8`) and one medium case (`n = 40`, `T = 20`, answer `758 15`, 31 ms) against an independent Python min-cost flow that uses SPFA with lexicographic `(penalty, skipped)` tuple costs, no scaling;
- large analytic cases: zero move and zero skip costs with full windows (answer `0 300`), 500 identical jobs at move cost 1 with skip 100000 where the closest slots win (answer `28011257 220`), and 500 identical jobs with maximum costs and capacity 1 per slot (answer `49900000 2`: slot 1 costs 0, slot 2 costs 100000 which ties skip and wins by +1, slots 3..200 cost more than skipping);
- a random full-size timing case (`n = 500`, `T = 200`, answer `12880403 408`, 1089 ms).

The two heap-stress cases (`n = 300, T = 150` and `n = 500, T = 200`, every job `r = 1, d = T, p = 1`, capacity 1 per slot, random move costs, skip 100000) are compared with an analytic optimum: sort the move costs `m_0 <= m_1 <= ...`; with `k` jobs scheduled the cheapest pairing puts `m_i` on slot `k - i`, so the cost is `sum (k-1-i) * m_i + (n-k) * 100000`, minimized over `k`.

These two cases exposed a bug in the accepted source: its heap arrays `hp`/`hk` hold `MAXV * 4 = 3200` entries, but lazy Dijkstra pushes up to `O(E)` duplicates. An instrumented copy of the fixed source recorded peak heap sizes of 4624 and 5740 entries, and the accepted code crashes with `SIGSEGV` on both (Compiler Explorer exit 139). AddressSanitizer reports `global-buffer-overflow ... WRITE of size 8` in `push` (line 20) called from `main` (line 70). The copy `solve/nighttime-shift/solve_fixed.cpp` only changes `hp[MAXV * 4]` and `hk[MAXV * 4]` to `hp[MAXE]` and `hk[MAXE]`, which is enough because each Dijkstra expands every vertex at most once and therefore pushes at most the number of scanned arcs (`<= 2E < MAXE`); it passes every test above, including both heap-stress cases (`28314521 25` and `48240014 28`). The original source was accepted by the judge, so the hidden tests did not reach the overflow.

The full test output from the last run is:

```
Nighttime Shift - tests (Compiler Explorer API, g++ 13.2 -O2)
solver : solve/nighttime-shift/solve.cpp
sample : expected 0 3 -> OK
fixed  : sample (heap sized MAXE) -> OK
edge   : n=1, T=1, cap 0 -> skip                          OK
edge   : n=1, T=1, cap 1, preferred slot                  OK
edge   : all capacities zero                              OK
edge   : capacity larger than n                           OK
edge   : zero move and zero skip: tie-break schedules     OK
edge   : move cost equals skip cost: schedule wins tie    OK
edge   : skip cheaper than moving                         OK
edge   : moving cheaper than skipping                     OK
edge   : window excludes preferred slot                   OK
edge   : one job at maximum cost values                   OK
stress : 60 random cases (n <= 5, T <= 4) vs brute force: all OK
stress : 12 random cases (n <= 14, T <= 8) vs SPFA reference: all OK
medium : n=40, T=20 vs SPFA reference: OK (got '758 15', want '758 15', 0.6 s round trip, exec 31 ms)
largeA : zero costs, full windows: expected '0 300' -> OK (exec 346 ms)
largeB : identical jobs, closest slots: expected '28011257 220' -> OK (exec 284 ms)
largeC : identical jobs, max costs: expected '49900000 2' -> OK (exec 513 ms)
largeC : fixed heap: '49900000 2' (exec 530 ms) OK
largeD : n=500, T=200 random: fixed '12880403 408' (exec 1089 ms) OK, accepted '12880403 408' (1.2 s round trip)
heap   : largeE n=300 T=150 analytic '28314521 25' -> fixed '28314521 25' OK, accepted 'SIGSEGV (crash)', peak heap 4624 entries vs 3200 slots
heap   : largeF n=500 T=200 analytic '48240014 28' -> fixed '48240014 28' OK, accepted 'SIGSEGV (crash)', peak heap 5740 entries vs 3200 slots
total time 267 s; RESULT: sample, 10 edge cases, 60 brute-force + 12 SPFA + 1 medium + 3 analytic large passed on the accepted code; largeD and the two heap-stress tests pass on the fixed heap copy, while the accepted code crashes or stays lucky because hp/hk[MAXV*4] overflows
```

### Solver and verification

The source was submitted through the challenge form and accepted (114 solves). Solver: `solve/nighttime-shift/solve.cpp`. Robustness-fixed copy: `solve/nighttime-shift/solve_fixed.cpp`. Test scripts, capture scripts and figure sources are in `work/nighttime-shift/`.

## Why it worked

- "Assign each job to one slot or skip it, with slot capacities" is a min-cost flow: source to job (cap 1), job to allowed slots (cap 1, move cost), job to a skip node (cap 1, skip cost), slots and skip node to sink. Because every job has a skip edge, the maximum flow is always `n`, so the flow problem is feasible without special cases.
- Two-level objectives fit in one integer when the second level is bounded: scaling by `K = 1024 > n` and adding `+1` on skip edges makes `total = K * penalty + skipped`, so the flow minimizes penalty first and skipped jobs second. Dividing and taking the remainder decodes both.
- Johnson potentials can start at 0 when all forward costs are non-negative; updating `pot[v] += dist[v]` for reached vertices keeps reduced costs non-negative, and `pot[SNK] - pot[S]` is the real path cost.
- The reverse arc at `e ^ 1` makes path recovery trivial: `x = to[e ^ 1]` is the previous vertex and `cap[e ^ 1] += f` undoes flow.
- A lazy-deletion binary heap needs room for the number of pushes, not the number of vertices. Up to `O(E)` duplicate entries can be alive at once, and the accepted submission sized its heap to `4V = 3200`. Random small and medium tests never noticed; a structured max-size test (many equal-cost jobs with full windows) pushed it to about 6000 entries and crashed it. Sizing the heap to `MAXE` (more than the arcs a single Dijkstra can scan) fixes it in two lines.
- Analytic large tests are worth the effort: they check 64-bit arithmetic, tie-breaking and performance on instances a brute force or an SPFA reference cannot reach.

## Flag

No flag string for this challenge. The source submitted through the challenge form was accepted; the solver is in `solve/nighttime-shift/`.
