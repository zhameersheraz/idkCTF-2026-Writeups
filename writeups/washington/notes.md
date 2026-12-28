# Washington - osint, 100 - working ledger

## 2026-12-26 - intake

- Event: idktheCTF 2026.
- Challenge: **Washington**, 100 points, 270 solves at capture. Category OSINT (from the platform challenge listing; not shown in the dialog).
- Description (verbatim):

      Money talks, but this one has quite the story.

      Find out how many times it was spotted, how many unique cities and states it visited,
      how many miles it reportedly traveled, and how many days its recorded journey lasted.

      Flag format: idk{sightings_cities_states_miles_days}

- Handout: `washington.png` (1886x834), a photo of a series 2017A $1 bill. No instance, no other files.
- Flag as circulated (screenshot from the player, Discord message dated 26 Dec 2026 19:16):

      Washington Flag
      idk{4_3_2_5948_460}
      refer to discord as of why

## Field map

- Five fields, in this order: sightings, cities, states, miles, days.
- Supplying artifact: the serial number printed on the bill, `L 39718421J` (upper right and lower left, green).
- The question is a bill-tracking record, so the fields come from a public tracker keyed by that serial.

## Reading the bill

- Series 2017 A, $1, Federal Reserve Note, Washington portrait.
- Serial `L 39718421J`. Leading `L` = 12th Federal Reserve district (San Francisco); the full 10-character
  string is the bill's ID for trackers.

## Lookup attempts

### Where's George (wheresgeorge.com) - dead end for this bill

- The famous US bill tracker. No public serial search on the site map (`site-map.php`), and `lookup.php`
  redirects to `index.php?err=notauser` (login required).
- Bill pages use opaque keys: `/b:<10 chars>` (e.g. `/b:Zvk4wKmsb`); `/b:L39718421J` redirects to
  `error.php?err=nokey`. The key is not derivable from the serial (checked 20 sample keys: no relation
  between key prefix and entry date/serial).
- `wild.php` is the "enter a WG bill you found" wizard: it takes `r1[s]`, `r1[dh]`, `zip` and continues to
  registering a hit. The page says "DO NOT enter bills you find online. They will be rejected." Not used.

### TheCashTracker (thecashtracker.com) - the record

- A search for the bare serial `L39718421J` returns `https://thecashtracker.com/bill/L39718421J` first.
- The site's own "Track a bill" page (`/search`) accepts the serial and redirects to that URL.
- Data comes from a public JSON endpoint used by the React app:

      POST https://thecashtracker.com/api/backend.php?action=query
      X-Site-Request: 1
      {"table":"sightings","op":"select","columns":"...","filters":[["serial_number","eq","L39718421J"]],"order":[["sighted_at",true]]}

  (read-only; `work/washington/scr/fetch_tracker.py`). ZIP -> city/state from the same endpoint's
  `zipcodes` table.

## The data

Snapshot 2026-12-26T13:50:59Z: 40 rows. Created-at timestamps split them cleanly:

- 4 rows created `2026-06-16T15:24:53Z` (the original record; sighting dates 2020-03-03 and 2021-06-06)
- 36 rows created `2026-12-26T01:08:30Z` .. `2026-12-26T13:09:53Z` (added by visitors the day the challenge opened)

Original four rows:

| # | sighted | zip | city, state | user | miles | days |
|---|---|---|---|---|---|---|
| 1 | 2020-03-03 | 84096 | Herriman, UT | utahmike78 | 0 | 0 |
| 2 | 2021-06-06 | 84095 | South Jordan, UT | guest | 1.5931 | 459.7699 |
| 3 | 2021-06-06 | 96762 | Laie, HI | guest | 2973.0469 | 0.0005 |
| 4 | 2021-06-06 | 84095 | South Jordan, UT | guest | 2973.0383 | 0.0003 |

Counts from the original four:

- sightings = 4
- cities = Herriman, South Jordan, Laie = 3 (South Jordan repeats)
- states = UT, HI = 2
- miles = 1.5931 + 2973.0469 + 2973.0383 = 5947.678 -> 5948 (page rounds legs first: 0 + 2 + 2973 + 2973 = 5948)
- days = 459.7699 + 0.0005 + 0.0003 = 459.771 -> 460 (page: 0 + 460 + 0 + 0 = 460)

Live page headline (polluted, rejected): 39 sightings, 84,769 miles, 2,489 days when first captured
(one more row arrived while working; the snapshot has 40 rows, 85,083 miles, 2,489 days).
The 36 extra rows use zip codes such as 10001, 20001, 12345, 09892, 96336, 96520; the page's own
per-row rounding and the API creation timestamps both show they are not part of the 2020/2021 record.

## Hypotheses

### H1 - count the four original rows (kept)

- Gives exactly `4_3_2_5948_460`, matching the flag circulated for the challenge.
- The row creation timestamps (2026-06-16 vs 2026-12-26) separate the record from the day-of noise.

### H2 - use the live headline (rejected)

- 39 sightings, 84,769 miles, 2,489 days -> `idk{39_...}`. Depends on when you look and grows by the hour;
  does not match the flag. The page says "Sightings / Total miles / Total days", but 35 of the 39 rows were
  added on 26 Dec 2026 by visitors.

### H3 - count only rows with distinct locations, or drop the first entry (rejected)

- Dropping the first entry would give 3 sightings and 2 cities; counting distinct (city, state) pairs gives
  the same 3 cities and 2 states. The flag's first field is 4, so the first entry is a sighting too
  (it is the bill's first "spotted" event, with 0 miles and 0 days of travel).

## Local check (offline)

Command (player runs it):

    python -u solve/washington/solve.py

Observed output (saved to `work/washington/out/run.log`): flag `idk{4_3_2_5948_460}`, matching the
circulated flag screenshot.

## Decision

- Answer: `idk{4_3_2_5948_460}`.

## Status

- [x] derived and locally verified
- [ ] platform submission confirmed - update this line when the dialog shows the solve
