# No Common ground

**Category:** Programming
**Author or team:** zham (0xZen)
**Tools:** C++, Compiler Explorer, tio.run

## Challenge

> **1. Initial State**
>
> The database begins with:
>
> - One branch named `main`.
> - One immutable version numbered 0.
> - An empty key-value mapping.
> - `main` pointing to version 0.
> - `main` selected as the current branch.
>
> Keys and values are signed integers.
>
> Keys are unique within a version. A stored value of 0 is not equivalent to an absent key.
>
> Every successful SET, DEL, MERGE, or PICK creates a new immutable version, even if the resulting mapping is identical to its parent.
>
> New version IDs are assigned sequentially, starting at 1. Failed merges and failed picks do not consume version IDs.
>
> All previous versions remain accessible.
>
> **2. Input**
>
> The first line contains an integer q, the number of commands.
>
> The next q lines each contain one command.
>
> **Mutation commands**
>
> `SET key value`
>
> Store value under key in the current branch. Create a new version with the previous HEAD as its sole parent.
>
> Print the new version ID.
>
> `DEL key`
>
> Remove key if it exists. Create a new version even if the key was absent.
>
> Print the new version ID.
>
> **Branch commands**
>
> `FORK name`
>
> Create a new branch named name, pointing to the current HEAD. The current branch does not change.
>
> Print OK.
>
> `SWITCH name`
>
> Select an existing branch as the current branch.
>
> Print OK.
>
> `HEAD`
>
> Print the version ID pointed to by the current branch.
>
> **Query commands**
>
> `GET key`
>
> Print the stored value or NULL if the key is absent.
>
> `SUM l r`
>
> Print the sum of values whose keys fall in the inclusive interval [l, r]. The sum of an empty range is 0.
>
> `KTH k`
>
> Find the k-th smallest stored key in the current version, using 1-based indexing.
>
> Print key value, or NULL if fewer than k keys exist.
>
> `RANK key`
>
> Print the number of stored keys strictly smaller than key.
>
> **Historical queries**
>
> Historical queries operate on an immutable version rather than the current branch.
>
> - `HGET version key`
> - `HSUM version l r`
> - `HKTH version k`
> - `HRANK version key`
>
> They have the same output rules as their non-historical counterparts.
>
> Historical queries do not create versions or modify branches.
>
> **Difference queries**
>
> `DIFF name`
>
> Compare the current branch's state against the state pointed to by branch name.
>
> Print the number of keys whose stored values differ.
>
> An absent key and a key storing zero are different.
>
> **3. Three-Way Merging**
>
> `MERGE name`
>
> Merge the current branch with branch name.
>
> Every version has one or two parent links:
>
> - SET, DEL, and PICK versions have one parent.
> - Successful MERGE versions have two parents: the current branch's previous HEAD first, and the source branch's HEAD second.
> - Version 0 has no parents.
>
> A version is considered an ancestor of itself.
>
> Find all common ancestors of the current HEAD and the source branch's HEAD.
>
> The merge base is the common ancestor with the greatest numerical version ID.
>
> Let:
>
> - B = mapping stored by the merge-base version.
> - O = current branch's mapping.
> - T = source branch's mapping.
>
> For every key appearing in at least one of these mappings, compare its values. Treat an absent key as a separate special value.
>
> Apply the following rules in order:
>
> 1. If O == T, keep that value.
> 2. Otherwise, if O == B, take T.
> 3. Otherwise, if T == B, keep O.
> 4. Otherwise, mark the key as conflicting.
>
> If at least one conflict exists, print:
>
> `CONFLICT count smallest_key`
>
> Where count is the number of conflicting keys and smallest_key is the numerically smallest conflicting key.
>
> A failed merge must not change any branch, mapping, or version ID.
>
> If there are no conflicts, create a new version with the merged mapping and two parent links. Update only the current branch's HEAD.
>
> Print:
>
> `MERGED version_id`
>
> A successful merge creates a new version even if the merged mapping is unchanged.
>
> **4. Cherry-Picking**
>
> `PICK version`
>
> The selected version must have been created by SET or DEL.
>
> Let:
>
> - B = mapping of the selected version's parent.
> - T = mapping of the selected version.
> - O = mapping of the current branch.
>
> Apply the same three-way rules defined for merging, using B, O, and T.
>
> Since the selected commit is a single SET or DEL, it can change at most one key.
>
> If a conflict occurs, print:
>
> `CONFLICT 1 key`
>
> Do not change the current branch.
>
> Otherwise, create a new version with the resulting mapping and the current HEAD as its sole parent.
>
> Print:
>
> `PICKED version_id`
>
> A successful pick always creates a version, even if no values change.
>
> **5. Output**
>
> Print exactly one line for each input command, using the rules above.
>
> No debugging information, prompts, or additional text may be written to stdout.
>
> **6. Constraints**
>
> - 1 <= q <= 100000
> - -1000000000 <= key <= 1000000000
> - -1000000000 <= value <= 1000000000
> - At most 50,000 distinct keys.
> - At most 1,000 branches.
> - At most 2,000 combined MERGE and DIFF commands.
> - Branch names match `[a-zA-Z][a-zA-Z0-9_]{0,15}`.
> - Branch names are case-sensitive.
> - All branch creation names are unused.
> - All branch references exist.
> - All historical version IDs exist when referenced.
> - PICK references only versions created by SET or DEL.
> - Every SUM or HSUM satisfies l <= r.
> - Every KTH or HKTH has k >= 1.
>
> All sum calculations fit in a signed 64-bit integer.
>
> **8. Your Objective**
>
> Implement all commands and reproduce the exact output for every valid input.
>
> A correct solution must preserve old versions without destroying historical state, handle arbitrary branching histories, resolve conflicts correctly, and process large workloads efficiently.
>
> History is immutable. Your mistakes aren't.

The sample from the statement:

```
12
HEAD
SET 5 10
FORK dev
SET 5 20
SWITCH dev
SET 7 3
MERGE main
SUM 1 10
KTH 2
HGET 1 5
DIFF main
HEAD
```

The sample output given in the statement is:

```
0
1
OK
2
OK
3
MERGED 4
23
7 3
10
1
4
```

Programming, 800 points, 105 solves, author Zemi. Dialog only (five screenshots), a browser source editor and a Submit button; the accepted program is the answer.

![No Common ground dialog, part 1: initial state, input, mutation and branch commands](assets/01-challenge.png)

![No Common ground dialog, part 2: query commands, historical queries, difference queries, start of three-way merging](assets/02-dialog-format.png)

![No Common ground dialog, part 3: merge rules, conflict output, cherry-picking](assets/03-dialog-merge.png)

![No Common ground dialog, part 4: output rules, constraints, sample input and output](assets/04-dialog-constraints.png)

![No Common ground dialog, part 5: objective and the browser source editor](assets/05-dialog-editor.png)

The sample by hand: version 0 is empty and `main -> 0`. `SET 5 10` makes version 1 `{5:10}`. `FORK dev` points `dev` at 1. `SET 5 20` on `main` makes version 2 `{5:20}`. `SWITCH dev` selects `dev` (still at 1); `SET 7 3` makes version 3 `{5:10, 7:3}`. `MERGE main` from `dev`: heads 3 and 2 have common ancestors `{1, 0}`, so the base is 1 with `B = {5:10}`, `O = {5:10, 7:3}`, `T = {5:20}`. Key 5: `O == B`, take `T = 20`. Key 7: `T == B` (both absent), keep `O = 3`. No conflict, so version 4 with parents `(3, 2)` is created and `dev` moves to 4. Then `SUM 1 10 = 23`, `KTH 2 = 7 3`, `HGET 1 5 = 10`, `DIFF main = 1` (only key 7 differs), `HEAD = 4`.

## What I tried

Tried copying the map per version first; too much memory. Persistent segment tree roots with count, sum and hash per node handle DIFF, MERGE and PICK.

## Solution

### How a version is stored

The program reads all commands first, collects every key that appears in `SET` or `DEL`, and sorts the distinct keys once (`keys[0..K-1]`, with a sentinel `4000000000` appended so `K >= 1`). A leaf of the tree covers 16 consecutive keys: block index `idx >> 4`, slot `idx & 15`, and `N = ceil(K/16)` leaves.

Each version is the root of a persistent segment tree over the block indices. A leaf node stores `l` = block id, `r = 0`, `pad` = 16-bit presence mask, `c` = number of present keys, `s` = sum of present values, `h` = leaf hash; the 16 values live in `bp[block].v[0..15]`. An internal node stores its two children, `c = cL + cR`, `s = sL + sR` and `h = nodeh(hL, hR)`. Node 0 is the empty subtree. A `SET` or `DEL` copies one 16-slot block and the root-to-leaf path, and shares every other subtree with the previous version.

Hashes make whole subtrees comparable: `leafh(idx, val)` hashes one stored pair (forced odd), a leaf hash is the sum of its present pairs' `leafh`, and internal hashes combine child hashes with `nodeh`. Equal hashes are treated as equal subtrees by `DIFF` and by the three-way merge, so untouched parts of two versions are never descended into. Nodes and blocks are bump-allocated (`ncnt`, `bcnt`, both pools double on demand), which makes rollback of a failed `MERGE` or `PICK` a matter of restoring two counters.

![No Common ground: compressed keys, 16-slot blocks, path copying, node fields and rollback](assets/06-tree.png)

### Versions, merge base, three-way merge and PICK

Versions form a DAG: `SET`, `DEL` and `PICK` versions have one parent (`p1`), `MERGE` versions have two (`p1` = the current branch's previous head, `p2` = the source branch's head), and version 0 has none. For `MERGE name`, the merge base is the common ancestor of the two heads with the greatest version id. Because ids grow with every created version, marking all ancestors of both heads with bit 1 and bit 2 and scanning ids from `max(head)` downwards finds that base at the first id carrying both bits.

With `B` = base mapping, `O` = current head mapping and `T` = source head mapping, each key in `B u O u T` follows rules 1 to 4 in order (`O == T` keep, `O == B` take `T`, `T == B` keep `O`, otherwise conflict), where "absent" is its own value and a stored 0 is not absent. `PICK v` is the same three-way merge with `B = parent(v)`, `T = v`, `O = current head`; since `v` changes at most one key, a pick can report at most one conflict. Conflicts are counted over the whole mapping and the smallest key is remembered; the pools are then rolled back, so a failed merge or pick leaves no trace and consumes no version id. A successful merge or pick creates a new version even when the mapping is unchanged.

The code performs the merge directly on the persistent trees (`m3(b, o, t)`): if `O` and `T` subtrees have equal hashes the result is `O`; if `O` equals `B` the result is `T`; if `T` equals `B` the result is `O`. Only when none of these shortcuts applies does it descend, and at a leaf it evaluates the 16 slots one by one, counting conflicts and rebuilding the leaf only when the result differs from `O`.

![No Common ground: sample version DAG, merge base, three-way rules, m3 shortcuts and the sample merge](assets/07-merge.png)

### The accepted code, section by section

The accepted C++ program is `solve/no-common-ground/solve.cpp`. The submitted text was reformatted (the long one-line statements were wrapped, indentation kept); the logic is unchanged, 425 lines became 485. Eight figures show the whole file with each block highlighted and explained in the matching numbered box.

### Part 1: types, pools, hashes, node constructors (lines 1-69)

![annotated code, part 1: Node and Blk, bump pools, mix/leafh/nodeh, newnode/newleafnode, popc](assets/08-code-1.png)

- **1. Types, `Node`, `Blk`, pools.** `Node` is `l, r, c, pad, s, h`; for a leaf `l` is the block id and `pad` the 16-bit mask. `Blk` holds the 16 values of a leaf. `nd`/`bp` are bump-allocated arrays (`ncnt`, `bcnt`), `keys` is the compressed key array and `NB` its block count.
- **2. `ensure()` and `newblk()`.** Pools double from `2^19` nodes and `2^17` blocks; node 0 and block 0 are reserved (empty subtree, dummy block).
- **3. `mix`, `leafh`, `nodeh`.** `mix` is the SplitMix64 finalizer. `leafh(idx, val)` hashes one stored pair and is forced odd; `nodeh(a, b)` combines two child hashes and is forced nonzero.
- **4. `newnode` and `newleafnode`.** Internal node: `c`, `s` are the children's sums, `h = nodeh(h_l, h_r)`. Leaf: `l` = block id, `r = 0`, `pad = mask`, plus `c`, `s`, `h`.
- **5. `popc`.** Population count of a 16-bit mask with the `x &= x - 1` loop.

### Part 2: setk, delk, findleaf (lines 70-123)

![annotated code, part 2: persistent set, delete and leaf lookup](assets/09-code-2.png)

- **1. `setk`.** At a leaf, copy the 16 values into a fresh block; if the slot was present subtract its old `leafh` and value from `h` and `s`; write the new value, set the mask bit, add the new `leafh` and value, return a new leaf. On the way down recurse into the child holding block `idx >> 4` and build a new node; the other child is shared.
- **2. `delk`.** Clear the slot bit; if the mask is empty return 0 (the subtree becomes empty), otherwise copy the block, subtract the old `leafh` and value, return a new leaf. Internally, if both children are empty return 0, otherwise a new node.
- **3. `findleaf`.** Walk down by block index; at the leaf return it only if slot `idx & 15` is present, else 0.

### Part 3: qsum, qcnt, diffc (lines 124-173)

![annotated code, part 3: range sum, range count and difference count between two versions](assets/10-code-3.png)

- **1. `qsum`.** A node covers compressed indices `[lo*16, hi*16+15]`. Null or disjoint returns 0; full cover returns `nd[t].s`; at a leaf the slots in range are checked against `pad`; otherwise recurse into both children.
- **2. `qcnt`.** Same range logic returning `nd[t].c` on full cover and counting set mask bits at a leaf.
- **3. `diffc`.** Equal hashes mean equal subtrees, so return 0 at once; a null side returns the other side's count. At a leaf, slots whose presence differs are counted with `popc(ma ^ mb)`, and slots present in both with different values add one each. Internally recurse left and right with prefetch.

### Part 4: m3, the three-way merge on subtrees (lines 174-230)

![annotated code, part 4: hash shortcuts, the per-slot rules at a leaf and internal recursion](assets/11-code-4.png)

- **1. Globals and hash shortcuts.** `nconf` counts conflicts and `firstkey` keeps the smallest conflicting key. If `O` and `T` subtrees hash equally, keep `O`; if `O` equals `B`, take `T`; if `T` equals `B`, keep `O`. Every key in such a subtree follows the same rule, so the whole subtree is skipped.
- **2. Leaf: rules on 16 slots.** For each slot compare presence and value of `B`, `O`, `T`: `eot` (`O == T`) keeps `O`; `eob` (`O == B`) takes `T`; `etb` (`T == B`) keeps `O`; otherwise count a conflict, record `keys[lo*16+k]` if it is the first, and mark `bconf`. `same` tracks whether the result equals `O`. Return `o` if there was a conflict or the result is unchanged, return 0 if the result is empty, else build a new block and leaf with recomputed `s` and `h`.
- **3. Internal: recurse and share.** Recurse on the left and right children (prefetching all six nodes). If both results equal `O`'s children return `o`; if both are empty return 0; otherwise create one new node.

### Part 5: binary searches, command ids, branch table (lines 231-278)

![annotated code, part 5: lower_b, upper_b, cmpll, Cmd, FNV-1a branch hash table](assets/12-code-5.png)

- **1. `lower_b`, `upper_b`, `cmpll`.** `lower_b` is the first index with `keys[i] >= key`; `upper_b` the first with `keys[i] > key`; `cmpll` sorts keys.
- **2. Command ids and `Cmd`.** One enum value per command; `Cmd` stores the id, three integer arguments and a 24-byte branch name.
- **3. Branch table.** Open addressing with 4096 slots (`bslot`, index + 1) into `bname`/`bhead` (1100 entries). `bhash` is 32-bit FNV-1a; `bfind` probes until it matches or hits an empty slot; `badd` appends a branch with its head version.

### Part 6: main, parse commands, compress keys, allocate arrays (lines 279-341)

![annotated code, part 6: parse all commands, collect and sort keys, allocate version arrays](assets/13-code-6.png)

- **1. Locals; read q; allocate `cmd` and `kb`.** `cmd` holds all parsed commands, `kb` collects every `SET`/`DEL` key for compression.
- **2. Parse the q commands.** Read the command word and its arguments into `Cmd`; `SET` and `DEL` also append their key to `kb`.
- **3. Compress keys.** Append the sentinel `4000000000` (above the key limit, so `K >= 1` even with no edits), sort, keep distinct keys in `keys[0..K-1]`, and set `N = ceil(K/16)`.
- **4. Allocate version arrays and initialise.** `root`, `p1`, `p2`, `kind`, `fl`, `tl` have `q+2` entries. Node 0 is the empty subtree with parents -1; `nv = 1` is the next version id; branch `main` points to version 0.

### Part 7: command loop, SET to DIFF (lines 342-426)

![annotated code, part 7: SET, DEL, FORK, SWITCH, HEAD, GET/HGET, SUM/HSUM, KTH/HKTH, RANK/HRANK, DIFF](assets/14-code-7.png)

- **1. Loop; SET.** `hv` is the current branch head. `SET`: `idx = lower_b(key)`, `root[nv] = setk(root[hv], ...)`, parent `p1 = hv`, kind 1, the branch moves to `nv`, print `nv` and increment.
- **2. DEL; FORK; SWITCH; HEAD.** `DEL` checks `findleaf` first; if the key is absent the old root is reused, but a new version is still created and printed. `FORK` adds a branch at `hv`, `SWITCH` selects one, `HEAD` prints `hv`.
- **3. GET and HGET.** `rt` is `root[hv]` or `root[version]`; the key must exist in `keys[]` and its slot must be present (`findleaf`); print the value from the block or `NULL`.
- **4. SUM and HSUM.** Compressed range `[lower_b(l), upper_b(r) - 1]`; an empty range prints 0, otherwise `qsum`.
- **5. KTH and HKTH.** If `k > nd[rt].c` print `NULL`. Descend: if the left child count is at least `k` go left, otherwise subtract it and go right; at the leaf scan the set mask bits, and the `k`-th one prints `keys[lo*16+sl]` and its value.
- **6. RANK, HRANK and DIFF.** `RANK` counts stored indices in `[0, lower_b(key)-1]` with `qcnt` (0 when the index is 0). `DIFF` prints `diffc` of the current head and the named branch's head.

### Part 8: MERGE (merge base and rollback) and PICK (lines 427-485)

![annotated code, part 8: ancestor flags for the merge base, m3 with rollback, PICK](assets/15-code-8.png)

- **1. MERGE: find the merge base.** `sv` is the source branch head. If `sv == hv`, the base is `hv`. Otherwise mark `hv` with bit 1 and `sv` with bit 2, push both on `tl`, and scan ids from `max(hv, sv)` down to 0: skip unmarked ids, stop at the first id carrying both bits (the greatest common ancestor), else OR its flag into `p1` and `p2`. Finally clear the flags.
- **2. MERGE: three-way merge with rollback.** Save `ncnt` and `bcnt`, run `m3(root[base], root[hv], root[sv])`. On conflicts restore both pool pointers (no node, block, branch or version survives) and print `CONFLICT count smallest_key`. Otherwise store `root[nv] = res`, parents `(hv, sv)`, move the current branch and print `MERGED nv`.
- **3. PICK.** `v` is the picked version; `B = root[p1[v]]`, `O = root[hv]`, `T = root[v]`. Same `m3` and same rollback; on success the new version has only the current head as parent and prints `PICKED nv`.
- **4. End.** End of the switch, the command loop and `main`.

### Running it in an online compiler

The accepted source was run in Try It Online (tio.run, C++ gcc) with the sample input; the output matches the statement exactly (`0`, `1`, `OK`, `2`, `OK`, `3`, `MERGED 4`, `23`, `7 3`, `10`, `1`, `4`):

![Try It Online: the accepted C++ source, the sample stdin and the sample stdout](assets/16-online-compiler.png)

### Testing

The test script `solve/no-common-ground/run_tests.py` (which runs `work/no-common-ground/scr/test_solve.py`) compiles and runs the source through the Compiler Explorer (godbolt.org) API with `g++ 13.2 -O2` and compares it with an independent Python reference that stores every version as a plain `dict` (copied on write), computes merge bases by walking parent links and intersects the ancestor sets, and applies the three-way rules literally with a unique `ABSENT` sentinel.

- the sample;
- 19 edge cases: stored 0 versus absent, `DEL` of an absent key still creating a version, zero versus absent in `DIFF`, fast-forward merge, merging a branch with itself, a single conflict that consumes no version id, multiple conflicts reporting the smallest key, the merge rules for delete/change/keep, delete-versus-change conflict, picking a `SET` and a `DEL`, a conflicting pick, a no-op pick that still creates a version, historical queries on version 0 and old versions, `KTH`/`RANK`/`SUM` on empty or extreme inputs, case-sensitive branch names, a diamond history where the merge base is the greatest common ancestor, extreme keys and values, 40 keys spanning several blocks, 1000 branches (the maximum) and 2000 combined `MERGE`/`DIFF` commands (the maximum);
- 60 random command sequences (`q <= 45`, at most 9 keys) and 20 random sequences (`q <= 400`, at most 80 keys, 8 branches, merges and picks mixed in) against the reference;
- a medium case `q = 1500`, 400 keys, all 1500 output lines compared (225 ms);
- a large performance case `q = 100000` with 49,980 distinct keys (1800 random commands covering every command type, then 98,200 `SET`s over 49,000 keys): 461 ms, first 6397 output lines compared with the reference and the expected sequential version ids (Compiler Explorer truncates stdout at about 30 KB);
- a large conflict case `q = 100000`: two branches change the same 1000 keys differently, so the merge at output line 3003 prints `CONFLICT 1000 -1000000000`, followed by 96,996 more `SET`s; 302 ms, 6772 output lines compared, including the conflict line.

The full test output from the last run is:

```
No Common ground - tests (Compiler Explorer API, g++ 13.2 -O2)
solver : solve/no-common-ground/solve.cpp
sample : expected the 12 statement lines -> OK
edge   : set 0, get, del absent, del present                  OK
edge   : zero value vs absent in DIFF                         OK
edge   : merge fast-forward                                   OK
edge   : merge branch with itself                             OK
edge   : conflict single, failed merge consumes no id         OK
edge   : conflict multiple, smallest key                      OK
edge   : merge rules: delete vs change vs keep                OK
edge   : conflict delete vs change                            OK
edge   : pick set and pick del                                OK
edge   : pick conflict and no-op pick                         OK
edge   : pick already applied still creates a version         OK
edge   : historical queries on version 0 and old versions     OK
edge   : kth null, rank extremes, empty sum                   OK
edge   : branch names are case sensitive                      OK
edge   : diamond merge base is the greatest common ancestor   OK
edge   : extreme keys and values                              OK
edge   : many keys across blocks                              OK
edge   : 1000 branches (the maximum)                          OK
edge   : 2000 MERGE and DIFF commands (the maximum)           OK
stress : 60 random command sequences (q <= 45, <= 9 keys) vs reference: all OK
stress : 20 random sequences (q <= 400, <= 80 keys, branches/merges/picks): all OK
medium : q=1500, 400 keys, 1500 output lines vs reference: OK (2.0 s round trip, exec 225 ms)
largeP : q=100000, 49980 distinct keys, exec 461 ms, 6397 output lines checked (stdout truncated by the site): OK (3.2 s round trip)
largeC : q=100000, 1000-key conflict, exec 302 ms, 6772 output lines checked (stdout truncated by the site): OK (2.9 s round trip)
total time 46 s; RESULT: sample, 19 edge cases, 60 small + 20 medium random, q=1500 full, q=100000 performance and q=100000 conflict tests all passed
```

### Solver and verification

The source was submitted through the challenge form and accepted (105 solves). Solver: `solve/no-common-ground/solve.cpp`. Test scripts, capture scripts and figure sources are in `work/no-common-ground/`.

## Why it worked

- Persistent segment trees over compressed keys give every version its own root while sharing untouched subtrees, so `SET` and `DEL` cost `O(log N)` new nodes plus one 16-slot block, and historical queries are just a lookup starting from another root.
- Packing 16 keys per leaf keeps the node count low (about 12 levels for 50,000 keys) and makes a leaf a small fixed-size mask plus a value array; hashing leaves by summing per-key hashes makes updating `h` in `O(1)`.
- Hashing subtrees turns `DIFF` and the three-way merge into "skip equal subtrees" walks: equal hashes mean the whole subtree follows one rule (`O == T`, `O == B` or `T == B`), so only differing regions are visited.
- The merge base is a greatest-id common ancestor; because ids are assigned in creation order, a single descending scan over flags propagated to the two parents finds it without building ancestor sets.
- Bump allocation plus saving `ncnt`/`bcnt` before a merge gives an exact rollback for failed merges and picks; no partially built nodes or blocks can leak into later versions.
- "Absent" must be a distinct value from 0 everywhere (merge rules, `DIFF`, `GET`), and a no-op `SET`/`DEL`/`MERGE`/`PICK` still consumes a version id, while a failed one consumes none; testing those two rules separately caught nothing here but they are the easiest places for a persistent structure to go wrong.
- Writing an independent reference that copies dictionaries is slow but simple, and it is the right oracle for a structure this intricate: 19 hand-written cases plus 80 random sequences agreed on every output line.

## Flag

No flag string for this challenge. The source submitted through the challenge form was accepted; the solver is in `solve/no-common-ground/`.
