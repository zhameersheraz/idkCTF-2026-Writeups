# No Common ground - working notes

## Handout

- No files. Browser-based programming challenge (source editor + Submit button).
- Category: programming. 800 points, 105 solves, author Zemi.
- No flag string: the submitted source is judged against the hidden tests.

## Statement

- Versions: version 0 = empty mapping, main points to 0 and is current. Keys and values are signed 64-bit integers;
  stored 0 != absent key. Every successful SET/DEL/MERGE/PICK creates a new immutable version, even if the mapping is
  unchanged; ids are sequential from 1; failed merges/picks consume no id.
- Commands (q <= 100000):
  - SET key value -> new version (parent = previous head), print id; DEL key -> new version even if absent, print id.
  - FORK name (new branch at current head, print OK); SWITCH name (OK); HEAD (print version id).
  - GET key (value or NULL); SUM l r (sum of values with keys in [l, r]); KTH k (1-based, "key value" or NULL);
    RANK key (number of stored keys < key).
  - Historical: HGET v key, HSUM v l r, HKTH v k, HRANK v key (same output rules, no state change).
  - DIFF name: count keys whose stored values differ between current head and branch head (absent != 0).
  - MERGE name: three-way merge of current head (O) and source branch head (T) against merge base B.
    Parent links: SET/DEL/PICK one parent, MERGE two parents (current head first, source head second), v0 none.
    Merge base = common ancestor with greatest version id (a version is its own ancestor).
    Rules per key in B u O u T (absent is a value): 1) O == T keep; 2) O == B take T; 3) T == B keep O;
    4) else conflict. Conflicts -> "CONFLICT count smallest_key", nothing changes (no version id consumed).
    Otherwise new version with two parents, current branch moves, print "MERGED id".
  - PICK v (v created by SET or DEL): B = parent(v), T = v, O = current head, same rules; conflict -> "CONFLICT 1 key"
    (at most one key changes); success -> new version with current head as sole parent, "PICKED id".
- Constraints: 1 <= q <= 100000; keys/values in [-1e9, 1e9]; at most 50000 distinct keys; at most 1000 branches;
  at most 2000 combined MERGE+DIFF; branch names [a-zA-Z][a-zA-Z0-9_]{0,15}, case-sensitive, unique;
  SUM/HSUM l <= r; KTH/HKTH k >= 1; sums fit signed 64-bit.
- Sample: 12 commands -> 0, 1, OK, 2, OK, 3, MERGED 4, 23, 7 3, 10, 1, 4.

## Approach (accepted C++ code)

- Offline: read all q commands first, collect every SET/DEL key, sort + unique into keys[0..K-1] with a sentinel
  4000000000 appended (so K >= 1); N = ceil(K/16) blocks.
- Persistent segment tree over block indices [0, N-1]. Leaf covers 16 keys: Node {l = block id, r = 0, pad = 16-bit
  mask, c = count, s = sum, h = hash}; Blk = 16 ll values. Internal Node: l, r children, c = cL+cR, s = sL+sR,
  h = nodeh(hL, hR). Node 0 = empty subtree.
- Hashes: SplitMix64 mix; leafh(idx, val) | 1; nodeh(a, b) | 1; leaf h = sum of leafh over present slots
  (updated by subtracting old leafh and adding new). Equal hashes => equal subtrees, used by diffc and m3 to prune.
- Pools: nd (bump ncnt, doubles from 2^19) and bp (bump bcnt, doubles from 2^17). Failed MERGE/PICK restores ncnt/bcnt
  (rollback of all tentative allocations).
- setk: copy leaf block, update value/mask/c/s/h, new leaf; copy path to root, share the other child.
  delk: clear slot; empty mask -> 0; else copy block/leaf; collapse empty internal nodes to 0.
  findleaf: walk to block, return leaf iff slot bit set.
- qsum/qcnt: compressed range [a, b]; full cover returns s / c; leaf scans mask slots.
  diffc: hash equal -> 0; null -> other count; leaf popc(ma^mb) + value diffs on common slots; else recurse.
- m3(b, o, t): shortcuts ho==ht -> o, ho==hb -> t, ht==hb -> o; leaf applies rules 1-4 per slot, counts conflicts
  and records first (smallest) key, returns o if unchanged or conflicted (caller rolls back), 0 if empty, else new
  leaf; internal recurses, returns o if both children unchanged, 0 if empty, else new node.
- Merge base: if sv == hv base = hv; else mark hv with bit 1, sv with bit 2, scan ids from max(hv, sv) down to 0,
  propagate flags to p1/p2, first id with flag 3 is the base (greatest common ancestor); clear flags via stack tl.
- Version arrays root/p1/p2/kind/fl/tl of size q+2. Branch table: 4096-slot open addressing (FNV-1a), bname/bhead
  arrays of 1100 (branch names <= 16 chars).
- Queries: GET/HGET via lower_b + exact key check + findleaf; SUM/HSUM [lower_b(l), upper_b(r)-1];
  KTH/HKTH descend by left counts then scan mask; RANK/HRANK qcnt prefix [0, lower_b(key)-1]; DIFF diffc.

## Tooling / presentation (programming category: online compiler + code walkthrough, no Kali)

- Tests: Compiler Explorer API (`scr/ce.py`, `scr/test_solve.py`; g++ 13.2 -O2); reference = Python dict per version,
  merge base by ancestor-set intersection, three-way rules literal.
- Online run: Try It Online (tio.run, C++ gcc) sample -> statement output -> assets/16-online-compiler.png
  (`work/string-surgery/scr/tio_capture.mjs`, `work/annotate_tio.py`).
- Dialogs: `scr/make_dialog.py` -> 01-challenge, 02-dialog-format, 03-dialog-merge, 04-dialog-constraints,
  05-dialog-editor.
- Diagrams: `scr/make_figs.py` -> 06-tree.png (keys/blocks/leaf, path copying, node meaning, rollback) and
  07-merge.png (sample DAG, merge base, rules table, m3 shortcuts, sample walk).
- Code walkthrough: `scr/make_figs.py` (shared `work/code_figs_cpp.py`) -> 08-code-1 (1-69), 09-code-2 (70-123),
  10-code-3 (124-173), 11-code-4 (174-230), 12-code-5 (231-278), 13-code-6 (279-341), 14-code-7 (342-426),
  15-code-8 (427-485). Long lines were wrapped (logic unchanged; 425 -> 485 lines).

## Tests (`scr/test_solve.py`, last run 46 s)

- sample OK.
- 19 edge cases OK: set 0 / get / del absent / del present; zero vs absent in DIFF; merge fast-forward; merge branch
  with itself; conflict single with no id consumed; conflict multiple with smallest key; merge rules delete/change/keep;
  conflict delete vs change; pick set and del; pick conflict and no-op pick; pick already applied still creates a
  version; historical queries on version 0 and old versions; kth null / rank extremes / empty sum; case-sensitive
  branch names; diamond merge base = greatest common ancestor; extreme keys/values; many keys across blocks;
  1000 branches (max); 2000 MERGE+DIFF commands (max).
- 60 random sequences (q <= 45, <= 9 keys) and 20 random (q <= 400, <= 80 keys, 8 branches): all OK.
- medium q=1500, 400 keys: full output vs reference OK (exec 225 ms).
- largeP q=100000, 49980 distinct keys: exec 461 ms, 6397 output lines checked (CE truncates at ~30 KB), OK.
- largeC q=100000 with a 1000-key conflict (line 3003 "CONFLICT 1000 -1000000000"): exec 302 ms, 6772 output lines
  checked, OK.

## Artifacts

- `solve/no-common-ground/solve.cpp` (accepted, reformatted/wrapped 425 -> 485 lines).
- `solve/no-common-ground/run_tests.py`.
- `work/no-common-ground/scr/`: `ce.py`, `test_solve.py`, `make_dialog.py`, `make_figs.py`.
- `work/no-common-ground/out/`: `sample.in`, `largeP.in`, `test_run.txt`, `tio_sample.png/.json`.
- `writeups/no-common-ground/assets/`: 01-05 dialogs, 06-tree, 07-merge, 08..15 code, 16-online-compiler, raw/.

## Status

- [x] statement read; sample checked by hand
- [x] persistent tree + three-way merge + rollback understood
- [x] online compiler run (tio.run) captured
- [x] 5 dialog images, 2 diagrams, 8 code walkthrough figures
- [x] sample, 19 edge cases, 60 + 20 random, q=1500, q=100000 performance and conflict tests pass
- [x] write-up, notes, figures
