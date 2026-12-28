# Sanity Check - osint, 200 - working ledger (paused for handoff)

## 2026-12-27 - intake (paused at player's request 00:26 GMT+8)

- Event: idktheCTF 2026.
- Challenge: **Sanity Check**, OSINT, 200 points, author Qu1ck5h0t, 170 solves at capture.
- Description (verbatim):

      What's my flight number?

      Answer format: idk{flightnumber} e.g. idk{JBU191}

- Handout: `aeroplanee.jpg` (4608x3456, no EXIF/GPS). No instance.
- Player attempt already rejected: `idk{CI82}` -> Incorrect (screenshot in assets/raw/01-challenge-raw.png).

## Photo reading (aeroplanee.jpg)

- Laptop lock screen: Kali, user `kali`, login prompt `QuickShot` (author handle). Top bar: **Tuesday, June 30 20:31**.
  June 30 = Tuesday in 2026 (also 2020). Laptop is a modern thin-bezel model; author is a US high-school student
  (IBDP, blog May 2026) -> date 2026-06-30.
- Gate sign on jet bridge: **B47** (blue square, white text).
- Aircraft: widebody, **Air China** livery: Star Alliance star logo near nose (5 triangles), red phoenix on white
  tail, blue window band/cheatline, white fuselage, Chinese titles (defocused). Likely 777-300ER/777-300.
- Daylight outside -> Europe / high latitude plausible at 20:31 in late June.
- Luggage tag sticker unreadable.

## Airports with gate B47 + Air China

- **FRA** Frankfurt T1 Concourse B (B22-B48): gate B47 exists. Air China: CA932 FRA->PEK (winter 19:15 CET,
  summer ~20:00-20:15 CEST, 777-300ER; recent gates B48/B26/B28/B46), CA936 FRA->PVG (18:40 CET, A350; gates
  B22/B28/B23/B25/B42/B45), CA966 FRA->PEK (13:15 CET; gates B28/B23/B45/B46/B48).
- **LHR** Heathrow T2 / T2B (B32-B49): B47 exists. Air China: CA938 LHR->PEK (winter 20:25 GMT, summer likely
  21:25 BST, 777-300ER; recent gates B31/B32/B35/B36), CA856 LHR->PEK (17:45 GMT), CA848 LGW->PVG (10:40).
- No other Air China destination with a B47 gate confirmed yet.

## Hypotheses

- H1 FRA + CA932: B47 in Air China's usual FRA cluster; summer dep ~20:15 CEST (photo 20:31 needs delay/late boarding).
- H2 LHR T2B + CA938: summer dep ~21:25 BST -> 20:31 is boarding time with bridge attached (fits), but recent CA938
  gates are B31-B36.
- Flag format: example `idk{JBU191}` uses ICAO code (JBU) + number -> try `idk{CCA932}`/`idk{CCA938}` as well as
  `idk{CA932}`/`idk{CA938}`. `idk{CI82}` rejected (China Airlines is SkyTeam; plane is Star Alliance/Air China).

## Dead ends / blocked sources

- FlightAware: Cloudflare. Google/Bing/Playwright DDG: captcha. FlightStats historical: paid.
- flightinformation.com API: current day only (2026-12-26 found; 2026-12-25 and 2026-06-30 not found).
- FRA flight page d20260630ca932.html: no data rendered; no historical API found.
- Heathrow API: works for 2026-12-26, 404 for 2026-06-30.
- FR24 headless timeout; planemapper/airportia history only Nov-Dec 2026.
- Wayback: one useful snapshot `flightaware.com/live/flight/CCA938` 20260421072051 (summer 2026) - fetch failed
  with 429/502, retry needed. No summer snapshots for CCA932/FR24.
- Author OSINT: qu1ck5h0t.xyz, github.io blog (1 post), X, GitHub, Scratch - no trip/flight info found.

## Status

- [ ] flight + airport confirmed
- [ ] flag accepted by platform (candidates in ANSWER.txt)
- [ ] writeup written (writeups/sanity-check/ has only assets/raw so far)

## 2026-12-27 - resolved (flag accepted: idk{CCA818})

- Player submitted `idk{CCA818}`: correct. Flight is Air China **CA818 / CCA818**, Washington Dulles (IAD) -> Beijing Capital (PEK).
- CA818: Tue & Fri; summer 2026 schedule (effective 2026-03-10): dep IAD 23:00 EDT, arr PEK T3 03:55 (+2 days), Boeing 747-8 (B748), 16h55m.
  Winter schedule: 22:00 EST (same 03:00Z). Source: info.flightmapper.net/flight/Air_China_CCA_818, flightradar24.com/data/flights/ca818/.
- 2026-06-30 is a Tuesday. Photo clock 20:31 = 2.5 h before the 23:00 EDT departure: aircraft at the gate, jet bridge not yet connected.
  Sunset at Dulles on 30 June is about 20:40 EDT, so the pale sky at 20:31 is dusk, not a European evening.
- Gate: Flightradar24 shows CA818 departing from gate B47 at IAD (25 Dec 2026 flight); the photo shows the B47 sign above the jet bridge.
  IAD Concourse B is the Star Alliance / United international concourse.
- Why Europe was wrong: FRA CA932 summer dep 20:00 CEST (747/777), LHR CA938 summer dep 20:25 BST (777-300, April 2026 archive gates B32/B33/B35).
  Both would already have left by 20:31, and the aircraft is still on stand in the photo.
- Flag format: example idk{JBU191} = ICAO airline code (JBU JetBlue) + number; Air China ICAO = CCA -> idk{CCA818}. idk{CI82} was China Airlines (SkyTeam), wrong airline and wrong format.
- Writeup: writeups/sanity-check/Sanity_Check.md (assets 01..09). Remaining repo bookkeeping (README, CONTEXT, data/challenges.json, work/ANSWER.txt, memory log) not touched at the player's request ("write the writeup only").
