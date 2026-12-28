# Bad Ledger - working notes

## Handout

- No files. Browser-based programming challenge (source editor + Submit button).
- Category: programming. 100 points, 71 solves, author Zemi.
- There is no flag string: the submitted source is judged against the hidden tests.

## Statement (rules)

- Input: N (1..100000), then N lines of `ID|ACCOUNT|AMOUNT|CHECK`, each line at most 128 bytes.
- ID: `[A-Z0-9]{1,12}`.
- ACCOUNT: `[a-z][a-z0-9_]{0,15}`.
- AMOUNT: canonical signed decimal, `0` or `-?[1-9][0-9]*`; no leading `+`, no leading zeroes except `0`; range -1000000..1000000 inclusive.
- CHECK: canonical non-negative decimal, `0|[1-9][0-9]*`.
- CHECK = sum of ASCII byte values in `ID:ACCOUNT:AMOUNT` modulo 997.
- Malformed records ignored. An ID becomes used only when its record is accepted; later valid records with the same accepted ID are ignored.
- Output: for every account with at least one accepted transaction, `ACCOUNT BALANCE`, accounts sorted ascending lexicographically, zero balances printed, nothing if no records accepted.

## Implementation notes

- Read `sys.stdin.buffer` to keep bytes; regex is a bytes pattern.
- `PATTERN.fullmatch(line.rstrip(b'\r'))` handles CRLF and rejects trailing junk.
- Check order: regex -> range -> checksum -> duplicate ID -> accept and add to `seen`.
- Checksum over original bytes: `sum(tx + b':' + account + b':' + amount) % 997 == int(check)`.
- `balances` keeps every account seen on an accepted record, including net-zero balances.
- Sort byte keys and decode for printing.

## Tests

Sample (`work/bad-ledger/out/sample.in`):

```
3
TX1|alice|125|2
TX2|bob|-50|791
TX3|alice|75|957
```

Output: `alice 200`, `bob -50`.

Edge input (`work/bad-ledger/out/edge.in`, 13 records):

```
13
TX1|alice|125|2
TX1|bob|999|815
tx1|bob|50|809
BAD|Alice|10|890
BAD|alice|+5|921
BAD|alice|5|878
BIG|alice|1000001|177
ZERO|carol|10|65
ZERO|carol|-10|110
NEG|carol|-10|8
OK|dave|0|734
LEAD|dave|01|907
CHK|dave|5|800
```

Output: `alice 130`, `carol 0`, `dave 0`.

- TX1 duplicate valid record ignored.
- lowercase ID, uppercase account, leading `+`, out-of-range amount, leading zero are malformed.
- BAD is not consumed by the malformed `+5` record, so the following `BAD|alice|5` is accepted.
- ZERO duplicate ignored; NEG brings Carol to 0, still printed.
- OK shows amount `0` is canonical.
- CHK fails checksum (true check for `CHK:dave:5` is 799, record has 800).

## Result

Accepted source submission. No flag string.

## Presentation (programming category: online compiler + code walkthrough, no Kali)

- Code walkthrough `02-code.png` rendered by `work/bad-ledger/scr/make_code_fig.py` (shared `work/code_figs_py.py`):
  solve.py lines 6-31 with 7 highlighted blocks (regex, reading, regex check, range, checksum, duplicate ID, output).
- Online compiler runs in Try It Online (tio.run, Python 3): `work/bad-ledger/out/tio_sample.png` (sample -> alice 200,
  bob -50) and `tio_edge.png` (13 edge records -> alice 130, carol 0, dave 0), captured with
  `work/string-surgery/scr/tio_capture.mjs` and annotated with `work/annotate_tio.py`.
- The earlier Kali terminal renders (02-sample.png, 03-edge.png) were removed.

## Files

- `solve/bad-ledger/solve.py`: accepted solution.
- `work/bad-ledger/out/sample.in`, `sample.log`, `edge.in`, `edge.log`, `tio_sample.png/.json`, `tio_edge.png/.json`.
- `work/bad-ledger/scr/make_dialog.py`, `make_code_fig.py`.
- `writeups/bad-ledger/Bad-Ledger.md`, `notes.md`, `assets/{01-challenge,02-code,03-online-compiler-sample,04-online-compiler-edge}.png`, `assets/raw/{01-dialog,03-tio-sample-raw,04-tio-edge-raw}.{png,json}`.
