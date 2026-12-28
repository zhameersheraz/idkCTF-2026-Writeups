# Hash Puzzles 1

**Category:** Hash-Puzzles
**Author or team:** zham (0xZen)
**Tools:** Python 3, CyberChef

## Challenge

> I've got a hash. You've got a computer.
>
> Find the string that produces the exact SHA-256 digest below.
>
> **Target SHA-256:**
>
> `5e90e15538b1c1985c83f6122e0452e9d4227474c2c7114a96c60c3131ad4e9c`
>
> **Rules**
>
> Your submitted string must follow this format:
>
> `idktheCTF-2026:<nonce>`
>
> Where:
>
> - `<nonce>` is a decimal integer between 0 and 20000000, inclusive.
> - No leading zeroes are allowed, except for 0 itself.
> - The hash is calculated over the complete ASCII string.
> - The SHA-256 digest must match the target exactly.
>
> **Example candidate:**
>
> `idktheCTF-2026:12345`
>
> That example is not the solution.
>
> Submit the complete string, not the hash or the program used to discover it.

Hash puzzles, 300 points, 95 solves, author Zemi. There is no handout file: the challenge is the dialog text and one 64-character hex digest.

![the Hash Puzzles 1 challenge dialog](assets/01-challenge.png)

## What I tried

The first sweep read the bound as 2,000,000 and missed. The range is 20,000,001 nonces; a linear sweep hits at 19382417.

## Solution

### Reading the rules

The four bullets pin the problem down completely:

- the string is `idktheCTF-2026:` followed by a nonce, hashed as ASCII;
- the nonce is a canonical decimal integer in `[0, 20000000]`, so `007` is out and `7` is in;
- the SHA-256 digest of that string must equal `5e90...4e9c`;
- the answer to submit is the preimage string itself, not the digest and not the script.

That is 20,000,001 candidate strings. SHA-256 is one-way, so there is no formula that turns the target digest back into the nonce. What makes the challenge solvable is the small range: the nonce is a number between 0 and 20,000,000, so we can simply try all of them, hash each candidate and keep the one whose digest equals the target.

### First attempt: the too-short sweep

The dialog arrived as a 485x912 phone screenshot, and on the first read I noted the nonce bound as 2,000,000, dropping one zero from `20000000`. I wrote the solver and ran a sweep over 0..2,000,000: 2,000,001 hashes, no match. The highlighted lines in the terminal capture are the command, the empty result and the hint that the real range is ten times larger:

![terminal: the first sweep 0..2,000,000 ends with no match](assets/02-narrow-search.png)

Before suspecting the range I checked the other easy explanation, the format: the same short sweep with lowercase and uppercase prefixes, an underscore instead of the hyphen, a missing colon and a few similar variants. Every variant was empty too, so the prefix was not the problem.

Zooming into the dialog showed the actual line: `<nonce> is a decimal integer between 0 and 20000000, inclusive`, which is 20 million, not 2 million. The example candidate also checked out at that zoom: `sha256("idktheCTF-2026:12345")` is `ec2d4c37...`, not the target, exactly as the dialog says.

### The full sweep, and where 19382417 comes from

With the right bound the solver is the same loop run to 20,000,000. The loop is the whole solution, and it is only a few lines:

```
for n in range(0, 20_000_001):                          # try every allowed nonce in order
    s = "idktheCTF-2026:" + str(n)                      # build the candidate ASCII string
    if hashlib.sha256(s.encode()).hexdigest() == TARGET:  # does its digest equal the target?
        print(n, s)                                     # yes: this n is the nonce, stop
        break
```

So where does `19382417` come from? It is not decoded from the digest and it is not computed by a formula. It is simply the value of the loop counter `n` on the iteration where the comparison becomes true. The loop tries `n = 0`, `n = 1`, `n = 2`, and so on; at `n = 19382417` the digest of `idktheCTF-2026:19382417` is exactly the target digest, the `if` succeeds, and the loop stops and prints that counter value. Because the counter starts at 0, this is the 19,382,418th candidate tested (`n + 1`).

Another way to say it: the target digest was made by hashing one particular nonce, and the only way to find that nonce is to hash candidates until one matches. The sweep is a brute-force search, and `19382417` is the label of the key that opened the lock.

The sweep space and the pipeline for one candidate look like this:

![the candidate pipeline and the 0..20,000,000 sweep, with the hit at 19,382,417](assets/03-search-space.png)

The hit sits at 96.9% of the range, just under the upper bound, which is why the 2,000,000 sweep (the first 10%) could never have found it. The table below shows the counter around the hit: `n = 19382416` hashes to `d075...`, which is not the target; the next candidate, `n = 19382417`, hashes to `5e90...4e9c`, which is the target, so the loop stops there and never tests `19382418`.

![the sweep is a counter: the first n whose digest equals the target is 19382417](assets/04-avalanche.png)

There is no structure to exploit along the way: SHA-256's avalanche means neighbouring nonces hash to unrelated digests, and the dialog's example is just another miss. The solver output below shows the same story: the `search` line reports 19,382,418 hashes checked and the first match at nonce 19382417, and the `string` line glues that counter value onto the prefix.

![terminal: the solver finds nonce 19382417, the digest matches, and the range and canonical-decimal rules pass](assets/05-solver.png)

That took 19,382,418 hashes and 74.5 seconds in plain Python, about 260,000 hashes per second. Exactly one nonce in the range matches: a second match would need a second preimage of a 256-bit digest among 20 million candidates, which has probability about `20,000,000 / 2^256`.

### Solver and verification

The complete string to submit is:

It is verified twice: the solver recomputes the digest, checks that the nonce is in range and canonical decimal, and compares the string with the expected answer; and CyberChef's SHA2 operation (Size 256) on `idktheCTF-2026:19382417` returns the target digest byte for byte.

![CyberChef: SHA2 size 256 of idktheCTF-2026:19382417 equals the target digest](assets/06-cyberchef.png)

Solver: `solve/hash-puzzles-1/solve.py` (attached): sweeps nonces 0..20000000, hashes `idktheCTF-2026:<nonce>` with `hashlib.sha256`, stops at the first digest equal to the target and re-checks the digest, the range and the canonical decimal rule. Passing `--max 2000000` reproduces the too-short first search. Working notes are in `notes.md`.

## Why it worked

- A SHA-256 preimage is infeasible in general, but the challenge caps the nonce at 20,000,000, so the intended solution is enumeration: 20,000,001 candidates, about 75 seconds in pure Python.
- The nonce `19382417` is not derived from the target digest. It is the loop counter value at the first iteration where `sha256("idktheCTF-2026:<n>")` equals the target, so the search itself produces the answer. The target was generated from that nonce, which is why a match is guaranteed to exist in the range.
- Read bounds twice. I first transcribed `20000000` as `2000000` and spent a sweep on the first 10% of the space. Because the hit is at 96.9%, the wrong bound gave a clean "no match" and no misleading partial result.
- Before blaming the range, I did check the format with several prefix variants; none of them matched either, which pointed back at the number.
- SHA-256 avalanche is visible even in a five-row table: 19382416 and 19382418 share zero leading hex characters with the target, so there is no shortcut other than hashing each candidate.
- The submission is the preimage string `idktheCTF-2026:19382417`, not the hash and not the script. This challenge does not use the `idk{...}` wrapper.
- For the CyberChef check the `input=` parameter has to be unpadded base64: with a padded or plain value the page loaded with an empty input and showed `e3b0c442...`, the SHA-256 of the empty string. Removing the `=` padding made CyberChef keep the string and bake the right digest.

## Flag

```
idktheCTF-2026:19382417
```
