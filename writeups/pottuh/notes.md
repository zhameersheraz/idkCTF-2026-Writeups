# Pottuh - osint, 100 - working ledger

## 2026-12-26 - intake

- Event: idktheCTF 2026.
- Challenge: **Pottuh**, OSINT, 100 points, author Anna, 189 solves at capture.
- Description (verbatim):

      Harry Potter: oi, Ronald! Went to the park today to feel closer to my mothuh. Bet you can't find it!

- Handouts: `1.jpg` (2880x2160, park gazebo), `2.jpg` (2885x2160, flagpole base). No instance, no other files.
- Both JPEGs carry no useful EXIF (only Orientation on 2.jpg); no GPS.

## Field map

- No flag format in the dialog; the flag is the park name in `idk{...}` form.
- Clue in the photos: bronze plaque on the flagpole base in `2.jpg`.

## Reading the plaque (2.jpg)

- Crop around the flagpole base (1250,600)-(1900,900), upscale 3x, contrast + sharpness.
- Text: "This flagpole / was generously donated by / GATTO'S TIRES AND AUTO SERVICE / April 2021".
- 1.jpg: wooden gazebo, brown metal pyramid roof, red/white/blue bunting, white pedestal, green ceramic vase,
  crotons, grey bench, light blue house across the street. No park sign visible.

## Lookup attempts

### Gatto's Tires (the plaque donor)

- Gatto's Tires & Auto Service, gattos.com: "proudly serves the local Melbourne, Cocoa, Palm Bay, and
  Merritt Island, FL area" (search snippet); Modern Tire Dealer: "Melbourne, Fla.-based Gatto's Tires &
  Auto Service", third generation, six Brevard locations. So the park is in Brevard County, FL.
- gattos.com blocked by Cloudflare; local news sites (spacecoastdaily, hometownnewsbrevard, floridatoday)
  blocked or 429; Bing/Google captcha; DuckDuckGo HTML reachable through WebFetch.
- OpenStreetMap (Overpass) list of Brevard parks/gardens/memorials: 212 named features, no Potter Park,
  no Lily Park. Nominatim: Potter Park only in Davie and Sarasota; Lake Lily Park in Maitland (Orange Co).
  Lily Park is not mapped as a park in OSM.

### Title / description hint

- "Pottuh" = "Potter" in a British accent. "Harry Potter: oi, Ronald! ... feel closer to my mothuh."
  Harry's mother is Lily (Lily Potter). A park named Lily fits.

### Garden club link (the break)

- DDG query "Garden Club by the Sea" flagpole marker park returns:
  - facebook.com/districtVIoffloridafederationofgardenclubs/posts/5088338464566134/
  - facebook.com/NGCSOCIALMEDIA/videos/974554380119926/ (National Garden Clubs video, same text)
  - gardenclubbythesea.com, sbgca.org/gardenclub-by-the-sea-1
- Post snippet: "PLANT AMERICA month is proud to share the story behind the Garden Club by the Sea in
  Indialantic, Florida PLANT AMERICA $1000 Grant. The NGC Grant has allowed the club to transform their
  beloved Lily Park into a beautiful and educational park for the community and a serene location to
  honor our military." and "Again local businesses made contributions: Gatto's Tires and Auto Service
  gave them a check for a 50 foot hurricane ready flagpole, Florida Bulb and Ballast donated flood
  lights to illuminate the marker and flagpole and our local veterans group Combat Veterans Motorcycle
  Association FL 20-1 paid the costs to run electricity to both the marker ..."
- gardenclubbythesea.com/beautification: "Lily Park is a public park located at the corner of 8th Avenue
  and South Riverside Drive in Indialantic, Florida. ... It was named after Lily Givens who was an early
  member of Garden Club by the Sea."
- gardenclubbythesea.com/blue-star-memorial-byway-marker: Blue Star Memorial By-Way Marker dedicated at
  Lily Park on Veterans Day, November 11, 2021.
- indialanticliving.com/play: "Lily Park is located at 407 South Riverside Drive. Amenities include a
  6' x 6' gazebo, sidewalk from the Magnolia Pedway to the gazebo, bench, and native plants. ... The
  club installed a Blue Star Memorial Highway Marker with a lovely dedication."
- Town of Indialantic parks doc (paperzz mirror): "Lily Park: Located at 407 South Riverside Drive."

## Photo match

- gardenclubbythesea.com gazebo photo ("Photo Gazebo Before IMG_5020") = same gazebo as 1.jpg
  (brown pyramid roof, wooden posts, same bunting, flagpole behind). Side-by-side in assets/05-gazebo-match.png.
- gardenclubbythesea.com marker photos show the green "LILY PARK / Garden Club by the Sea" sign and the
  Blue Star Memorial By-Way rock in the same bed as the flagpole (2.jpg).
- Location: Lily Park, 407 South Riverside Drive (corner of 8th Ave), Indialantic, FL 32903,
  approx 28.0869, -80.5744 (Nominatim on 407 S Riverside Dr).

## Hypotheses

### H1 - the park is Lily Park, Indialantic FL (kept)

- Plaque -> Gatto's Tires (Brevard) -> District VI garden club post (Gatto's paid for the flagpole at
  Lily Park) -> Lily Park, 8th Ave & S Riverside Dr, Indialantic.
- Title/description hint agrees: Potter -> Lily (Harry's mother).
- Flag candidate: `idk{lily_park}`.

### H2 - another Brevard park (rejected)

- No other Brevard park matches the plaque + garden club post; the post names Lily Park and the marker.
- The gazebo photo on the club site matches 1.jpg.

## Decision

- Park: Lily Park, Indialantic, Florida.
- Flag candidate: `idk{lily_park}`. Alternates if the platform rejects it (in order):
  `idk{lilypark}`, `idk{Lily_Park}`, `idk{l1ly_p4rk}`, `idk{lily_park_indialantic}`.
- No solver for this challenge (no computation); evidence is the plaque crop, the garden club pages and
  the photo match.

## Status

- [x] park identified and verified against the club photos
- [x] platform submission confirmed - accepted flag `idk{lily_park}` (player, 2026-12-26)
