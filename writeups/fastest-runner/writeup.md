# The fastest runner receives the crown

**Category:** Forensics
**Author or team:** zham (0xZen)
**Tools:** Python 3, web search

## Challenge

> Did you know Run 3 was ported to HTML? My friends and I were racing to 100% the game when we mysteriously received the following numbers:
>
> `[22, 25, 18, 16, 2302, 2001, 2302, 27, 2, 32, 24, 0, 1, 21, 23, 10, 12, 4, 3, 2302, 2004, 13, 28]`
>
> https://player03.com/run/3/beta/

Rev, 300 points, 138 solves, author null. The flag format is `IDK{...}` (uppercase).

![the fastest runner receives the crown challenge dialog](assets/01-challenge.png)

The link opens the HTML port of Run 3. The title screen is the game itself; the data it loads lives next to it under `https://player03.com/run/3/beta/text/`.

![Run 3 HTML port title screen](assets/02-site.png)

## What I tried

The 23 numbers looked like IDs; they are Run 3 achievement IDs. Taking the first letter of each achievement name spells the flag.

## Solution

### The numbers are achievement IDs

The HTML port of Run 3 loads its data from `text/` on the same site. Two files describe the game levels (`ExploreLevels.txt`, `InfiniteLevels.txt`), and the `text/content/` JSON files describe achievements:

- `explore/earlyAchieve.json` (IDs 11 to 49)
- `explore/homeAchieve.json`, `explore/homeAchieve1.json`, `explore/childAchieve.json`, `explore/onwardsAchieve.json`
- `infinite/infiniteAchieve.json` (IDs 2000 to 2031, 2301, 2302)

The big numbers in the sequence (`2302`, `2001`, `2004`) are achievement IDs from `infiniteAchieve.json`. The small numbers (`0` to `32`) are the base game achievements, which are not in those JSON files. They live in the base achievement table inside the game script `Run3.js`, in the function that builds the base achievements:

```js
_0x5e5fd8["galacticVandalism"] = new _0x40cbe2(0x0, "Galactic Vandalism", ...);
_0x5e5fd8["boldlyGone"] = new _0x40cbe2(0x1, "Boldly Gone", ...);
_0x5e5fd8["slippingAndSlidingToVictory"] = new _0x40cbe2(0x2, "Slipping and Sliding to Victory", ...);
_0x5e5fd8["thoroughlyLost"] = new _0x40cbe2(0x3, "Thoroughly Lost", ...);
_0x5e5fd8["aJourneyOf1000LightYears"] = new _0x40cbe2(0x4, "A Journey of 1000 Light-Years", ...);
...
_0x5e5fd8["iWouldBounce500More"] = new _0x40cbe2(0x16, "I Would Bounce 500 More", ...);
_0x5e5fd8["fallingToPieces"] = new _0x40cbe2(0x17, "Falling to Pieces", ...);
```

`Run3.js` is 7.4 MB of obfuscated JavaScript (string array rotation plus a decoder `a0_0x3910` that indexes the array from `a0_0xebf0`). Pulling the array and the decoder out of the file and decoding the `0x40cbe2(id, name, ...)` calls gives the base table without needing to run the game. The terminal capture below is the extraction script reading the 13 base entries straight out of `Run3.js`.

![terminal: base achievements decoded from Run3.js](assets/03-decode.png)

### Taking the first letter of each achievement

Each number maps to one achievement; the first letter of its name gives one character:

| # | ID | Achievement | First letter |
|---|---|---|---|
| 1 | 22 | I Would Bounce 500 More | I |
| 2 | 25 | Dodge the Squares | D |
| 3 | 18 | Keep It Simple | K |
| 4 | 16 | Right Is Wrong | R |
| 5 | 2302 | Electrophobia | E |
| 6 | 2001 | Violation of Common Sense | V |
| 7 | 2302 | Electrophobia | E |
| 8 | 27 | Ramping Up | R |
| 9 | 2 | Slipping and Sliding to Victory | S |
| 10 | 32 | Isn't That Cheating? | I |
| 11 | 24 | Narrow Focus | N |
| 12 | 0 | Galactic Vandalism | G |
| 13 | 1 | Boldly Gone | B |
| 14 | 21 | Saved by His Noodly Light | S |
| 15 | 23 | Falling to Pieces | F |
| 16 | 10 | Unlimited Endurance | U |
| 17 | 12 | Coming Full Circle | C |
| 18 | 4 | A Journey of 1000 Light-Years | A |
| 19 | 3 | Thoroughly Lost | T |
| 20 | 2302 | Electrophobia | E |
| 21 | 2004 | Dark Is Not Evil | D |
| 22 | 13 | Just Being Thorough | J |
| 23 | 28 | Straight Forward | S |

That spells `IDKREVERSINGBSFUCATEDJS`. The flag format adds the braces and separates the words with underscores:

```
IDK{REVERSING_BSFUCATED_JS}
```

### Solver and verification

![terminal: solver output with the 23 achievement lookups and the flag](assets/04-solve.png)

I wrote `solve/fastest-runner/solve.py` to repeat the solve (attached): it loads the achievement tables copied from `text/content/*.json` plus the base achievement table from `Run3.js`, maps the 23 IDs to names, takes the first letter of each and prints the flag. My working notes are in `notes.md`.

## Why it worked

- Run 3's HTML port keeps its data as plain text under `https://player03.com/run/3/beta/text/`; the achievement IDs are global across the DLC files and the base game table.
- The base achievements (IDs 0 to 10, 22, 23) are not in the `text/content` JSON files; they are constructed in `Run3.js`. The file is obfuscated with a rotated string array, but the array and the decoder can be extracted and run on their own.
- The three large IDs in the sequence (2302, 2001, 2004) are the hook: they only exist in `infiniteAchieve.json`, which shows the numbers are achievement IDs and not level IDs or indices.

## Flag

```
IDK{REVERSING_BSFUCATED_JS}
```
