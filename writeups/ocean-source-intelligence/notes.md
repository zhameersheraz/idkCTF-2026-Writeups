# Ocean Source Intelligence - working notes

- Challenge: Ocean Source Intelligence, OSINT, 300 points, 187 solves, author blzzxrd.
- Handout: `chall.png`, 1468x567 RGBA PNG, R=G=B for every pixel, alpha 255, no PNG text chunks, no EXIF.
- Description: "While touring the Caribbean, I couldn't resist taking a picture of the beautiful waters! Could you identify the natural tourist attraction I was visiting?" Flag format `idk{attraction_name}`.

## Correct solution

- Attraction: **Dean's Blue Hole**, Long Island, The Bahamas (Clarence Town area).
- Flag: `idk{Deans_Blue_Hole}` (apostrophe dropped, spaces to underscores, capitals kept).
- Google Maps: Dean's Blue Hole, 4.7 from 338 reviews, category Tourist attraction, 202 m deep, 4X4R+GGH, Clarence Town, Bahamas.
- Coordinates: 23°06′23″N 75°00′31″W (23.10638889, -75.00861111).

## Photo reading

- The dark rim at the left is the limestone edge of the sinkhole.
- The broad pale area sweeping right is the shallow cove floor and beach.
- The small white boat at the rim is a dive boat.
- The low land on the horizon is the headland across the bay.
- The monochrome filter removed the turquoise colour cue, so the blue hole looked like a tidal channel or sandbar.
- "Touring the Caribbean" was accurate: Long Island is in The Bahamas.

## Method

- Reverse image search on the photo by URL (Yandex by URL) returned Dean's Blue Hole.
- Google Maps place page gave the exact attraction name "Dean's Blue Hole" and category Tourist attraction.
- Wikipedia image and coordinates, Mapcarta, Atlas Obscura, the official dive site, ScubaDiveIt and FindTourGuide confirmed the location and depth.
- Google Maps photo 07 (white dive boat in the blue hole, limestone rim left, pale beach right, low headland, overcast sky) matches the handout's geometry.
- Wikipedia panoramic image (limestone wall left, pale beach right, low headland) matches the cove shape.

## Name and format gotcha

- Google Maps and attraction listings call it "Dean's Blue Hole".
- Flag format `idk{attraction_name}` means apostrophe dropped and spaces to underscores, keeping capitals: `idk{Deans_Blue_Hole}`.
- Not `idk{Dean's Blue Hole}` and not `idk{Deans Blue Hole}`.

## Tool gotcha

- A long signed image URL (about 1060 characters) made the fetch step fail silently, so every reverse-search call returned nothing.
- A short public image URL (about 90 characters, e.g. the CTFd file URL) worked. Always shorten the image URL before reverse-searching.

## Rejected candidates (wrong turns)

- `idk{washing_machine}`, `idk{shroud_cay}`, `idk{lazy_river}` (Shroud Cay / Washing Machine, Exuma).
- `idk{the_cut}`, `idk{the_cut_lazy_river_beach}`, `idk{lazy_river_beach}`, `idk{the_cut_lazy_river}` (The Cut / Lazy River Beach, Little Exuma).
- `idk{moriah_harbour_cay_national_park}`, `idk{moriah_harbour_cay}`, `idk{moriah_harbor_cay_national_park}` (Moriah Harbour Cay National Park).
- Curaçao lead (Boka Ascension / Playa Charomba) was not the answer.

## Sources

- Wikipedia: https://en.wikipedia.org/wiki/Dean's_Blue_Hole
- Mapcarta: https://mapcarta.com/N821908154
- Atlas Obscura: https://www.atlasobscura.com/places/deans-blue-hole
- Official dive site: https://www.deansbluehole.com/about-us
- ScubaDiveIt: https://scubadiveit.com/explore-dives/deans-blue-hole
- FindTourGuide: https://www.findtourguide.com/destinations/bahamas/long-island-7247/dean's-blue-hole-7283
- Google Maps: https://www.google.com/maps/@23.10639,-75.00861,15z

## Status

- Accepted flag: `idk{Deans_Blue_Hole}` (player confirmed).
- Writeup updated. Do not publish while the event freeze is active.
