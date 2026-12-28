# Resonance

**Category:** Rev
**Author or team:** zham (0xZen)
**Tools:** Python 3, NumPy

## Challenge

> A lab has recovered recordings from an acoustic computing apparatus. The notes are sparse and the machine has no conventional instruction stream. Reconstruct the synchronized state transitions from its measurements and recover the flag.
>
> You receive lossless multichannel recordings and experimental notes. The full session includes the input schedule. The flag format is `idk{...}`.

Rev, 400 points, 114 solves, author Zemi. The handout is `resonance.zip`: 15 WAV files plus `README.txt` and `LAB_NOTES.txt`.

![the Resonance challenge dialog](assets/01-challenge.png)

The notebook extract is short and gives the whole experimental setup:

- all captures are 48 kHz, 16-bit PCM, eight synchronized channels on a common clock;
- one stable block is one machine tick, block 0 follows reset;
- `01_calibration.wav` is twelve repeated observations after reset with no control;
- `02_startup.wav` is reset followed by eighteen quiet clock intervals;
- `03_probe_1..8.wav` hold one control line at level 1 for seven intervals, the filename indexes the line;
- `04_interference_1..4.wav` hold two control lines at levels 1 and 2 for seven intervals;
- `05_session.wav` is the full run, where control line `i` at tick `n` gets level `((n*(i+3)+i*i+7*n//3) XOR (n>>1)) mod 4`.

The last paragraph of the notes describes how the archivist reads the terminal bank: pack each lane as three bits, lane 0 least significant, then read successive five-bit groups least-significant first through a 32-mark stencil that omits I and O.

## What I tried

Read the WAVs and measured amplitude and phase. The phase is Z_8 arithmetic; replaying the 43 session ticks gives the terminal bank and the stencil.

## Solution

### Reading the recordings

Every WAV has 8 channels at 48 kHz and 16 bits. Dividing the sample counts by 4096 gives whole ticks: 12 for `01`, 19 for `02`, 8 for each probe and interference file, and 43 for `05`. A tick is therefore 4096 samples, about 85.33 ms.

The 4096-sample tick is the period of the waveform: the spectrum of a capture has energy only at multiples of 48000/4096 = 11.71875 Hz. In each channel three tones fit a tick down to the sensor noise (rms about 0.0011): the carrier `f_c`, its second harmonic `2*f_c`, and the sum tone `f_c + f_{c+1}`. The carriers are the primes 311, 487, 683, 907, 1151, 1423, 1699 and 1999 Hz, so no two of those tones collide.

A least-squares fit of those three tones gives two clean grids:

- carrier amplitude `0.2240 + 0.0175 * L` with `L` in 0..7 (eight levels);
- carrier phase `5 deg * (2*c + 9*m) - 0.1 deg * c + 0.6 deg * tick` with `m` in 0..7, i.e. a 72-step phase `q = 2*c + 9*m` with a small per-channel trim and a 0.6 degree drift per tick.

So every tick is eight lanes, each carrying a 3-bit amplitude level `L` and a 3-bit phase step `m`. The calibration capture confirms the encoding: all twelve ticks read `L = 0` and `m = 0` on every lane. The terminal capture below shows the format, the carrier list, the tone fit on channel 0 of the calibration tick, and the first decoded states.

![terminal: WAV format, carriers, grids and the first decoded states](assets/02-decode.png)

### Amplitude and phase are two views of one 24-bit state

The 16 values per tick are not independent. Over the 158 ticks of `02` to `05` the 48 observed bits only span a 32-dimensional space over GF(2), and the 16 relations are the same on every lane `c`:

```
m_c bit0 = L_{c-1} bit0
m_c bit1 = L_{c-1} bit1 XOR L_{c-3} bit0
```

Putting the bits back together as arithmetic mod 8 gives the clean form

```
m_c = L_{c-1} - 2*L_{c-3} + 4*L_{c-5}   (mod 8)
```

which is the same as `L_c = m_{c+1} + 2*m_{c-1} (mod 8)` because `(1 - 2x + 4x^2)(1 + 2x) = 1 + 8x^3 = 1 (mod 8)` for `x` a two-lane shift. Both forms hold for all 1264 lane readings of `02` to `05`, and trivially for the all-zero calibration ticks.

So the machine state is eight values in Z_8, 24 bits in total. The measured phase is a filtered view of the unmixed lanes `x`:

```
p[l] = x[l] + 4*x[l-3] + 2*x[l-1]   (mod 8)          (p = m)
x[l] = p[l] - 2*p[l-1] + 4*p[l-2] + 4*p[l-3]   (mod 8)
```

Unmixing the reset tick gives `x = [1, 2, 2, 5, 4, 4, 0, 0]`.

This filter is why the first attempts stalled. Treating `(L, m)` as eight independent 6-bit lanes and fitting affine GF(2) maps, Z_8-linear maps, real-linear maps or complex-linear maps of the tick-to-tick transition all failed; so did the same fits on packed nibbles. The filter multiplies by 2 and 4 mod 8, so its carries look nonlinear in the observed bits. The GF(2) rank of 32 was the first relation that survived, and unmixing removed the problem.

### The transition rule

In the `x` basis the control is diagonal and multiplicative. Holding line `l` at level 1 changes `x[l]` by `1 + x[l-1]` each tick. At the reset state those gains are `[1, 2, 3, 3, 6, 5, 5, 1]`, which is exactly what the eight probe files show at tick 1. The interference files fix the pairs of lines and the level scaling: line 1 at level 1 with line 2 at level 2, line 2 with line 4, line 3 with line 6, and line 5 with line 8.

The reconstructed tick rule is, with all indices modulo 8 and `u` the control level at the source tick:

```
x'[l] = 1 + x[l] + x[l+3] + 3*x[l+5] + 2*x[l+7]
        + x[l]*x[l+3] + x[l+5]*x[l+7] + u[l]*(1 + x[l+7])   (mod 8)
```

The input schedule from the notes is `u[l] = ((n*(l+3) + l*l + 7*n//3) XOR (n>>1)) mod 4`. One precedence detail matters: `7*n//3` is `(7*n)//3`, not `7*(n//3)`. With the wrong reading the replay diverges at tick 2; with `(7*n)//3` it matches every capture.

The replay checks are complete:

- `02_startup.wav`, 18 ticks with `u = 0`: all 19 measured states match;
- the eight probe files, line `j` at level 1 for seven intervals: all match;
- the four interference files, the line pairs above at levels 1 and 2: all match;
- `05_session.wav`, 42 ticks from `x(t0) = [1, 2, 2, 5, 4, 4, 0, 0]` with the schedule: all 43 measured states match, ending at `x(t42) = [7, 2, 4, 0, 3, 6, 4, 0]`.

The terminal capture below is the solver output: decode, relation check, all replay checks, the final state and the label.

![terminal: solver output with all replay checks and the decoded label](assets/03-solver.png)

### Terminal bank and the stencil

Pack the final lanes as three bits each with lane 0 least significant:

```
7 + 2*8 + 4*64 + 0*512 + 3*4096 + 6*32768 + 4*262144 + 0*2097152 = 1257751 = 0x133117
```

Reading successive 5-bit groups least-significant first gives `[23, 8, 12, 6, 1]`.

The notes only say the 32-mark stencil omits I and O; they do not give the order of the marks. Three plausible 32-character orders fit that description:

| stencil | decoding |
|---|---|
| `23456789abcdefghjklmnpqrstuvwxyz` | `rae83` |
| `01234567abcdefghjklmnpqrstuvwxyz` | `rae61` |
| `abcdefghjklmnpqrstuvwxyz23456789` | `zjngb` |

Only the third order, letters a-z without i and o followed by digits 2-9, gives a readable label: `zjngb`.

### Solver and verification

The archivist label of the terminal bank is `zjngb`, so the flag is:

I wrote `solve/resonance/solve.py` to repeat the solve (attached): it reads the 15 WAVs, fits the three tones per tick, decodes `(L, m)`, checks the lane relation, unmixes the phase to the lanes `x`, replays the startup, probe, interference and session captures, and prints the terminal label. My working notes are in `notes.md`.

## Why it worked

- The recording is a modem, not a tape: 4096-sample ticks, prime carriers, and two pilot tones (the second harmonic and the sum of neighboring carriers) phase-locked to the carriers. Amplitude and phase are quantized to eight levels each.
- The 48 observed bits only span 32 bits. The phase is a linear filter of the state with carries (coefficients 1, 2, 4 mod 8), which is why GF(2), Z_8 and real linear fits on `(L, m)` fail until the state is unmixed.
- The control term is multiplicative, `u[l] * (1 + x[l+7])`, and the gains measured at reset are just `1 + x[l-1]` of the reset state.
- Operator precedence in the schedule formula matters: `7*n//3` is `(7*n)//3`; reading it as `7*(n//3)` breaks the replay at tick 2.
- The stencil order is the last ambiguity: three candidate orders give `rae83`, `rae61` and `zjngb`; only the third reads as a flag body.

## Flag

```
idk{zjngb}
```
