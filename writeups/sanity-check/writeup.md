# Sanity Check

**Category:** OSINT
**Author or team:** zham (0xZen)
**Tools:** Web search, flight schedules

## Challenge

> What's my flight number?
>
> Answer format: idk{flightnumber} e.g. idk{JBU191}

OSINT, 200 points, 170 solves, author Qu1ck5h0t. One handout: `aeroplanee.jpg`, a 4608x3456 phone photo with no EXIF and no GPS data.

![the Sanity Check challenge dialog](assets/01-challenge.png)

The question is short: the author is at an airport and wants us to work out the flight number from the photo. The example format `idk{JBU191}` uses the three-letter ICAO airline code (JBU is JetBlue), not the two-letter IATA code, which matters at the end.

## What I tried

Read the lock screen date and the gate sign B47, then tried to match the flight from the time and the aircraft type. The first route through Europe did not fit; the Washington Dulles to Beijing schedule did.

## Solution

### Reading the photo

The photo is taken from inside an airport terminal, looking out through a large window at the apron. In the foreground, a black hard-shell suitcase and a laptop sitting on top of it. The laptop is on its lock screen: the top bar shows the hostname `kali` at the left and the date and time in the middle, and the login dialog is for the user `Qu1ck5h0t`, the same handle as the challenge author. That fits the challenge: the author photographed their own laptop while waiting for a flight.

![the handout photo aeroplanee.jpg](assets/02-photo.jpg)

The lock screen gives the time: `Tuesday, June 30 20:31`.

![the laptop top bar: Tuesday, June 30 20:31](assets/03-clock.png)

![the lock screen login dialog for user Qu1ck5h0t](assets/06-login.png)

Outside, past the window frame and the jet bridge, there is a widebody in Air China livery: the Star Alliance logo near the front, Chinese titles along the fuselage, the blue stripe through the windows, and the red phoenix on the white tail. Above the jet bridge is a gate sign reading `B47`.

![the Star Alliance logo and titles on the Air China fuselage](assets/05-plane.png)

![the gate sign B47 above the jet bridge](assets/04-gate-b47.png)

The sky is pale and the terminal lights are on: it is either dawn or dusk, and at the end of June at 20:31 it has to be evening.

### Fixing the date

The clock says "Tuesday, June 30", without a year. June 30 falls on a Tuesday in 2026 (it did in 2020 and 2015 too). The laptop is a modern thin-bezel machine, the author is a US high-school student (their Scratch and blog profiles say so), and the challenge ran in December 2026, so the photo is from 30 June 2026. That date is a Tuesday, which will matter later.

The first guess at the flag was `idk{CI82}`, China Airlines 82. It was wrong: China Airlines is a SkyTeam member, while the aircraft outside wears the Star Alliance logo and Air China colours, and the guess also ignored the date, the gate and the time. The platform rejected it.

![the first guess idk{CI82} marked Incorrect](assets/09-first-guess.png)

### First route: Europe

The obvious reading is a European hub. At 20:31 local time in late June it is still daylight in Europe, the plane is Air China (Star Alliance), and the two European Air China airports with a gate B47 are Frankfurt Terminal 1 Concourse B and London Heathrow Terminal 2 satellite B. Both are Star Alliance airports with Air China widebody departures in the evening:

| Airport | Gate B47 | Air China evening departure |
|---|---|---|
| Frankfurt (FRA) | T1 Concourse B | CA932 FRA to PEK |
| London Heathrow (LHR) | T2 satellite B | CA938 LHR to PEK |

The schedules killed this idea. Air China's summer 2026 timetable (29 March to 24 October) has CA932 leaving Frankfurt at 20:00 local and CA938 leaving Heathrow at 20:25 local. The photo is at 20:31, with the aircraft still parked at the stand and the jet bridge not connected, so the aircraft cannot be a flight that was already due out half an hour earlier. An archived FlightAware page for CCA938 from April 2026 agreed: scheduled gate departure 20:25 local, and the recent gates were B32, B33 and B35, not B47. Frankfurt's recent CA932 gates in the flight trackers were B46, B48 and similar, and the timing was no better.

So the European reading was wrong, and so was the assumption that a daylight 20:31 photo had to be Europe.

### The other side of the Atlantic

Air China also flies to the United States, and one of its US destinations is Washington Dulles (IAD), a United hub and therefore Star Alliance, with a B concourse and a gate B47. The flight is CA818, Washington Dulles to Beijing Capital, and it has two properties that fit the photo exactly:

- It operates on Tuesdays and Fridays. 30 June 2026 was a Tuesday.
- It leaves IAD late in the evening. The summer 2026 schedule (effective 10 March 2026) has it leaving at 23:00 EDT and landing at PEK at 03:55 two days later, a 16h55m flight on a Boeing 747 (the 747-8 in the current timetables).

At 20:31 EDT the aircraft would already be at the gate, with boarding still to come and the jet bridge not yet connected, exactly what the photo shows. The light also fits: at Dulles the sun sets around 20:40 in late June, so the sky at 20:31 is dusk, pale with the terminal lights coming on.

Flightradar24's page for CA818 lists the departure gate at Washington Dulles as B47 (the 25 December 2026 flight), and the aircraft as a Boeing 747-8.

![Flightradar24 page for CA818, gate B47 at Washington Dulles, 747-8](assets/07-fr24-ca818.png)

FlightMapper's schedule for CA818 confirms the days and the summer time: Tuesday and Friday, 23:00 from Washington Dulles to Beijing Capital at 03:55, effective from 10 March 2026.

![FlightMapper schedule for CA818: Tue/Fri, 23:00 from IAD](assets/08-flightmapper-ca818.png)

So the flight is CA818, Washington Dulles to Beijing.

### Solver and verification

The example format `idk{JBU191}` uses the ICAO airline code (JBU for JetBlue). Air China's ICAO code is CCA, so the flag is:

No solver for this one: the answer comes from reading the photo and matching the date, the gate and the time against Air China's timetable. My working notes are in `notes.md`.

## Why it worked

- The clock in the photo is the whole challenge: Tuesday, June 30 20:31. The date fixes the year (2026), and the day of the week plus the time filters the timetable.
- Gate B47 narrowed the airport, but not to Europe: Washington Dulles has a B47 too, and Air China's IAD flight uses it.
- The aircraft still being at the stand at 20:31 with the bridge back was the clue that the departure had to be later than 20:31, which ruled out the European 20:00 and 20:25 flights.
- The example format was a hint: `JBU191` is ICAO, so Air China becomes CCA, not CA.
- The first guess `idk{CI82}` was wrong on the airline (China Airlines is SkyTeam, the photo is Air China, Star Alliance) and on the format.

## Flag

```
idk{CCA818}
```
