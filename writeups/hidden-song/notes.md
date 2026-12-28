# Hidden Song - crypto, 400 - working ledger

## 2026-12-26 - intake

- Event: idktheCTF 2026.
- Challenge: **Hidden Song**, category `crypto`, 400 points, author `Qu1ck5h0t`, 110 solves.
- Description: an MP3 recovered from the Island, song unknown; a cryptographic clue was left by whoever scrambled it. Recover the song and the key.
- Format: `idk{song_name_message}`, example `idk{never_gonna_give_you_up_1337qu1ck}`, flag all lowercase.
- Handout: `enc.py`, `enc.wav`.

## Code review (enc.py)

- `SEED = secrets.randbits(256)`, `rng = random.Random(SEED)` (Python MT19937).
- `original.wav` is padded with 4 frames of 4096 zeros at the start, then data, then zeros to a multiple of 4096.
- Each 4096-sample frame is FFT'd; bins 1..2047 get additive complex noise `1000 * (k[0::2] + 1j*k[1::2])`, where `k` is 4094 calls to `rng.getrandbits(8)` mapped from `[0,255]` to `[-1,1)`.
- `enc.wav` is 570 frames, 44100 Hz mono float32, 52.94 s. First 4 frames are pure noise, last frame ends at 52.57 s with no trailing padding.

## Extracting the noise

- FFT frame 0 (pure noise): `real(X[1:-1])/1000` and `imag(X[1:-1])/1000` recover the first 4094 `getrandbits(8)` values exactly (float32 rounding error ~2e-7, far from the 1/128 quantisation boundaries).
- Draw order is interleaved: real[0], imag[0], real[1], imag[1], ... because `k[0::2]` is the real part and `k[1::2]` the imaginary part. (My first extraction used all reals then all imags and failed the MT consistency check at byte 2493; interleaving fixed it.)
- `getrandbits(8)` in CPython returns the top 8 bits of a 32-bit MT output word (one full word consumed per call).

## Recovering the MT state from top bytes

- Each output bit is linear over GF(2) in the 624-word MT state. Represent each state bit as a Python int mask and propagate through twist/temper.
- Four blocks (4 * 624 = 2496 known bytes) give rank 19945 over the 19968 state bits, nullity 23. The 23 free bits are bits 0..21 and 26 of state word 0.
- The particular solution with free bits 0 reproduces the known bytes; the nullspace vectors only change pre-twist state words P[0], P[1], P[227], P[228].
- Python's `init_by_array` repeats 8 key words every 8 steps. Comparing key words derived at steps 227 and 228 with their next occurrences (steps 235 and 236) gives two 32-bit equations on the 23 nullspace bits. Vectorised over all 2^23 candidates, this leaves a unique survivor: (hi=1852, lo=1934).
- Untwist the candidate state and invert `init_by_array` (steps 4..623 derive the 8 key words; consistency across repeats recovers the seed).
- Recovered seed: `4d6e979f51b140c106631a66f0b746387dcd85219d3e09516d47cb932bdb2322`
  (key words: 2bdb2322, 6d47cb93, 9d3e0951, 7dcd8521, f0b74638, 06631a66, 51b140c1, 4d6e979f).
- Verified the seed reproduces all 16376 noise bytes from the first four silent frames.

## Recovering the song

- Regenerated the full noise stream from the seed, subtracted it from each frame's FFT bins 1..2047, and inverse-FFT'd. Saved `recovered.wav` (float32) and `recovered_pcm16.wav`.
- Recovered audio stats: min -7.215, max 4.726, RMS 0.345; first silent frames are back near 1e-6 RMS.
- AudioTranscribe returned an HTTP 500 backend error. faster-whisper (small) transcribed the lyrics: "I just want to run, hide it away / Run because you're chasing me down / ...".
- Shazam (shazamio) recognized the recovered track: **I Just Wanna Run (EP Version)** by **The Downtown Fiction**, album The Double E.P., 2010.
- A faint voice over the recovered music speaks 22 characters: `2 0 0 7 1 0 I S L A N D M A N R E M A I N S` -> `200710islandmanremains`. This was checked by ear / speech recognition on the denoised audio; the six digits were clear, the letters were the uncertain part.
- Normalised song name for the flag: `i_just_wanna_run` (drop the "(EP Version)" suffix, lowercase, underscores).

## Flag

- Correct flag: `idk{i_just_wanna_run_200710islandmanremains}`
- The seed hex (`4d6e...2322`) is the cryptographic key, not the flag message. My first attempt using the seed hex was rejected by the platform.

## Status

- [x] seed recovered and verified against all silent-frame noise
- [x] audio recovered and song identified with Shazam
- [ ] player submission confirmed
