# Bad Ledger

**Category:** Programming
**Author or team:** zham (0xZen)
**Tools:** C++, Compiler Explorer, tio.run

## Challenge

> Veyron Industrial Systems has recovered a damaged accounting export. Some records are malformed, some have invalid checksums, and some transaction IDs appear more than once.
>
> Reconstruct the account balances using only accepted records.
>
> **Input**
>
> The first line contains an integer N, the number of records. The next N lines each contain one record with four fields, ID, ACCOUNT, AMOUNT and CHECK, separated by vertical bars.
>
> A record is valid only when all of the following rules hold:
>
> - ID matches `[A-Z0-9]{1,12}`.
> - ACCOUNT matches `[a-z][a-z0-9_]{0,15}`.
> - AMOUNT is a canonical signed decimal integer. A leading `+` is forbidden, and leading zeroes are forbidden except for `0`.
> - AMOUNT is between -1000000 and 1000000, inclusive.
> - CHECK is a canonical non-negative decimal integer.
> - CHECK equals the sum of ASCII byte values in `ID:ACCOUNT:AMOUNT`, modulo 997.
>
> Malformed records are ignored. An ID becomes used only when its record is accepted. Ignore any later valid record using the same accepted ID.
>
> **Output**
>
> For every account with at least one accepted transaction, print:
>
> `ACCOUNT BALANCE`
>
> Print accounts in ascending lexicographical order. Balances are integer cents. Print accounts even if their final balance is zero.
>
> If no records are accepted, print nothing.
>
> **Constraints**
>
> - 1 <= N <= 100000
> - Each record line is at most 128 bytes.

Programming, 100 points, 71 solves, author Zemi. There is no handout file: the challenge is a browser form with a source editor and a Submit button. The submission is judged against the test data, so there is no flag string to paste back; the accepted Python program is the answer.

![the Bad Ledger challenge dialog](assets/01-challenge.png)

## What I tried

Read the record rules and tried validating line by line. Regexes plus the mod-997 checksum decide acceptance; the accepted C++ source is the flag.

## Solution

### The rules that decide acceptance

The statement is complete, so the main work is implementing every rule literally and not letting Python's permissive conversions accept malformed records.

**Field formats.** All four fields are matched against one anchored byte regex:

```
([A-Z0-9]{1,12})\|([a-z][a-z0-9_]{0,15})\|(0|-?[1-9][0-9]*)\|(0|[1-9][0-9]*)
```

- `ID`: one to twelve characters from `A-Z0-9`.
- `ACCOUNT`: a lowercase letter followed by zero to fifteen characters from `a-z0-9_`.
- `AMOUNT`: either `0`, or an optional `-` followed by a non-zero digit and more digits. This forbids `+5`, `-0`, `05`, `00`, and empty values.
- `CHECK`: either `0` or a non-zero digit followed by digits. This forbids leading zeros on the check.

Using `fullmatch` on the line with the trailing `\r` stripped is important: a line with trailing junk, an extra vertical bar, or a `\n`-style artifact must not be accepted just because a prefix matches.

**Range.** After the regex, parse the amount and require `-1000000 <= value <= 1000000`.

**Checksum.** The check is the sum of the ASCII byte values of the exact string `ID:ACCOUNT:AMOUNT`, modulo 997. It must be computed over the original field bytes, not over the parsed integer, so that `0` is one byte and `125` is three bytes.

**ID de-duplication.** An ID is consumed only when a record is accepted. The order of checks therefore matters:

1. malformed record: ignore, ID stays unused;
2. out-of-range amount: ignore, ID stays unused;
3. bad checksum: ignore, ID stays unused;
4. ID already accepted earlier: ignore the whole record;
5. otherwise accept the record, mark the ID as used and add the amount to the account balance.

So a malformed line with ID `X` followed by a valid line with ID `X` still credits the valid line, while a second valid line with an already accepted ID is dropped.

**Output.** Keep every account that had at least one accepted transaction, even if its balance returns to zero. Sort account names in ascending lexicographical order and print `ACCOUNT BALANCE`. If no record was accepted, print nothing.

### The accepted code, section by section

The accepted Python program is `solve/bad-ledger/solve.py`, 35 lines. The figure below shows the core (lines 6-31) with each block highlighted and explained in the matching numbered box:

![annotated code: the bytes regex, reading lines, regex check, range check, checksum, duplicate ID, output](assets/02-code.png)

- **1. One anchored bytes regex.** `ID`, `ACCOUNT`, `AMOUNT` and `CHECK` are matched in one `fullmatch`; the amount pattern allows `0` or an optional minus followed by a non-zero digit and digits (so no `+`, no leading zeros and no `-0`), and the check pattern allows `0` or a non-zero digit followed by digits (so no leading zeros on the check).
- **2. Read lines, `seen` set, `balances` dict.** The input is read as bytes and split on newlines; `n` is the first line; `seen` holds accepted IDs and `balances` maps each account to its running sum.
- **3. Regex first.** `fullmatch` on the line with a trailing `\r` stripped; a failed match is skipped and does not consume the ID.
- **4. Range check.** Parse `AMOUNT` and require `-1000000 <= value <= 1000000`, before the checksum and before the ID set.
- **5. Checksum over the original bytes.** `sum(ID:ACCOUNT:AMOUNT) % 997` must equal `CHECK`, using the field bytes rather than the parsed integer.
- **6. Duplicate ID, then accept.** If the ID was already accepted, ignore the record; otherwise mark the ID as used and add the value to the account balance.
- **7. Output.** `sorted(balances)` prints `ACCOUNT BALANCE` for every account with at least one accepted record, including accounts whose balance is zero.

A few details that make the code match the statement:

- `line.rstrip(b'\r')` only strips a CR from CRLF input; `fullmatch` still rejects any other trailing byte.
- The amount range check runs before the checksum and before the ID set, so out-of-range and bad-checksum records do not consume their IDs.
- `seen.add(tx)` happens only after all validation and the duplicate check.
- `balances[account]` is created on the first accepted transaction, so accounts with a net zero balance remain in the dictionary and are printed.
- `sorted(balances)` sorts the byte keys lexicographically, which for lowercase ASCII names is the required order.

The running time is linear in the total input size: one regex match and one pass over at most 128 bytes per record, plus the final sort of at most N accounts. Memory is O(N) for the accepted ID set and the balance dictionary.

### Running and testing it in an online compiler

The accepted Python source was run in Try It Online (tio.run, Python 3), with the sample input as stdin. The sample has three valid records: Alice receives 125 and 75, Bob loses 50; the output is `alice 200` and `bob -50`:

![Try It Online: the accepted source, the sample input and the output alice 200, bob -50](assets/03-online-compiler-sample.png)

To check the rules that the sample does not cover, a second input with thirteen records was run the same way: a duplicate accepted ID, a lowercase ID, an uppercase account, a leading `+`, an out-of-range amount, a leading zero, a bad checksum, two valid zero-sum transactions for the same account, a zero amount, and a valid record reusing an ID that only appeared on a malformed line. The output is `alice 130`, `carol 0`, `dave 0`:

![Try It Online: the thirteen edge-case records and the output alice 130, carol 0, dave 0](assets/04-online-compiler-edge.png)

The thirteen records, with the outcome of each one, are:

```
 1  TX1|alice|125|2         accepted: alice +125
 2  TX1|bob|999|815         ignored: duplicate accepted ID TX1
 3  tx1|bob|50|809          malformed: lowercase ID
 4  BAD|Alice|10|890        malformed: uppercase account
 5  BAD|alice|+5|921        malformed: leading +
 6  BAD|alice|5|878         accepted: BAD was not consumed by record 5
 7  BIG|alice|1000001|177   rejected: out of range
 8  ZERO|carol|10|65        accepted: carol +10
 9  ZERO|carol|-10|110      ignored: duplicate accepted ID ZERO
10  NEG|carol|-10|8         accepted: carol 0
11  OK|dave|0|734           accepted: dave 0
12  LEAD|dave|01|907        malformed: leading zero
13  CHK|dave|5|800          rejected: bad checksum (true check 799)
```

- Records 2 and 9 are valid duplicates of an accepted ID, so they are ignored completely.
- Records 3, 4, 5 and 12 are malformed (lowercase ID, uppercase account, leading `+`, leading zero), and record 7 is out of range.
- Record 5 is malformed, so it does not consume `BAD`; record 6 is accepted with the same ID.
- Record 11 shows that the single digit `0` is a canonical amount.
- Records 9 and 10 leave Carol at zero, and record 11 leaves Dave at zero; `carol 0` and `dave 0` are still printed.
- Record 13 fails the checksum (the correct check for `CHK:dave:5` is 799).
- Output is `alice 130`, `carol 0`, `dave 0`, in lexicographic order.

### Solver and verification

The source was submitted through the challenge form and accepted. Solver: `solve/bad-ledger/solve.py`. Working notes and the test inputs are in `work/bad-ledger/`.

## Why it worked

- A single anchored regex is the cleanest way to enforce canonical decimal fields: `int()` alone would happily accept `+5`, ` 5`, `05`, `-0` or underscores, none of which are canonical here.
- The checksum is over the original ASCII bytes of `ID:ACCOUNT:AMOUNT`, so it is safest to keep the input as `bytes` and use `sum()` on the concatenation.
- The de-duplication rule is ordered: a record only consumes its ID when it is accepted. Checking `seen` before validation, or adding the ID before the checksum, would wrongly reject a later valid record with the same ID.
- Accounts must be kept once they have an accepted transaction, even if the final balance is zero; using `defaultdict(int)` and printing all keys handles that naturally.
- The constraints are small enough that a direct O(total input) pass with a set and a dictionary is sufficient; the only sort is on the output account names.
- Programming challenges do not need a Kali terminal: an online compiler run with stdin/stdout and a highlighted code walkthrough show the code, the input and the output in one picture.

## Flag

No flag string for this challenge. The source submitted through the challenge form was accepted; the solver is in `solve/bad-ledger/`.
