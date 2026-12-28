# Washington

**Category:** OSINT
**Author or team:** zham (0xZen)
**Tools:** TheCashTracker, web search

## Challenge

> Money talks, but this one has quite the story.
>
> Find out how many times it was spotted, how many unique cities and states it visited, how many miles it reportedly traveled, and how many days its recorded journey lasted.
>
> Flag format: idk{sightings_cities_states_miles_days}

OSINT, 100 points, 270 solves. One handout: `washington.png`, a photo of a $1 bill.

![the Washington challenge dialog](assets/01-challenge.png)

## What I tried

Pulled the serial from the bill photo and tried Where's George first. Its serial lookup needs a key I do not have, so I switched to TheCashTracker and read the sighting history for the serial.

## Solution

### Reading the bill

The note is a series 2017 A one-dollar Federal Reserve Note with Washington's portrait. The part that matters is the serial number, printed twice in green: `L 39718421J`, at the upper right and lower left. On a $1 bill the first letter names the issuing Federal Reserve Bank (L is the twelfth district, San Francisco), but the whole string L39718421J is the bill's unique ID. Every quantity the challenge asks for is a property of that serial number.

![the bill with both serial printings boxed](assets/02-bill-serial.png)

### Finding the bill's record

"Spotted", "unique cities and states", "miles traveled", "days its journey lasted": the question describes a currency-tracking record. Bill trackers keep exactly this per serial number.

I tried Where's George first, since it is the best known US bill tracker. It did not work for this bill. The site has no public serial search, its bill pages use opaque keys like `/b:Zvk4wKmsb`, and building the URL from the serial (`/b:L39718421J`) lands on `error.php?err=nokey`. The "enter a WG bill you found" wizard does take a serial, but it is also the form that registers a new hit, and the page warns not to enter bills found online, so I left it alone.

The serial itself is the way in. A search for `L39718421J` returns TheCashTracker's page for the bill, and the site's own "Track a bill" form takes the serial and opens `https://thecashtracker.com/bill/L39718421J`.

![TheCashTracker Track a bill page with the serial typed in](assets/03-tracker-search.png)

### The live page is not the record

The bill page shows three headline numbers (Sightings, Total miles, Total days), a map, and a sighting log ordered by date. When I first opened it on 26 December 2026 it said 39 sightings, 84,769 miles and 2,489 days.

![the live bill page header on 26 December 2026](assets/04-tracker-live.png)

That is not the bill's journey. The sighting log starts with four rows dated 2020 and 2021, and everything below them is dated 26 December 2026, the day the challenge opened. Anyone can log a sighting on the site, and by the time I looked visitors had added dozens of sightings for this serial (ZIP codes 10001, 20001, 12345, 09892, 96336 and so on). The rows' creation timestamps in the site's public data endpoint confirm it: the first four rows were created on 16 June 2026, while the other 36 were created on 26 December 2026 between 01:08 UTC and 13:45 UTC, when the snapshot was saved. The page was still growing while I worked, which is why the snapshot has 40 rows where the first screenshot showed 39.

The flag that went round for the challenge came with the note "refer to discord as of why", and this is the why: the live headline counts the day-of noise, and only the original record gives the numbers the challenge expects.

### The four original sightings

The four rows that make up the record:

1. Herriman, UT (84096), 3 March 2020. First entry, user utahmike78. No travel yet: 0 miles, 0 days.
2. South Jordan, UT (84095), 6 June 2021. Traveled 2 miles in 460 days.
3. Laie, HI (96762), 6 June 2021. Traveled 2,973 miles in 0 days.
4. South Jordan, UT (84095), 6 June 2021. Traveled 2,973 miles in 0 days.

![the four original sightings in the log](assets/05-original-four.png)

Counting them:

- Sightings: 4. The first entry counts as a sighting; it simply has no travel attached yet.
- Cities: Herriman, South Jordan, Laie = 3. South Jordan appears twice and is counted once.
- States: Utah (UT) and Hawaii (HI) = 2.
- Miles: 0 + 1.593 + 2,973.047 + 2,973.038 = 5,947.678, which rounds to 5,948. The page rounds each leg first (0 + 2 + 2,973 + 2,973) and gets the same 5,948.
- Days: 0 + 459.770 + 0.001 + 0.000 = 459.771, which rounds to 460. The page's rounded legs (0 + 460 + 0 + 0) agree.

### Solver and verification

Solver: `solve/washington/solve.py` (attached): reads `tracker_snapshot.json` (saved from the site's public read-only endpoint), keeps only rows created before 26 December 2026, counts sightings, cities and states, adds up the miles and days, and prints the flag. Working notes are in `notes.md`.

![solver output](assets/06-solver.png)

The flag as it was posted for the challenge:

![the Washington flag message with the note about Discord](assets/07-flag-message.png)

## Why it worked

- A bill's serial number is its tracking ID. On a $1 bill the first letter is the Federal Reserve Bank (L = San Francisco), but the whole string L39718421J is what gets looked up.
- Where's George is the famous tracker, but it has no public serial search and hides bills behind opaque keys. TheCashTracker accepts the serial directly in the URL, and a search for the bare serial finds it.
- Public trackers are editable by anyone. In the snapshot 36 of the 40 rows were added on the day the challenge opened; the creation timestamps in the API, and the old sighting dates, are what separate the real record from the noise.
- The site rounds every leg before summing, and here the rounded legs happen to add up to the same totals as the exact sums (5,947.678 -> 5,948 and 459.771 -> 460).
- When a live data source looks wrong, look at the raw rows and their timestamps before trusting the headline.

## Flag

```
idk{4_3_2_5948_460}
```
