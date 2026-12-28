# fortnite world tour 1

**Category:** OSINT
**Author or team:** zham (0xZen)
**Tools:** Google Maps, web search

## Challenge

> i really like fortnite and im trying to find really cool places around the world. i heard theres a place named after a fortnite location near here! can you tell me where i am? Flag format: idk{fortnite_location_state}

OSINT, 100 points, 167 solves, author Velta. One handout: `chall.png`, a photo taken from a car at the exit of a parking lot.

![the fortnite world tour 1 challenge dialog](assets/01-challenge.png)

## What I tried

Read the photo and tried the cut-off LUCK sign as Lucky Landing first. It is a Lucky Strike bowling alley; the plaza exit address matches the Fortnite location.

## Solution

### Reading the photo

The photo is a 1206x657 PNG with no EXIF or GPS. The camera is in a car leaving a parking lot onto a road. In the right foreground, a STOP sign sits above a RIGHT TURN ONLY symbol sign on the same post, in the grass strip. At the right edge, cut off by the frame, is a black-framed red cabinet sign with white bold condensed letters: `LUCK`. The rest of the sign is off-frame.

Across the road there is a low trimmed hedge, a lawn with large live oaks, a parking lot with cars, and a building with a red sign and a white pylon sign in the distance. A white pickup with a blue horizontal stripe is on the road. The trees, lawn and sign styles look like Florida.

![the handout photo](assets/02-photo.png)

![zoom on the STOP sign, RIGHT TURN ONLY sign and the red LUCK... sign](assets/03-sign-zoom.png)

### The wrong turn: Lucky Landing

The visible letters `LUCK` look like the start of `LUCKY LANDING`, which is a Fortnite Named Location (added in Chapter 1 Season 3). If the challenge is about a place named after a Fortnite location near the photo, then the photo should be near a real-world Lucky Landing.

I went looking for one. Google Maps, OpenStreetMap, GNIS and web searches turned up a short list: a closed gambling house and general store at 5675 Timuquana Rd in Jacksonville, Florida; the Lucky Landing boat launch and RV park on Lucky Landing Rd in Atkins, Arkansas; a lake neighbourhood and seaplane base in Glenburn, Maine; a casino in Pierre, South Dakota; the Lucky's Landing slots lounges in Illinois; and an MX park in Millsap, Texas.

None of them matched. The Jacksonville site is a red metal building on a five-lane road, not a small road with a lawn and live oaks across from a plaza exit. The Arkansas and Maine places are rural lake roads. There is no other real "Lucky Landing" in Florida on the map. The sign had to say something else.

### LUCKY STRIKE

The red cabinet with white condensed capitals is the sign style of Lucky Strike, the bowling chain. Lucky Strike has around 190 locations, so the chain alone does not name the place, but the sign tells us what to look for. The Lucky Strike in Boca Raton is at 21046 Commercial Trail, Boca Raton, FL 33486, in the Fountains at Boca Center plaza (26.364342, -80.125305).

![Lucky Strike Boca Raton location page with the address](assets/04-lucky-strike-page.png)

The plaza exit is on Commercial Trail. Google Street View at that exit (26.36485, -80.12510) shows the same red LUCKY STRIKE cabinet sign on its black base, in the grass strip in front of the hedge, with the back of the STOP sign post right beside it.

![Street View at the plaza exit: LUCKY STRIKE sign and the STOP sign post](assets/05-gsv-exit.png)

![zoom on the Street View sign: LUCKY STRIKE on the red cabinet and the back of the STOP sign](assets/06-gsv-sign-zoom.png)

Looking out from the same exit, across Commercial Trail, there is the low hedge, the lawn with the live oaks, the parking lot with cars, the white office building (RBC Wealth Management), and the red sign and white pylon in the distance to the left. That is the view in the handout photo, with the white pickup on Commercial Trail.

![Street View from the exit looking across Commercial Trail](assets/07-gsv-across.png)

### The place named after a Fortnite location

The challenge says the place named after a Fortnite location is near the photo, not that the photo is the place. About 1.2 km south of the Lucky Strike, just north of West Palmetto Park Road and west of South Military Trail, is a residential neighbourhood called Paradise Palms (26.353411, -80.126155). Google Maps gives 1.0 mile (1.6 km) and 4 minutes by road from the bowling alley.

![Google Maps directions from Lucky Strike Boca Raton to Paradise Palms](assets/08-map-directions.png)

Paradise Palms is a real neighbourhood in Boca Raton, ZIP code 33486. Its own site calls it "a quiet residential neighborhood with a hometown feel in the heart of Boca Raton", surrounded on two sides by Cypress Knee Slough Preserve. The history section says the developer Dr. Ira Lee "Doc" Eshleman laid it out in the early 1960s for members of Bible town (now Boca Raton Community Church), and that four of its streets are named after his children, Sharon, Bonnie, Dennis and Paul.

![the Paradise Palms neighbourhood site](assets/09-paradise-palms.png)

![the Paradise Palms history section](assets/10-paradise-palms-history.png)

Paradise Palms is also a Fortnite Named Location: a big desert resort with modern mansions, introduced in Chapter 1 Season 5 and later brought back in Fortnite OG and Reload.

![the Fortnite Wiki page for Paradise Palms](assets/11-fortnite-wiki.png)

So the Fortnite location is Paradise Palms, and the state is Florida.

### Solver and verification

The flag format is `idk{fortnite_location_state}`. With the location name and state in capitals and underscores, the flag is:

No solver for this one: the answer is the name of the neighbourhood and its state, found from the sign, Street View and the map. My working notes are in `notes.md`.

## Why it worked

- The cut-off sign is the whole puzzle. `LUCK` reads like Lucky Landing, a Fortnite location, and that sent me through every real Lucky Landing I could find in the United States. The rest of the sign was off-frame, and the red cabinet with white condensed capitals was Lucky Strike, not Lucky Landing.
- A chain sign does not locate a place on its own. Lucky Strike has about 190 locations; the photo's exit (STOP sign, hedge, live oaks, parking lot, red sign in the distance) is what ties it to 21046 Commercial Trail in Boca Raton.
- "Near here" is doing real work in the description. The photo is the plaza exit on Commercial Trail, not Paradise Palms itself. The neighbourhood is 1.2 km south, a 1.0 mile drive.
- Google Maps viewport searches were geo-biased to the Philippines from this connection; putting the city name in the query or opening the place page directly gave the right results.
- Both Lucky Landing and Paradise Palms are Fortnite Named Locations. The sign says Lucky Strike, so the Fortnite name to use is the one on the nearby neighbourhood.

## Flag

```
idk{Paradise_Palms_Florida}
```
