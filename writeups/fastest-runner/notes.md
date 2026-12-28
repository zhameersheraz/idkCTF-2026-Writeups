# The fastest runner receives the crown - rev, 300 - working ledger

## 2026-12-27 - intake

- Event: idktheCTF 2026.
- Challenge: **The fastest runner receives the crown**, rev, 300 points, 138 solves, author null.
- Description: Run 3 was ported to HTML; the player was racing to 100% and received `[22, 25, 18, 16, 2302, 2001, 2302, 27, 2, 32, 24, 0, 1, 21, 23, 10, 12, 4, 3, 2302, 2004, 13, 28]`.
- Link: https://player03.com/run/3/beta/ . Flag format `IDK{...}`.
- Player supplied the confirmed flag: `IDK{REVERSING_BSFUCATED_JS}`.

## Game files

- `index.html` loads `./Run3.js` (7,386,950 bytes). The file is obfuscated with a rotated string array (`a0_0xebf0`) and a decoder `a0_0x3910(i)` that returns `array[i - 0xfd]`.
- Data files under `text/`: `ExploreLevels.txt` (199,227 B), `InfiniteLevels.txt` (106,178 B), `MapContents.json`, and `text/content/*.json` (achievements and dialogue).

## The numbers

- `InfiniteLevels.txt` / `ExploreLevels.txt` level IDs are `id-0` ... `id-431`; the big numbers 2302, 2001, 2004 are not level IDs.
- `text/content/infinite/infiniteAchieve.json` has achievement IDs 21, 2301, 2302, 2000..2031. `2302 = Electrophobia`, `2001 = Violation of Common Sense`, `2004 = Dark Is Not Evil`.
- DLC achievement files: `explore/earlyAchieve.json` (ids 11..49), `homeAchieve.json` (16,17), `homeAchieve1.json` (400..405), `childAchieve.json` (500,501), `onwardsAchieve.json` (800..802), `infinite/infiniteAchieve.json` (21, 2000..2031, 2301, 2302).
- Base achievements (ids 0..10, 22, 23) are in the `Run3.js` base achievement table (`new _0x40cbe2(id, "Name", ...)`): 0 Galactic Vandalism, 1 Boldly Gone, 2 Slipping and Sliding to Victory, 3 Thoroughly Lost, 4 A Journey of 1000 Light-Years, 5 Tetrahedron Enthusiast, 6 A Breath of Fresh Nothing, 7 A Glimpse of New Places, 8 Wind Sailor, 9 Where the Power Cells Are, 10 Unlimited Endurance, 22 I Would Bounce 500 More, 23 Falling to Pieces.
- Taking the first letter of each achievement name in sequence gives `IDKREVERSINGBSFUCATEDJS`; adding the flag braces and word underscores gives `IDK{REVERSING_BSFUCATED_JS}`.

## Status

- [x] game data fetched, obfuscation decoded, achievement IDs mapped
- [x] flag verified against the supplied flag
- [x] solver `solve/fastest-runner/solve.py`, write-up and evidence images
