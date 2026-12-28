# Huh? Huh!

**Category:** Forensics
**Author or team:** zham (0xZen)
**Tools:** Python 3, ffmpeg

## Challenge

> 'Huh? Huh!'

The handout is a single MP3, `Hrmm.mp3`. Misc/Forensics, 100 points, 115 solves, author Multiflora_Rose.

The file tags already describe the construction:

```
title   : Overworld Echoes
comment : 35 Minecraft mob sounds; 0.1 seconds of silence between characters
```

35 characters in the flag, 35 sounds, one sound per character.

![the Huh? Huh! challenge dialog](assets/01-challenge.png)

## What I tried

Checked the clips for a hidden payload first and found none. The 35 clips are Minecraft sounds; identifying them gives a substitution cryptogram.

## Solution

### First look: no hidden payload

Before treating the audio as a code, I checked for a stego layer:

- `ffprobe`: 1,201,999 bytes, MP3 44.1 kHz stereo, 192 kb/s, 50.016 s, 1917 frames, all normal CBR frames (626/627 bytes with the usual padding bit).
- The ID3v2 tag holds only `TIT2` ("Overworld Echoes"), the `TXXX` comment above and `TSSE` (Lavf60.16.100). No picture, no lyrics, no private frame.
- Decoded left and right channels are bit-identical (`corr = 1.0`, `maxdiff = 0`), so nothing is panned into one channel.
- The silence gaps are digital zero, every sample 0, not low-level data.

So the message really is the sequence of sounds itself.

### Cutting the 35 clips

I decoded the MP3 to mono 44.1 kHz PCM with ffmpeg and cut it at silent runs (RMS below a threshold in 1 ms windows).

The first attempt used a 60 ms gap rule on the 5 ms RMS envelope and produced 38 "segments". Some clips have quiet attacks or tails, so a coarse threshold either splits one clip or merges two. Sweeping the threshold made the right value obvious:

```
silent runs >=30 ms at RMS<0.001: 41  -> 42 clips
silent runs >=30 ms at RMS<0.0001: 41 -> 42 clips
silent runs >=30 ms at RMS<3e-05: 37  -> 38 clips
silent runs >=30 ms at RMS<1e-05: 34  -> 35 clips
```

Only RMS < 1e-5 gives exactly 34 gaps, hence 35 clips, which is what the comment promises. After the sounds were identified, the clip boundaries turned out to sit about 0.10 s apart (for example cow/say1 ends at 0.880 s and bee/loop1 starts at 0.984 s), so the extra length of a few gaps is the clips' own quiet padding. Clip lengths range from 0.16 s (dolphin) to 5.94 s (bee loop).

### Identifying the 35 sounds

This is Minecraft, so the reference sounds are public. I pulled the Minecraft 26.4.1 asset index from Mojang (`piston-meta.mojang.com`, index id 36): 5404 objects and 5231 sound files: 2269 under `mob/`, 2869 other non-music/non-record sounds and 93 music/record tracks. Every file was decoded to mono 44.1 kHz and each of the 35 segments was compared against the library with normalized waveform cross-correlation.

32 segments matched a mob sound with a score between 0.997 and 1.000, which is the expected loss from one MP3 re-encode. The other three segments, at positions 13, 18 and 25, found nothing under `mob/`; their best scores against the 2269 mob sounds were -0.19, -0.55 and +0.10, clearly not matches.

Extending the search to the 2869 non-mob sounds found them immediately:

| Position | Segment length | Best match in all game sounds | Full-rate score |
|---|---|---|---|
| 13 | 2.50 s | `random/explode1` (`entity.generic.explode`) | +1.0000 |
| 18 | 0.30 s | `random/eat1` (`entity.generic.eat`) | +0.9998 |
| 25 | 1.25 s | `random/fizz` (`entity.generic.burn`) | +0.9928 |

Those are the generic entity sounds, subtitled "Something explodes", "Something eats" and "Something burns". So the "35 Minecraft mob sounds" in the comment include three generic entity sounds that are not in the `mob/` folder. The terminal capture below shows the metadata, the channel check, the silence sweep, the failed mob-only search for segments 13, 18 and 25, and the full-library matches.

![terminal: metadata, stereo check, silence thresholds, mob-only dead end and full-library matches](assets/03-identify.png)

All 35 clips, with the matched source and the character it stands for, are in the grid below. Each cell shows the waveform of the matched clip.

![the 35 segments matched to Minecraft sounds, labelled with source and character](assets/02-segments.png)

The result is 35 clips drawn from 19 distinct sound sources: 18 mobs plus the generic entity source. Nine sources carry more than one occurrence: husk (5), cow (3), blaze (3), drowned (3), generic (3), then ender_dragon, frog, allay and camel (2 each); the other ten are used once.

### The substitution is a cryptogram

The first guess was an acrostic on the mob initials. Read in audio order the initials are `cbdidcebbfacghcfhgcbhdefghcgehcadbi`, which is not text. It also cannot be a fixed letter substitution on initials, because `bat`, `bee` and `blaze` all start with `b` but stand for different flag characters. The subtitle initials ("Cow moos", "Bee buzzes", ...) and the sound file initials give equally meaningless strings. Volume and pitch are not used either: every clip matches its reference at the same global gain of 0.6859 with correlation about 1.0.

What does line up is repetition. Every repeated sound source sits at positions that repeat the same flag character:

- cow at 1, 6, 15, all `i`
- husk at 14, 17, 21, 26, 30, all `_`
- blaze at 8, 20, 34, all `e`
- drowned at 5, 22, 33, all `m`
- generic at 13, 18, 25, all `t`
- ender_dragon at 7, 29, all `n`
- frog at 16, 24, all `s`
- allay at 11, 32, all `a`
- camel at 12, 27, all `f`

So each distinct source is one plaintext character: a monoalphabetic substitution with 19 symbols. Writing one symbol per distinct source, in order of first appearance, the 35 clips give:

```
pattern : A B C D E A F G H I J K L M A N M L O G M E P N L M K Q F M R J E G S
plain   : i d k { m i n e c r a f t _ i s _ t h e _ m o s t _ f u n _ g a m e }
```

The known `idk{` prefix fixes the first four symbols: cow = `i`, bee = `d`, dolphin = `k`, illusioner = `{`. Positions 5 to 13 are nine distinct symbols, a nine-letter word with no repeated letters, and the challenge is Minecraft-themed: `minecraft` fits. Then positions 14 to 17 are `M A N M`, and since 14 equals 17 and 15 is `i`, that is `_is_`. The rest falls into place word by word: `the` (18-20), `_most` (21-25), `_fun_` (26-30), `game` (31-34) and `}` at 35.

The full key is:

| Source | Flag char | Source | Flag char |
|---|---|---|---|
| cow | `i` | camel | `f` |
| bee | `d` | generic | `t` |
| dolphin | `k` | husk | `_` |
| illusioner | `{` | frog | `s` |
| drowned | `m` | chicken | `h` |
| ender_dragon | `n` | enderman | `o` |
| blaze | `e` | ghast | `u` |
| bat | `c` | cat | `g` |
| fox | `r` | iron_golem | `}` |
| allay | `a` | | |

### The author's table

There is a neat structure in the key that is not needed to solve the cryptogram but confirms it. Sort the 19 distinct sound sources alphabetically and sort the 19 distinct characters of the flag in `a-z _ { }` order, then pair them one to one:

```
allay=a  bat=c  bee=d  blaze=e  camel=f
cat=g  chicken=h  cow=i  dolphin=k  drowned=m
ender_dragon=n  enderman=o  fox=r  frog=s  generic=t
ghast=u  husk=_  illusioner={  iron_golem=}
```

All 19 pairs agree. That is how the author built the substitution table: the k-th source by name stands for the k-th distinct flag character. The `generic` source (entity.generic.explode, eat, burn) sorts between `frog` and `ghast`, which is exactly the slot of the letter `t`. The cryptogram is still solvable without noticing this; the sorted-zip table just rules out any mistake in the key.

### Solver and verification

![terminal: solver output with the 35 matches, the cryptogram, the sorted-zip check and the flag](assets/04-solve.png)

The analysis above reconstructs the flag from `Hrmm.mp3` alone.

I wrote `solve/huh-huh/solve.py` to repeat the solve (attached): it decodes `Hrmm.mp3` with ffmpeg, cuts it at the 34 silent gaps, matches each of the 35 segments against the 35 reference clips in `solve/huh-huh/refs/` (copied from the Minecraft 26.4.1 asset index) by normalized cross-correlation, prints the identification table, the cryptogram pattern and key, checks the sorted-zip table and prints the flag. My working notes are in `notes.md`.

## Why it worked

- The metadata comment was the real challenge statement. Check `ffprobe` and the ID3 frames before assuming steganography; here the L/R channels are identical and the gaps are digital zero, so there was nothing hidden in the container.
- Threshold choice decides the segmentation. A 60 ms gap rule gave 38 clips; only RMS < 1e-5 in 1 ms windows gives the 34 gaps and 35 clips the comment promises.
- Not all clips came from `mob/`. The three generic entity sounds (`random/explode1`, `random/eat1`, `random/fizz`) live outside that folder, and searching only `mob/` left three segments unexplained until the whole sound index was searched.
- Repetition turns an audio quiz into a cryptogram. Once one symbol is assigned per distinct source, the `idk{` prefix and a thematic nine-letter word with all distinct letters are enough to read the whole message.
- The author's table is a sorted zip of sources and distinct characters, which is a nice confirmation but not required: the pattern and the flag format already determine the plaintext.

## Flag

```
idk{minecraft_is_the_most_fun_game}
```
