# Hash Puzzles 8 - idktheCTF 2026

| Player | Team | Category |
|---|---|---|
| zham | 0xZen | Hash Puzzles |

**Flag:** the 321-character certificate line to submit is:

```
103759|0010836e|00020d55,00076fc8;0009ab71,000cfcaf;000914a3,0002db19;000a9f40,00051df9;000de8e2,0002210b;00028e73,0008639d;000dacdd,000d174b;000a4a0d,00247012;00041a2a,001148dc;000c7225,001283b3;00032e3f,0009cf6f;000e2e12,000f0654;000cc140,000b7822;000b00bd,001c07b1;000bed96,000a4ece;000170c7,005aa06f;000ab7fc,00070300
```

---

## 1. What we got

> One message. One hash.
>
> Surely there can't be another.
>
> You've been given a deterministic message consisting of 262,144 blocks and its cryptographic commitment.
>
> Your objective is to construct a different message of exactly the same length that produces the same commitment.
>
> You cannot submit the original message.

Hash puzzles, 600 points, 65 solves, author Zemi. The platform card is titled **Hash Puzzles 8** while the description itself opens with the heading **Hash Puzzles 9: Second Opinion**; it is the same series as Hash Puzzles 1 and again has no handout files, only the dialog text. The dialog arrived as five scrolled screenshots, which I stitched back into one card and split at the section headings.

![Hash Puzzles 8 dialog, part 1: title, hash function, original message, objective](assets/01-challenge.png)

The rest of the dialog defines the certificate: the 17 collision stages, the bridge into the original message, the expansion rule and the submission format.

![Hash Puzzles 8 dialog, part 2: expandable message construction and bridging](assets/02-dialog-rules.png)

![Hash Puzzles 8 dialog, part 3: expanding the certificate, submission format, goal](assets/03-dialog-format.png)

The specification in short:

- The hash keeps a 40-bit state, exactly five bytes, and starts from the IV derived below.
- Each block is a 32-bit unsigned integer in four bytes, big-endian, and the compression function mixes the current state with one block.
- The original message has 262,144 blocks, each derived from a SHA-256 prefix and the big-endian block index.
- The commitment is a final SHA-256 over a domain prefix, the last state and the block count 262144.

The exact formulas, with the dialog's byte-string bars kept verbatim in this block:

```
IV state    : SHA256(b"HP9|IV")[:5]
compression : F(state, word) = SHA256(state || BE32(word))[:5]
orig block i: int.from_bytes(SHA256(b"HP9|original|" + BE32(i))[:4], "big")   for i = 0..262143
commitment  : SHA256(b"HP9|FINAL|" || state || BE32(262144))
```

The original commitment is `8b6844e8fbed3c74302032708b2ec42e8bc1ee225322157e044dbec9dbc085d2`.

---

## 2. The hash and the original message

The construction is a truncated SHA-256 chain. The state is only five bytes, so `F` hashes nine bytes (5 state + 4 block) and keeps the first five bytes of the digest; after 262,144 blocks the final state is wrapped once more with a domain-separated prefix and the block count. A 40-bit state means only 2^40 possible values, which is small enough for collisions, and that is the whole point of the challenge.

Before building anything I checked my reading of the spec by recomputing the original message and its commitment:

```
IV  = SHA256(b"HP9|IV")[:5]                       = d3dba3b619
state after 262,144 blocks                        = a08cc1a773
SHA256(b"HP9|FINAL|" || state || BE32(262144))   = 8b6844e8...dbc085d2  (matches the dialog)
```

The recomputed commitment matches the one in the dialog, so BE32, the prefixes, the block derivation and the raw 5-byte truncation are read correctly. The dialog screenshot shows the commitment in a horizontally scrollable line, so the full value was taken from the text that came with the screenshots; the recomputation confirms it independently.

---

## 3. What the certificate has to do

The goal is a second message that has the same length (262,144 blocks), the same final state (so the same commitment) and differs from the original in at least 60,000 block positions. The certificate is an expandable message: 17 collision stages, then a bridge into the original chain, then the original tail.

- At stage i the current state is S. The short branch is one block `a[i]`, ending in `F(S, a[i])`. The long branch is `2^i` copies of `FILL(i)` followed by one block `b[i]`, ending in `F(T, b[i])` where T is the state after the fillers. Both branches must end in the same 40-bit state, and the next stage starts from that shared state.
- `FILL(i) = 0xA5A5A5A5 ^ ((0x9E3779B9 * (i + 1)) & 0xFFFFFFFF)`.
- After the 17 stages the state is S17. The bridge picks `j` in `[65536, 131089]` and a 32-bit block `bridge` with `F(S17, bridge) = H[j]`, where `H[j]` is the original state after its first j blocks.
- Expansion: `mask = j - 1 - 17`. Bit i of mask selects the short branch (0) or the long branch (1). The 17 branches then produce exactly `17 + mask = j - 1` blocks; the bridge is block `j - 1`; the original blocks `j..262143` follow.

With the certificate found in this solve (j = 103759, bridge = 0010836e, mask = 103741 = 0b11001010100111101, 10 long branches and 7 short ones) the message looks like this:

![the certificate expands to 103,758 branch blocks, 1 bridge block and 158,385 original blocks](assets/04-construction.png)

The arithmetic is exact: the long branches (stages 0, 2, 3, 4, 5, 8, 10, 12, 15, 16) give 2 + 5 + 9 + 17 + 33 + 257 + 1025 + 4097 + 32769 + 65537 = 103,751 blocks, the 7 short branches give 7 blocks, total 103,758 = j - 1. Adding the bridge and the 158,385 original blocks from index 103,759 gives 262,144 blocks. Every one of the 103,759 blocks before the tail differs from the original block at that position, so the difference count is 103,759, well above the 60,000 required, while the tail is shared with the original message.

---

## 4. Finding the 17 collisions

Each stage is a collision between two one-block functions into a 40-bit space:

```
short side:  a -> F(S, a)      a is a free 32-bit block
long side:   b -> F(T, b)      b is a free 32-bit block, T = state after the 2^i fillers
```

Because both a and b are free, this is a classic birthday problem, not a preimage search. The state has 2^40 values, so two lists of about 2^20 outputs already collide: store `F(S, a)` for `a = 0..2^20-1` in a table, then scan `b = 0, 1, 2, ...` and look up `F(T, b)`. Each b hits the table with probability `2^20 / 2^40 = 2^-20`, so the expected work is 2^20 short-side hashes plus 2^20 long-side hashes per stage.

![one stage: store 2^20 short-side states, scan the long side until a state repeats](assets/05-collision.png)

The filler state T is computed directly by iterating F 2^i times with FILL(i); over the 17 stages that is 2^17 - 1 = 131,071 steps, negligible next to the collision search.

The solver (`solve/hash-puzzles-8/solve.py`) does the search in Python with numpy and an 8-worker process pool over shared memory: each stage builds a sorted table of 2^20 short-side states (uint64, 5 bytes big-endian as an integer), then the workers scan disjoint ranges of b in chunks and look the outputs up with `numpy.searchsorted`. A stage normally hits within the first 2^20 to 2^21 long-side candidates; stage 15 was unlucky and needed a second short-side chunk (2,097,152 short hashes and 6,291,456 long-side candidates). Total for the 17 stages: 18,874,368 short-side hashes and 24,117,248 long-side hashes. Each stage asserts `F(S, a) == F(T, b)` and passes that shared state to the next stage; after stage 16 the state is S17 = `41cf73fa93`.

![terminal: 17 stage collisions, bridge, certificate and verification](assets/06-solver.png)

---

## 5. Bridging into the original message

With S17 fixed, the bridge search is a lookup against the original chain. I computed the original states `H[j]` for all j in `[65536, 131089]` (65,554 five-byte targets), stored them sorted, and scanned `bridge = 0, 1, 2, ...`: for each bridge compute `F(S17, bridge)` and look it up. One bridge matches one of the targets with probability `65554 / 2^40`, so the expected scan is about 16.8 million bridges. This solve got lucky: `bridge = 0010836e` hit `H[103759] = 79f5b90ad8` after only 1,572,864 bridge candidates.

The range of j is what makes the mask fit: `mask = j - 18` must be a 17-bit number, so `j <= 131089 = 2^17 + 17`, and `j >= 65536` keeps the number of differing blocks (the first j blocks) above 60,000 with room to spare.

---

## 6. Flag: the certificate and verification

The complete submission line, 321 characters, is:

```
103759|0010836e|00020d55,00076fc8;0009ab71,000cfcaf;000914a3,0002db19;000a9f40,00051df9;000de8e2,0002210b;00028e73,0008639d;000dacdd,000d174b;000a4a0d,00247012;00041a2a,001148dc;000c7225,001283b3;00032e3f,0009cf6f;000e2e12,000f0654;000cc140,000b7822;000b00bd,001c07b1;000bed96,000a4ece;000170c7,005aa06f;000ab7fc,00070300
```

Its header: j = 103759, bridge = 0010836e, 17 pairs, mask = 103741 = `11001010100111101` in binary. Expanding the branches gives 103,758 blocks, the bridge is block 103,758, and the original blocks 103,759..262,143 complete the 262,144-block message.

The solver re-checks every rule in the dialog after expanding: the format (17 pairs, 8 lowercase hex chars each), the j range, the 17 stage collisions, the bridge equality, the message length, the difference count (103,759 differing blocks) and the final commitment, which equals the dialog value. As a second check I wrote `work/hash-puzzles-8/scr/independent_check.py` straight from the dialog text, sharing no code with the solver; it re-parses the certificate, replays the stages, expands the message and recomputes the commitment, and passes every check.

![terminal: independent verifier replays the certificate and matches the commitment](assets/07-verify.png)

CyberChef can check the commitment step without any Python: the 19-byte preimage (the HP9 FINAL domain prefix, the 5-byte final state `a08cc1a773` and BE32(262144)) written as hex, through From Hex and SHA2 (Size 256), returns `8b6844e8...dbc085d2`, the commitment from the dialog. The 262,144-block chain itself stays in the scripts.

![CyberChef: From Hex and SHA2-256 on the 19-byte commitment preimage return the dialog commitment](assets/08-cyberchef.png)

Solver: `solve/hash-puzzles-8/solve.py` (attached, certificate in `solve/hash-puzzles-8/certificate.txt`): recomputes the original commitment, finds the 17 stage collisions with a 40-bit birthday search, finds the bridge, expands the certificate and verifies the result; `--verify-only` re-checks a saved certificate, `--self-test` only recomputes the original commitment. Working notes are in `notes.md`.

---

## 7. Notes / what I learned

- An expandable message turns a small-state collision into a variable-length substitute message. Seventeen stages with long branches of `2^i + 1` blocks give 2^17 possible lengths, and a single bridge block connects any of those lengths to the original chain.
- The 40-bit state is the vulnerability: a collision costs about 2^20 work by the birthday bound, not 2^40. Both a and b have to be free search variables; fixing either side would turn the stage into a 2^40 preimage search.
- Each stage only needs the short-side table once and a scan on the long side; 2^20 states per stage is 8 MB as uint64, which fits comfortably in shared memory and makes the 8-process pool simple (the parent sorts, the workers hash into shared buffers).
- Stage 15 showed the tail risk of a birthday search: the first table plus 4,194,304 long-side candidates missed (a few percent chance), so the solver adds a second 2^20 chunk instead of giving up.
- The bridge search is the other birthday-style trade: 65,554 targets in a 2^40 space, expected ~16.8M tries, found after 1.57M. A fixed j would have been a 2^40 preimage search.
- The first blocks of the constructed message are certificate blocks, the first blocks of the original are hash-derived, so all 103,759 positions before the shared tail differ; the minimum of 60,000 is what forces j >= 65536 and therefore the lower end of the allowed j range.
- The dialog title quirk (platform card "Hash Puzzles 8", description heading "Hash Puzzles 9: Second Opinion") is worth noting when searching for this challenge later; the write-up uses the platform name.
