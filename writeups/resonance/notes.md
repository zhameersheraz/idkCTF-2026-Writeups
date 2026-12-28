# Resonance - rev, 400 - working ledger

## 2026-12-27 - intake

- Event: idktheCTF 2026.
- Challenge: **Resonance**, rev, 400 points, 114 solves, author Zemi.
- Description: "A lab has recovered recordings from an acoustic computing apparatus. The notes are sparse and the machine has no conventional instruction stream. Reconstruct the synchronized state transitions from its measurements and recover the flag. You receive lossless multichannel recordings and experimental notes. The full session includes the input schedule. The flag format is idk{...}."
- Handout: `resonance.zip` -> 15 WAV files, `LAB_NOTES.txt`, `README.txt`.
- Player supplied the final update rule, replay result and confirmed flag `idk{zjngb}`.

## LAB_NOTES.txt

- 48 kHz, 16-bit PCM, 8 synchronized channels, common clock.
- One stable block = one machine tick; block 0 follows reset.
- 01: 12 repeated observations after reset, no control.
- 02: reset + 18 quiet clock intervals.
- 03: one control line at level 1 (filenames index the line), 7 intervals.
- 04: two control lines at levels 1 and 2, 7 intervals.
- 05: full run, control line i at tick n gets level `((n*(i+3)+i*i+7*n//3) XOR (n>>1)) mod 4`.
- Archivist: pack each lane as 3 bits, lane 0 least significant; read successive 5-bit groups least-significant first through the 32-mark stencil; the stencil omits I and O; labels are lowercase.

## Signal decoding

- WAV: 8 channels, 48 kHz, 16-bit. Samples per file / 4096: 01 = 12 ticks, 02 = 19, 03_probe_1..8 = 8 each, 04_interference_1..4 = 8 each, 05 = 43.
- Tick waveform is periodic with period 4096 samples: lines at k*48000/4096 = k*11.71875 Hz.
- Per channel c, three sinusoids fit every tick down to sensor noise (rms ~0.0011): carrier f_c, 2nd harmonic 2f_c, sum tone f_c+f_{c+1}.
- Carriers: 311, 487, 683, 907, 1151, 1423, 1699, 1999 Hz (all prime).
- Carrier amplitude = 0.2240 + 0.0175*L, L = 0..7 (8 levels). Pilot amplitudes 0.0525 (2f) and 0.0245 (f+f_next).
- Carrier phase = 5 deg * (2*c + 9*m) - 0.1 deg * c + 0.6 deg * tick, m = 0..7.
- 01 calibration: 12 ticks, every lane L = 0, m = 0.

## Dead ends

- Treated (L, m) as independent 6-bit lanes and tried affine GF(2), Z_8-linear, real-linear and complex-linear models of the tick-to-tick map. All failed.
- Tried the same on packed nibbles L+8s and on the 32-bit state. Still failed.
- Reason: L and m are filtered views of the real state; the filter has carries (multiplication by 2 and 4 mod 8), so the map looks nonlinear in the observed bits.

## Relations and unmixing

- GF(2) rank of the 48 observed bits over all 158 ticks of 02-05 is 32:
  - m_c bit0 = L_{c-1} bit0
  - m_c bit1 = L_{c-1} bit1 XOR L_{c-3} bit0
- Arithmetic form: m_c = L_{c-1} - 2*L_{c-3} + 4*L_{c-5} (mod 8), equivalently L_c = m_{c+1} + 2*m_{c-1} (mod 8). Holds for all 1264 lane readings.
- So the state is 8 values in Z_8 (24 bits). With p = m, the phase is the filtered state:
  - p[l] = x[l] + 4*x[l-3] + 2*x[l-1] (mod 8)
  - inverse: x[l] = p[l] - 2*p[l-1] + 4*p[l-2] + 4*p[l-3] (mod 8)
- Reset state x(t0) = [1, 2, 2, 5, 4, 4, 0, 0].

## Transition rule

- In the x basis the control is diagonal: line l at level u adds u*(1 + x[l-1]) to x[l] each tick.
  At reset, 1 + x[l-1] = [1, 2, 3, 3, 6, 5, 5, 1].
- Update (indices mod 8, u at the source tick):
  x'[l] = 1 + x[l] + x[l+3] + 3*x[l+5] + 2*x[l+7] + x[l]*x[l+3] + x[l+5]*x[l+7] + u[l]*(1 + x[l+7]) (mod 8)
- Control schedule: u[l] = ((n*(l+3) + l*l + 7*n//3) ^ (n>>1)) % 4. `7*n//3` is `(7*n)//3`; using `7*(n//3)` diverges at tick 2.
- Replay checks:
  - 02 startup, 18 ticks, u = 0: matches all 19 measured states.
  - 03 probes, line j at level 1 for 7 intervals: all 8 files match.
  - 04 interference, pairs (line 1@1, 2@2), (2@1, 4@2), (3@1, 6@2), (5@1, 8@2): all 4 files match.
  - 05 session, 42 ticks from x(t0) with the schedule: matches every one of the 43 measured states.
- Final state x(t42) = [7, 2, 4, 0, 3, 6, 4, 0].

## Terminal bank

- Pack 3 bits per lane, lane 0 LSB: 7 + 2*8 + 4*64 + 0*512 + 3*4096 + 6*32768 + 4*262144 + 0*2097152 = 1257751 = 0x133117.
- 5-bit groups LSB first: [23, 8, 12, 6, 1].
- Stencil order is not given; three plausible 32-character orders:
  - 2-9 then letters (no i,o): rae83
  - 0-7 then letters (no i,o): rae61
  - letters (no i,o) then 2-9: zjngb  <- readable label
- Stencil `abcdefghjklmnpqrstuvwxyz23456789` gives label `zjngb`.

## Flag

- `idk{zjngb}`

## Status

- [x] all 15 WAVs decoded, model verified against every capture
- [x] solver, notes, write-up, evidence images
