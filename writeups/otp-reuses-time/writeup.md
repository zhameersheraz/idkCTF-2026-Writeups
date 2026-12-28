# OTP Reuses Time

**Category:** Crypto
**Author or team:** zham (0xZen)
**Tools:** Python 3

## Challenge

> A chat relay trusted local time for one-time pad generation. The logs disagree with the clock just enough to matter.

Crypto, 300 points, 36 solves, author Zemi. Three handouts:

- `access.log`: two boot lines and five `POST /api/chat/N` lines with UTC timestamp, `mono_ms` and `bytes`.
- `ntp_drift.csv`: `offset_ms,cumulative_drift_ms` table, 0 to 6000 ms.
- `messages.enc`: five hex ciphertexts labelled `00:` to `04:`; their lengths are 54, 54, 58, 60, 65, exactly the `bytes=` values in the log.

![the OTP Reuses Time challenge dialog](assets/01-challenge.png)

## What I tried

Read the clocks in the log first and tried hashing the timestamp. The relay seeds Python random once at boot; the drift table gives the seed and the reused pad decrypts all five messages.

## Solution

### Reading the clocks

The log lines give two clocks for each POST: the `Z` timestamp and `mono_ms`. Subtracting them shows a growing gap, and `ntp_drift.csv` says how much the relay's local clock is ahead:

```
offset_ms  cumulative_drift_ms
0          11
750        21
1500       30
...
6000       89
```

Piecewise linear interpolation gives `drift(mono_ms)`, and `log_ms - drift(mono_ms)` is the true UTC time. Subtracting `mono_ms` from that gives the true time at `mono_ms = 0`, and it is the same for all five POSTs:

```
idx  log_ms          mono_ms  drift_ms  true_ms            boot_true_ms
0    1775979199877   1842     34.56     1775979199842.44   1775979198000.44
1    1775979200459   2417     42.23     1775979200416.77   1775979197999.77
2    1775979201069   3019     50.25     1775979201018.75   1775979197999.75
3    1775979201990   3928     62.37     1775979201927.63   1775979197999.63
4    1775979202773   4701     72.41     1775979202700.59   1775979197999.59
```

The mean is `1775979198000` ms = `2026-04-12T07:33:18.000Z`. The boot line also gives `boot_delta_ms=+137`, the offset of the relay's local clock at boot. Adding it gives the local time the relay saw when it started:

```
seed = 1775979198000 + 137 = 1775979198137 ms  (2026-04-12T07:33:18.137Z)
```

![seed recovery: log - drift = true; true - mono = boot; boot + 137 ms = seed](assets/02-clock.png)

### The pad that never wakes twice

The relay seeds Python's `random` once at startup with that local boot time and then reuses the same keystream for every message, taking the next slice each time:

```
rng = random.Random(1775979198137)
pad = bytes(rng.randrange(256) for _ in range(291))
```

The five messages consume 54, 54, 58, 60 and 65 bytes, so their slices start at offsets 0, 54, 108, 166 and 226. XORing the concatenated ciphertexts with the pad and splitting at those lengths gives:

```
msg[00]|from=ops|body=rotate the quarter-hour notebook
msg[01]|from=noc|body=packet captures begin after sync
msg[02]|from=ops|body=the same pad should never wake twice
msg[03]|from=auditor|body=clock drift is evidence, not noise
msg[04]|from=flagbot|body=idk{tim3_b4s3d_crypto_w4s_n3v3r_r4nd0m}
```

![one keystream, five messages: 291 pad bytes consumed in order and reused across POSTs](assets/03-stream.png)

### Why the obvious attempts missed

- Per-message seeds are wrong: the relay does not reseed for each POST. It seeds once at boot and the same stream is consumed sequentially, which is exactly what message 2 says: "the same pad should never wake twice".
- `random.randbytes(n)` and `bytes(random.getrandbits(8) for ...)` are not what the relay used. `randrange(256)` (and `randint(0, 255)`, `choice(range(256))`) call `getrandbits(9)` with rejection because 256 needs 9 bits, so they produce a different stream from `getrandbits(8)`.
- Hashing the timestamp (SHA-256, MD5, SHAKE, counter modes, HMAC), common LCGs, Java/.NET/Go/PHP/glibc PRNGs, RC4, AES-CTR and ChaCha20 with time-derived keys all gave nothing, because none of them is the actual generator.
- The pad is not reused from offset 0 for every message: that would make `c[i] XOR c[j]` plaintext XOR plaintext (printable), which the data contradicts. The reuse is sequential, so the slices have to be laid end to end.

### Solver and verification

The decoded 291-byte plaintext ends with the flag:

![terminal: solver output, seed 1775979198137, reused randrange(256) stream, five messages and flag](assets/04-solver.png)

I wrote `solve/otp-reuses-time/solve.py` to repeat the solve (attached): it parses `access.log` and `ntp_drift.csv`, interpolates the drift, computes the boot true time and adds `boot_delta_ms`, seeds `random.Random(seed)`, generates the 291-byte pad with `randrange(256)`, XORs the concatenated ciphertexts, splits by the `bytes=` lengths, prints the five messages and checks the flag. My working notes are in `notes.md`.

## Why it worked

- Two clocks in one log line plus a drift table are enough to recover the exact local boot time: `log - drift - mono` is constant, and the constant plus `boot_delta_ms` is the seed.
- "One-time pad generation" in a Python relay can be `random.Random(seed)` with `randrange(256)`; the difference between `randrange(256)` and `randbytes()` is easy to miss and breaks every seed search that uses the wrong extraction.
- Reusing a pad sequentially across messages is just a stream cipher with a fixed key. The messages are only safe if the seed is unknown; here the seed is a millisecond timestamp near the logged boot time.
- The plaintext frames themselves hint at the design: "the same pad should never wake twice" and "clock drift is evidence, not noise".

## Flag

```
idk{tim3_b4s3d_crypto_w4s_n3v3r_r4nd0m}
```
