# Hidden Song

**Category:** Crypto
**Author or team:** zham (0xZen)
**Tools:** Python 3, NumPy, Shazam

## Challenge

> The Institute needs your help! We recovered an MP3 from the Island but we can't tell what the song is. We recovered a cryptographic clue left by the guy who scrambled it though. Recover the song and the key left by the guy who made it!
>
> Format: idk{song_name_message} e.g. idk{never_gonna_give_you_up_1337qu1ck} (flag is all lowercase)

The handout has `enc.py` and `enc.wav`. `enc.wav` is 570 frames of 4096 samples, mono, 44100 Hz, 32-bit float, about 52.9 seconds long.

Crypto, 400 points, 110 solves.

![the Hidden Song challenge dialog](assets/01-challenge.png)

## What I tried

Looked at the silent frames first. They leak MT19937 output, so I recovered the state, subtracted the noise and identified the song; the spoken message gives the flag.

## Solution

### Reading enc.py

`enc.py` pads `original.wav` with four frames of 4096 zeros at the start, then takes each 4096-sample frame through an FFT:

```python
rng = random.Random(SEED)
...
X = np.fft.rfft(frame)
k = np.array([(rng.getrandbits(8) - 128) / 128.0 for _ in range(2 * (4096 // 2 - 1))])
X[1:-1] += 1000 * (k[0::2] + 1j * k[1::2])
out[i] = np.fft.irfft(X, n=4096)
```

The noise is additive in the frequency domain: bins 1 through 2047 get a complex perturbation of amplitude 1000, while DC and Nyquist are untouched. The perturbation comes from Python's `random.Random(SEED)`, which is Mersenne Twister, not a cryptographic generator.

The four leading frames of zeros are the leak. Their original signal is zero, so their FFT is exactly the noise, and `SEED = secrets.randbits(256)` is the key we need to recover.

### Extracting the noise

For frame 0, `real(X[1:-1]) / 1000` and `imag(X[1:-1]) / 1000` are the exact `k` values. Mapping them back with `round(k * 128 + 128)` recovers the `getrandbits(8)` bytes; the float32 rounding error is about `2e-7`, far from the 1/128 quantisation boundaries.

One detail matters: `k[0::2]` is the real part and `k[1::2]` is the imaginary part, so the RNG draws are interleaved as `real[0], imag[0], real[1], imag[1], ...`. My first attempt concatenated all real parts and then all imaginary parts. The MT consistency check passed for 2493 bytes and then failed at byte 2493, which pointed at the ordering. Interleaving the two halves made the stream consistent with Mersenne Twister.

In CPython, `getrandbits(8)` returns the top 8 bits of one 32-bit MT output word, so each byte gives 8 linear equations over GF(2) in the 624-word state.

### Recovering the MT state and the seed

I represented every state bit as a Python integer mask and propagated the masks through the MT twist and tempering steps. Four blocks of 624 known bytes (2496 bytes total) give a linear system of rank 19945 over the 19968 state bits, leaving a 23-dimensional nullspace.

The particular solution with free variables set to zero reproduces the known noise. The 23 nullspace vectors turn out to affect only words `P[0]`, `P[1]`, `P[227]` and `P[228]` of the pre-twist seeded state `P`.

Python's `init_by_array` mixes the same eight 32-bit key words every eight steps. For a valid seeded state, the key word derived at step `s` must equal the one derived at step `s + 8`. Checking this at steps 227 and 228 gives two 32-bit equations on the 23 nullspace bits. Vectorised over all `2^23` candidates, those two equations leave exactly one survivor: `(hi=1852, lo=1934)`.

Untwisting that state and inverting `init_by_array` (derive the eight key words from steps 4 through 623, then require consistency at every repeat) gives:

```
SEED = 4d6e979f51b140c106631a66f0b746387dcd85219d3e09516d47cb932bdb2322
```

The seed reproduces all 16376 noise bytes from the first four silent frames, so the RNG state is fully cloned.

### Recovering the song

With the seed, I regenerated the full noise stream, subtracted it from bins 1 through 2047 of every frame, and inverse-FFT'd each frame back to audio. The first silent frames return to RMS around `1e-6`, and the rest of the file becomes a normal song.

![before and after noise subtraction: enc.wav versus recovered.wav](assets/02-before-after.png)

The recovered audio has RMS about 0.345 and peaks around -7.2 to 4.7. faster-whisper transcribed the opening lyrics as "I just want to run, hide it away / Run because you're chasing me down / ...", and Shazam identified the track:

![terminal: Shazam identifies the recovered track](assets/03-shazam.png)

Title: **I Just Wanna Run (EP Version)**. Artist: **The Downtown Fiction**. Album: The Double E.P. (2010).

There is also a faint voice over the recovered music. Listening to the denoised audio, and checking with speech recognition, it speaks 22 characters:

```
2 0 0 7 1 0 I S L A N D M A N R E M A I N S
```

So the flag message is `200710islandmanremains`, not the seed hex. The six digits were the clearest part; the letters were checked by ear, especially the `M` in `MAN`, which can sound like `N`. For the song name I used `i_just_wanna_run`, dropping the Shazam title's "(EP Version)" suffix and using lowercase with underscores, matching the example format.

### Solver and verification

![terminal: recovered MT seed, silent-frame verification, and flag](assets/04-solve.png)

I wrote `solve/hidden-song/solve.py` to repeat the solve (attached): it extracts the interleaved noise bytes from the four silent frames, builds the GF(2) MT equations, filters the 23-bit nullspace with the key-consistency checks at steps 227 and 228, inverts Python's seeding to recover the 256-bit seed, subtracts the regenerated noise from `enc.wav`, and writes `recovered.wav` plus `recovered_pcm16.wav`. The song name and spoken message are constants in the solver after identification and listening. My working notes are in `notes.md`.

## Why it worked

- Python's `random.Random` is Mersenne Twister, so its outputs are linear over GF(2). Top-byte outputs still give enough equations to recover the observable part of the state.
- The four frames of silence at the start are a deliberate leak: they expose the noise without any song signal mixed in.
- The draw order of `k[0::2]` and `k[1::2]` is interleaved, not two separate halves. The consistency check failing at byte 2493 was the clue that the ordering was wrong.
- The state array has redundant bits, so the equation rank stops at 19945 rather than 19968. The nullspace still had to be resolved with the seeding constraints, which is what made the seed unique.
- The "key left by the guy who made it" is the 256-bit `SEED`, but the flag message is the faint spoken voice in the recovered track: `200710islandmanremains`.
- The seed is what lets you remove the noise and hear the message; it is not the message itself. My first flag attempt used the seed hex and was rejected.

## Flag

```
idk{i_just_wanna_run_200710islandmanremains}
```
