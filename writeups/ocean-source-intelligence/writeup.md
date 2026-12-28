# Ocean Source Intelligence

**Category:** OSINT
**Author or team:** zham (0xZen)
**Tools:** Google Maps, Wikipedia, reverse image search

## Challenge

> While touring the Caribbean, I couldn't resist taking a picture of the beautiful waters! Could you identify the natural tourist attraction I was visiting?
>
> flag format idk{attraction_name}

OSINT, 300 points, 187 solves, author blzzxrd. The handout is `chall.png`, a 1468x567 PNG with no EXIF, no PNG text chunks and no useful alpha channel.

![the Ocean Source Intelligence challenge dialog](assets/01-challenge.png)

The image is grayscale: the red, green and blue channels are identical for every pixel, and alpha is constant at 255. There are 223 distinct gray levels, so it is a grayscale conversion of a colour photo.

## What I tried

Tried the obvious landmark guesses first, all wrong. Reverse image search by URL identifies Dean's Blue Hole, confirmed on Google Maps and Wikipedia.

## Solution

### Reading the handout

![the handout image](assets/02-handout.png)

At first glance the scene looks like a wide tidal channel or lagoon under a heavy overcast sky. A dark, scrub-covered rocky rim runs along the left. A broad pale sand or cove floor sweeps across the right foreground. A small white centre-console boat sits in the dark water near the left rim. The water in the middle is much darker than the pale shallows on the right, and a low, flat headland runs along the horizon.

The monochrome filter removed the colour cue that would have made this obvious. In colour the dark water is the deep blue hole, the pale area on the right is the shallow turquoise cove and beach, and the dark rim on the left is the limestone edge of the sinkhole. The "white boat" is a small dive boat sitting at the rim of the hole. The description's "touring the Caribbean" was accurate: this is Long Island in The Bahamas.

### The wrong turns

The grayscale image is a strong lookalike for other tidal channels and sandbars. Several plausible candidates were checked and rejected by the platform:

- Curaçao: Boka Ascension and Playa Charomba, which have the same arid limestone, scrub, murky water and overcast weather. The iStock photo of Park Ascencion with Playa Charomba bay was the first visual match.
- Exuma, The Bahamas: Shroud Cay and the Washing Machine, The Cut / Lazy River Beach, and Moriah Harbour Cay National Park. These have the same white sandbars, rocky ironshore, casuarina trees and white skiffs.

Those names were all wrong. The lesson is that the grayscale conversion made a blue hole look like a tidal channel, and visual similarity alone was not enough.

### The right pivot: reverse image search by URL

The key step was a reverse image search on a short public URL for the handout. Yandex by URL returned Dean's Blue Hole on Long Island, The Bahamas. The same search is what the OSINT kit's URL-based workflow is for.

One tool gotcha mattered here: a long signed image URL (about 1060 characters) made the fetch step fail silently, so every reverse-search call returned nothing. A short public image URL (about 90 characters, for example the CTFd file URL) worked. Shorten the image URL before reverse-searching.

### Confirming on Google Maps and Wikipedia

Google Maps lists the place as **Dean's Blue Hole**, rated 4.7 from 338 reviews and categorised as a **Tourist attraction**. Its description reads: "Plunging 202 m., the world's second-deepest saltwater blue hole is a popular spot for free-diving." The address is 4X4R+GGH, Clarence Town, Bahamas.

![Google Maps listing for Dean's Blue Hole](assets/16-google-maps-deans-blue-hole.png)

The Google Maps photo gallery has a photo that matches the handout almost exactly: the dark limestone rim on the left, the white dive boat floating in the dark blue hole, the pale shallow cove and beach sweeping right, the low headland on the horizon, and an overcast sky.

![Google Maps photo of Dean's Blue Hole with the white dive boat](assets/17-google-maps-deans-blue-hole-photo.jpg)

Putting the handout above that colour photo shows the same geometry.

![challenge image above, Google Maps Dean's Blue Hole photo below](assets/18-compare-deans-blue-hole-gmaps.jpg)

The Wikipedia image of Dean's Blue Hole shows the same cove from the cliff edge: limestone wall on the left, pale beach curving around the right, low headland across the water.

![Wikipedia image of Dean's Blue Hole](assets/19-wikipedia-deans-blue-hole.jpg)

![challenge image above, Wikipedia Dean's Blue Hole image below](assets/20-compare-deans-blue-hole-wikipedia.jpg)

The reference pages agree on the location and depth:

- Wikipedia, Dean's Blue Hole, coordinates 23°06′23″N 75°00′31″W, Clarence Town, Long Island: https://en.wikipedia.org/wiki/Dean's_Blue_Hole
- Mapcarta, "blue hole in a bay west of Clarence Town", 202 m: https://mapcarta.com/N821908154
- Atlas Obscura, "663 feet (202 m) in a bay west of Clarence Town": https://www.atlasobscura.com/places/deans-blue-hole
- Official dive site and "How to Find": https://www.deansbluehole.com/about-us
- Scuba dive guide, closest inlet Clarence Town Bay: https://scubadiveit.com/explore-dives/deans-blue-hole
- FindTourGuide, typed Natural Scenery: https://www.findtourguide.com/destinations/bahamas/long-island-7247/dean's-blue-hole-7283
- Google Maps: https://www.google.com/maps/@23.10639,-75.00861,15z

### Solver and verification

Google Maps and the attraction listings call it "Dean's Blue Hole". The flag format `idk{attraction_name}` means the apostrophe is dropped and the spaces become underscores, keeping the capitals:

Not `idk{Dean's Blue Hole}` and not `idk{Deans Blue Hole}`. The exact string is `idk{Deans_Blue_Hole}`.

No solver for this one: the answer is the name of the place in the photo, found by reverse image search, Google Maps and the Wikipedia reference image. My working notes are in `notes.md`.

## Why it worked

- The grayscale filter removed the turquoise water that makes a blue hole recognisable. In black and white, a blue hole in a shallow cove can look exactly like a tidal channel with a sandbar.
- Reverse image search by URL worked once the URL was short. A 1060-character signed URL made the fetch step fail silently; a short public URL fixed it.
- The Google Maps listing name is the flag source. "Dean's Blue Hole" becomes `Deans_Blue_Hole`: apostrophe dropped, spaces to underscores, capitals kept.
- The Google Maps photo of the white dive boat in the blue hole was the decisive visual match. The cliff rim, boat, pale cove beach and low headland line up with the handout.
- Several plausible lookalikes in Curaçao and Exuma were wrong. A rejected flag rules out the whole candidate, and the next step should be a new search method, not another spelling of the same theory.

## Flag

```
idk{Deans_Blue_Hole}
```
