# Huh? Huh! - misc/forensics, 100 - working ledger

## 2026-12-27 - intake

- Event: idktheCTF 2026.
- Challenge: **Huh? Huh!**, misc/forensics, 100 points, author `Multiflora_Rose`, 115 solves.
- Description: `'Huh? Huh!'`. Handout: `Hrmm.mp3` (1,201,999 bytes).
- The player had already submitted the flag and supplied it for the write-up: `idk{minecraft_is_the_most_fun_game}` (35 characters). The job here was to work out the intended path and show that the audio really encodes that flag.

## File facts

- `ffprobe`: MP3, 44.1 kHz stereo, 192 kb/s, 50.016 s, 1917 frames, all normal CBR frames (626/627 bytes, standard padding).
- ID3v2.3: `TIT2` = "Overworld Echoes", `TXXX:comment` = "35 Minecraft mob sounds; 0.1 seconds of silence between characters", `TSSE` = Lavf60.16.100.
- Decoded L and R channels are bit-identical (`corr = 1.0`, `maxdiff = 0`), so no stereo channel carries a separate message.
- The 34 silence gaps are digital zero (every sample 0 in the middle of a gap), not low-level data.
- So the only information is the sequence of 35 sound clips itself.

## Segmenting the audio

- First cut with a 60 ms gap rule on the 5 ms RMS envelope gave 38 "segments": some clips have quiet tails or quiet internal parts, so coarser thresholds over-split them (>=30 ms runs: RMS<1e-3 gives 41 gaps, RMS<1e-4 gives 41, RMS<3e-5 gives 37, RMS<1e-5 gives exactly 34).
- At threshold 1e-5 (RMS in 1 ms windows, >= 30 ms run) there are exactly 34 silent runs, i.e. 35 clips, which matches the metadata.
- After matching, the clip boundaries sit about 0.10 s apart (e.g. cow/say1 ends 0.880, bee/loop1 starts 0.984; husk/convert1 ends 28.319, cow/step1 starts 28.422). The extra length seen in a few gaps is the clips' own quiet tails, not extra silence.
- Clip lengths range from 0.16 s (dolphin) to 5.94 s (bee loop).

## Identifying the 35 sounds

- Downloaded the Minecraft 26.4.1 asset index (id 36) from Mojang: 5404 objects, 5231 sound files (2269 under `mob/`, 2869 other non-music/non-record sounds, 93 music/records); fetched and decoded everything with ffmpeg.
- Normalized waveform cross-correlation of each segment against the library: 32 segments match a mob sound with score 0.997-1.000 (exact source files, only mp3 re-encoding loss).
- The remaining three segments (positions 13, 18, 25) had no match anywhere under `mob/`. A full-library search found them in `random/`: `random/explode1` (1.0000), `random/eat1` (0.9998), `random/fizz` (0.9928), i.e. the generic entity events `entity.generic.explode`, `entity.generic.eat`, `entity.generic.burn` ("Something explodes / eats / burns").
- Result: 35 clips from 18 mobs + the generic entity source = 19 distinct sound sources:
  cow x3, husk x5, blaze x3, drowned x3, generic x3, ender_dragon x2, frog x2, allay x2, camel x2, and ten single-use sources (bee, dolphin, illusioner, bat, fox, chicken, enderman, ghast, cat, iron_golem).

## Dead ends on the mapping

- First guess was a mob-initial acrostic. The initials in audio order are `cbdidcebbfacghcfhgcbhdefghcgehcadbi`, which is not text; it also cannot be a fixed letter substitution because the same initial `b` covers bat, bee and blaze, which stand for different flag characters.
- The subtitle first letters ("Cow moos", "Bee buzzes", ...) give another meaningless string; the sound file initials and the event names do the same.
- No pitch/volume encoding: every clip matches the original file at gain 0.6859 (one global mp3 gain) and correlation ~1.0.

## The cryptogram

- Repeated sound sources line up with repeated characters of the flag:
  cow at 1, 6, 15 -> `i`; husk at 14, 17, 21, 26, 30 -> `_`; blaze at 8, 20, 34 -> `e`; drowned at 5, 22, 33 -> `m`; generic at 13, 18, 25 -> `t`; ender_dragon at 7, 29 -> `n`; frog at 16, 24 -> `s`; allay at 11, 32 -> `a`; camel at 12, 27 -> `f`.
- So each distinct source is one plaintext character: a monoalphabetic substitution with 19 symbols.
- Pattern (first-appearance symbols):
  `A B C D E A F G H I J K L M A N M L O G M E P N L M K Q F M R J E G S`
- With the known `idk{` prefix: cow=i, bee=d, dolphin=k, illusioner = `{`.
- Position 5-13 is a 9-letter word with all distinct letters (E A F G H I J K L), followed by 14-17 = M A N M = `_is_` (since 14 = 17 and 15 = i). "minecraft" fits the 9 distinct letters and the Minecraft theme; then `_is_the_most_fun_game}` falls out:
  - 14-17 `_is_`, 18-20 `the` (L=t, O=h, G=e), 21-25 `_most` (E=m, P=o), 26-30 `_fun_` (K=f, Q=u), 31-34 `game` (R=g), 35 `}`.
- Full key: cow=i, bee=d, dolphin=k, illusioner = `{`, drowned=m, ender_dragon=n, blaze=e, bat=c, fox=r, allay=a, camel=f, generic=t, husk=`_`, frog=s, chicken=h, enderman=o, ghast=u, cat=g, iron_golem=`}`.

## Author's table

- The 19 distinct sources in alphabetical order (allay, bat, bee, blaze, camel, cat, chicken, cow, dolphin, drowned, ender_dragon, enderman, fox, frog, generic, ghast, husk, illusioner, iron_golem) are paired one-to-one with the 19 distinct flag characters in `a-z _ { }` order (a, c, d, e, f, g, h, i, k, m, n, o, r, s, t, u, _, {, }).
- 19/19 agree. That is how the author built the substitution table; it also confirms the cryptogram solution independently, though the cryptogram is solvable without it.

## Flag

- `idk{minecraft_is_the_most_fun_game}`
- Matches the flag the player submitted. Verified independently by solve/huh-huh/solve.py.

## Status

- [x] 35 clips segmented at the 0.1 s silent gaps
- [x] all 35 clips identified against the Minecraft 26.4.1 sound assets
- [x] substitution solved as a cryptogram; sorted-zip table confirmed 19/19
- [x] solver written and run: solve/huh-huh/solve.py
- [x] write-up, figures, README and challenges.json updated
- [x] player submission confirmed (flag supplied by the player)
