# Easy Math - misc, 50 - working ledger

## 2026-12-26 - intake

- Event: idktheCTF 2026.
- Challenge: **Easy Math**, category `misc`, 50 points, author `___jason___`, 223 solves at capture.
- Description (verbatim):

      2+3=10

      22+33=?

      Wrap your answer in idk{...}

- Files / connection info: none. Text-only, static, no instance.
- Captures saved to `work/easy-math/art/`: `challenges-page.png`, `easy-math-modal.png`.

## Field map

- Flag has a single field: the answer to `22+33`, wrapped in `idk{...}`.
- Supplying artifact: the two equations in the challenge description. There is no second artifact and no decoy set.
- No oracle is shipped, so the local check is arithmetic consistency (base uniqueness + two independent addition methods).

## Hypotheses

### H1 - the whole puzzle is base-5 arithmetic  (kept)

- `2+3=10` is false in base 10. In base *b*, the numeral `10` has value *b*, so the equation is `2+3 = b` → *b* = 5.
- Base 2/3: digits 2 and 3 do not exist. Base 4: `2+3 = 11₄`. Base ≥ 6: `2+3 = 5`, not `10`. Base 5 is unique.
- `22` and `33` use only digits below 5, so they are valid base-5 numerals and stay in the same base as the clue.
- `22₅ = 2·5 + 2 = 12`; `33₅ = 3·5 + 3 = 18`; sum = 30 = `1·25 + 1·5 + 0` = `110₅`.
- Column check: units `2+3 = 10₅` → write 0, carry 1; fives `2+3+1 = 11₅` → write 1, carry 1; leading 1 → `110`.
- Candidate: `idk{110}`.

### H2 - decimal operands, base-5 output  (rejected)

- 22 + 33 = 55 = `210₅` → `idk{210}`.
- Rejected: mixes bases inside one equation. The clue only introduces base 5 by writing the result `10`; a coherent puzzle keeps every numeral in the same base. Also `210` does not use the clue's `2+3=10` carry rule directly.

### H3 - viral operator `a+b = a·(a+b)`  (rejected)

- 2·(2+3) = 10; 22·(22+33) = 22·55 = 1210 → `idk{1210}`.
- Rejected: one example cannot define a new operator; many functions fit (e.g. `a²+b²−3`, `(a+b)·2`). The base-5 reading needs no invented rule and makes the clue a true arithmetic statement.

### H4 - base equals the sum, so the answer is always `10`  (rejected)

- 2+3 = 5 = `10₅`; 22+33 = 55 = `10₅₅` → `idk{10}`.
- Rejected: base would change per equation; the clue fixes a single base (5) for the whole puzzle.

## Local check (offline)

Command (player runs it):

    python -u solve/easy-math/solve.py

Observed output (saved to `work/easy-math/out/run.log`):

    bases where 2 + 3 = 10 holds: [5]
    22_5 = 12, 33_5 = 18, sum = 30 (decimal) = 110_5
    column-by-column in base 5:
      2 + 3 = 5  ->  digit 0, carry 1
      2 + 3 + carry 1 = 6  ->  digit 1, carry 1
    result: 110_5
    for contrast, 55 written in base 5 is 210 (mixed-base reading, rejected)
    flag candidate: idk{110}

## Decision

- Answer: `idk{110}`. Both independent checks (decimal conversion, column addition) agree, and base 5 is the unique base satisfying the clue.
- Do not spend attempts on `210`, `1210`, or `10`.

## Status

- [x] derived and locally verified
- [ ] player submission confirmed - update this line when the dialog shows the solve
