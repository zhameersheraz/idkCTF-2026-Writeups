# OTP Reuses Time - crypto, 300 - working ledger

## 2026-12-27 - intake

- Event: idktheCTF 2026.
- Challenge: **OTP Reuses Time**, crypto, 300 points, 36 solves, author Zemi.
- Handouts: `access.log` (605 bytes), `ntp_drift.csv` (98 bytes), `messages.enc` (602 bytes, 5 hex lines).
- Description: "A chat relay trusted local time for one-time pad generation. The logs disagree with the clock just enough to matter."
- Flag recovered locally: `idk{tim3_b4s3d_crypto_w4s_n3v3r_r4nd0m}`.

## Logs and drift

- access.log boot lines: `worker online pid=4112 boot_probe=steady` at 07:33:17.111Z; `perf counter sync boot_delta_ms=+137 source=tsc` at 07:33:17.400Z.
- POSTs (UTC, mono_ms, bytes): 19.877/1842/54, 20.459/2417/54, 21.069/3019/58, 21.990/3928/60, 22.773/4701/65.
- ntp_drift.csv: 0->11, 750->21, 1500->30, 2250->40, 3000->50, 3750->60, 4500->70, 5250->79, 6000->89.
- log_ms - drift(mono_ms) - mono_ms = boot true time, constant 1775979198000.44 .. 17999.59 -> mean 1775979198000 = 2026-04-12T07:33:18.000Z.
- Local boot time = boot true + boot_delta 137 = 1775979198137 = 2026-04-12T07:33:18.137Z.

## Pad generator

- Python `random.Random(1775979198137)` seeded once at boot, keystream `bytes(rng.randrange(256) for _ in range(291))`, reused sequentially across all 5 messages.
- Slices: msg0 54 (off 0), msg1 54 (off 54), msg2 58 (off 108), msg3 60 (off 166), msg4 65 (off 226).
- `randrange(256)` / `randint(0,255)` / `choice(range(256))` all use getrandbits(9)+rejection; they are NOT `randbytes()` or `getrandbits(8)` (that was the earlier miss).
- Plaintexts:
  - `msg[00]|from=ops|body=rotate the quarter-hour notebook`
  - `msg[01]|from=noc|body=packet captures begin after sync`
  - `msg[02]|from=ops|body=the same pad should never wake twice`
  - `msg[03]|from=auditor|body=clock drift is evidence, not noise`
  - `msg[04]|from=flagbot|body=idk{tim3_b4s3d_crypto_w4s_n3v3r_r4nd0m}`

## Failed attempts before the solution

- Per-message seed searches around log/true/mono (+-2000 ms) with Python random randbytes/getrandbits8/randrange (log/true partly), hashes (md5/sha1/sha256/sha512, str/int bytes, chains, SHAKE/SHA3/BLAKE, counter/HMAC modes), RC4, AES-CTR/ChaCha20 with time-derived keys, Java/.NET/MSVC/glibc/Go/PHP/numpy/xorshift/splitmix/PCG/Alea, common LCGs, timestamp strings (ISO/ctime/hex/oct/bin), float seconds and microsecond variants, timezone shifts, pid/boot-delta combos, small seeds 0..20000: no hits.
- Reason: the generator is Python `random.Random(seed).randrange(256)` seeded once at boot (1775979198137), reused as one continuous stream; all per-message or randbytes/getrandbits(8) variants were wrong.
- Same-pad-from-offset-0 and shifted XOR reuse checks were negative; the reuse is sequential, not parallel.

## Artifacts

- `solve/otp-reuses-time/solve.py`: parses log + drift, derives seed, regenerates the 291-byte stream, decrypts and splits messages, prints flag and checks. Copies of the three handouts next to it.
- `work/otp-reuses-time/scr/make_figs.py`: draws `02-clock.png` and `03-stream.png`.
- `work/otp-reuses-time/out/`: `solve_run.txt`, `run.log`, `solver_raw.png`.
- `writeups/otp-reuses-time/assets/`: `01-challenge.png`, `02-clock.png`, `03-stream.png`, `04-solver.png`, `raw/`.

## Status

- [x] clock model and seed derived (1775979198137)
- [x] keystream regenerated, all 5 messages decoded, flag verified
- [x] write-up, notes, solver, figures
