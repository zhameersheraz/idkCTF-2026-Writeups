# fortnite world tour 1 - osint, 100 - working ledger

## 2026-12-26 - intake

- Event: idktheCTF 2026 (26-28 Dec 2026), played as zham (0xZen).
- Challenge: **fortnite world tour 1**, 100 points, author **Velta**, 130 solves at capture.
  Category not shown in the dialog; recorded as `osint` (geolocation; the CTFd listing snippet shows fortnite world tour 1 under OSINT).
- Description (verbatim):

      i really like fortnite and im trying to find really cool places around the world.
      i heard theres a place named after a fortnite location near here! can you tell me where
      i am? Flag format: idk{fortnite_location_state}

- Handout: `chall.png` (also delivered as `chall (2).png`, 1206x657 RGBA PNG, no metadata beyond
  sRGB/gAMA/pHYs, no trailing data, no EXIF). Copy in `work/fortnite-world-tour-1/art/chall.png`.
- Dialog screenshot: `writeups/fortnite-world-tour-1/assets/raw/dialog.png`.

## Reading the image

- Photo taken from a car at a parking-lot exit onto a road.
  - Right foreground: STOP sign (R1-1, white border) above a "RIGHT TURN ONLY" symbol sign (MUTCD
    R3-7R style: white rectangle, black curved arrow, ONLY), both on one post in the grass strip.
  - Right edge, cut by the frame: a black-cabinet monument/pylon sign, red face, white bold
    condensed letters **`LUCK`** (the K is cut by the right edge; the sign continues off-frame).
    Sign sits on a dark base next to a square concrete utility pole.
  - Road: two lanes, **white dashed centre/lane line** (same-direction lanes or a one-way street;
    a US two-way road would normally have a yellow centre line).
  - Across the road: continuous trimmed hedge, lawn with large spreading live-oak-type trees, a
    parking lot with several cars (white hatchback, dark sedan), a building with a red sign and
    a white vertical pylon sign in the distance.
  - On the road: a white pickup/SUV with blue horizontal stripes (blurred, company/police livery?).
- Vegetation (live oaks, lush lawn, trimmed hedge), square concrete utility pole and sign styles
  read as **US South / Gulf Coast** (FL, GA, AL, MS, LA, TX, Carolinas). Not proof.

## Working hypothesis

- `LUCK...` on a red sign -> Fortnite named location **Lucky Landing** (Chapter 1 Season 3,
  added 1 Mar 2018; returned in OG Season 3, 2025).
- So the place named after the Fortnite location is some real-world **"Lucky Landing"**
  (or "Lucky's Landing"), and the flag is almost certainly
  `idk{lucky_landing_<state>}` (lowercase, underscores, full US state name, same style as
  other flags in this event).

## What was checked (and what it gave)

### Candidate real "Lucky Landing" places (US)

Google Maps, US-wide search (scrolled to end of list, 2026-12-26):

| Place | Where | Notes |
|---|---|---|
| Lucky Landing (business, **permanently closed**) | 5675 Timuquana Rd, Jacksonville, FL 32210 | "Gambling house" / general merchandise; LLC registered 2018-04-19 (Sunbiz L18000099398), i.e. right after Fortnite's Lucky Landing. Building is a red metal building with white **LUCKY LANDING** fascia + "Tasty" restaurant sign (Google Maps photos). Checked May 2019 Street View: wide 5-lane Timuquana Rd, big asphalt lot, plaza pole sign says "Rose's Coin Laundry / Inspiring Minds Learning Center", tenant panel "Lucky Landing" is red text on white. Does NOT match the handout (narrow road, live-oak lot across, red cabinet sign with white letters). |
| Lucky Landing Boat Launch / Bait Shop & RV Park | 400 Lucky Landing Rd, Atkins, AR 72823 | Rural lakeside (Arkansas River / Lake Atkins), campground under trees. Street View (2026) shows rural road, no plaza, no red LUCKY sign. No match. |
| Lucky Landing (neighbourhood) + Lucky Landing Marina and Seaplane Base (06B) | Glenburn / Bangor, ME (Pushaw Lake, Luckeys Landing Rd) | Only **GNIS populated place** named "Lucky Landing" (Penobscot Co., ME) and only Wikipedia article. Rural lake community; **no Street View** at the marina; Google Maps has no photos of a sign. Does not look like the photo (no commercial plaza), but cannot be visually ruled out from Street View. |
| Lucky Landing Casino's | 840 N Garfield Ave, Pierre, SD 57501 (also Miller, SD) | Low building on the plains; no live oaks. No match. |
| Lucky's Landing Slots & Video Poker (gaming lounges, luckyslanding.com) | Decatur, Galesburg, Jacksonville IL, Pekin, Pontiac, Tilton, Charleston, Creve Coeur (IL) | Logo is a poker chip with red script "Lucky's" + "LANDING" (not the bold condensed white-on-red of the handout). Tilton (2101 Georgetown Rd) and Decatur (2553 N 22nd St) Street View checked: highway/rural strips, no match. |
| Lucky's Landing MX Park (permanently closed) | Millsap, TX (32.6641, -98.0383, off I-20) | No Street View at the pin. Motocross park, rural. Low priority. |
| Lucky Landing at Blue Ridge Mountain Club (rental), Lucky Landing - 4BR holiday home (MA), Lucky Landing's (Jupiter FL), Lucky Landing (Delray Beach FL), Lucky's Landing Cottage (Waveland MS), Lucky's Landing (Summerland Key FL mobile home park, 133 Barry Ave), Lucky's Landing House (Bloomington IN), Lucky landing food bank (1230 Menlo Ave Ste 100, Los Angeles CA), Lucky Landings Guide Service (CA/OR) | various | All rentals / houses / food bank; Street View checked for Summerland Key (residential Keys street, palms) and LA food bank (urban apartments): no match. |
| Lucky Landing Drive | Wilmer, TX 75172 (Dallas Co.) | Street in a new residential subdivision; same subdivision also has **Pleasant Park Drive** (another Fortnite POI name) among tree-named streets. No commercial plaza, no red sign; Street View is new-build houses on the plains. Low priority. |
| Lucky Landing Road | Atkins, AR (see boat launch) | Rural. |

- **GNIS / National Map Gazetteer** (USGS `carto.nationalmap.gov/arcgis/rest/services/geonames/MapServer`,
  layers 0-14): only `Lucky Landing` = Populated Place, Penobscot Co., **Maine**; `Lucky Shot Landing` = AK.
- **OpenStreetMap / Nominatim / Overpass**: US features named Lucky Landing: Glenburn ME
  neighbourhood + marina, Atkins AR road, Wilmer TX road. Nothing else worldwide.
- **Apple Maps** (`maps.apple.com/?q=Lucky+Landing&ll=...`): many extra "Lucky Landing" hits, all
  rural parcels / vacation houses, e.g. Lebanon KS (150 Rd), Sanger CA (Trimmer Springs Rd),
  Black Canyon City AZ, Willard NM, Gladstone VA, Campbellsville KY, Sutton WV, Bowie MD
  (11904 Proctor Ct), Felton DE, Trenton NJ, Madison NY, Bellefonte PA, Marengo OH, Indianapolis
  IN (Coffin Golf Club), Mount Pulaski IL, Saint Louis MI, Stevens Point WI, Pierz MN, Nevada IA,
  Broken Bow NE, Little River KS, Pierre SD, McClusky ND, Lewistown MT, Casper WY, Lake George CO,
  Mount Pleasant UT, Austin NV, Clayton ID, Prineville OR, Snoqualmie Pass WA, Orlando FL
  (1503 43rd St = a house, checked), Santa Anna TX, Jeffersonville GA, Maplesville AL,
  Cottonport LA, Carthage MS, Sanford NC, Columbia SC, North Little Rock AR, Oklahoma City OK,
  Russellville MO, Murfreesboro TN. None is a commercial plaza with a red sign.
- **Google Maps scans**: "Lucky Landing" scrolled to end over the whole US; over Florida (zoom 7),
  every US state (zoom state-level), 40+ Southern/tourist towns, and over UK, Australia, NZ,
  India, South Africa, Nigeria, Kenya, Canada, Philippines, Singapore, Malaysia, Mexico, Brazil,
  Jamaica, Bahamas, Puerto Rico, Trinidad. Only the US entries above. Also searched "Lucky Landing
  Plaza / Shopping Center / Center / Square / Village", "Lucky Landing Drive/Road/Street/Lane/
  Avenue/Court": nothing new.
- **Web search** (Startpage, Yahoo, DuckDuckGo lite, Marginalia, Brave): no real US "Lucky
  Landing" plaza/business with a red sign; only Fortnite, rentals, the Atkins boat launch, the
  Jacksonville closed business, the SD casino, the IL gaming lounges, the TX MX park.
- **Reverse image search**: Google Lens blocked (sorry/captcha), Bing visual search only
  recognised "stop sign / right turn only / red sign with white text", Yandex returned only
  generic stop-sign photos (image not indexed on the web). Not a published photo.

## Dead ends / wrong assumptions to avoid

- Not the Jacksonville FL "Lucky Landing" (road too wide, no red cabinet sign; 2019 Street View
  checked at the building, plaza sign and parking-lot exits).
- Not Atkins AR, not Glenburn ME marina (rural, no plaza / no Street View), not Pierre/Miller SD,
  not Tilton/Decatur IL, not Summerland Key FL, not LA food bank, not Wilmer TX subdivision.
- "Lucky Landing" is not a Google/Apple/OSM/GNIS place in any other state or country.

## Open leads / next steps

1. **Re-read the sign**: the visible letters are `LUCK` (cut at the right edge). It may be
   `LUCKY LANDING`, `LUCKY'S ...`, `LUCKY 7`, etc. If it is not Lucky Landing, the Fortnite POI
   could still be Lucky Landing (hint) while the photographed plaza is a different "Lucky..."
   business. Consider that the sign could be a plaza pylon panel, not the business itself.
2. **Treat the photo as a Street View / dashcam frame**: white dashed centre line + STOP +
   RIGHT TURN ONLY + concrete pole + live oaks + one-way 2-lane road suggests a **one-way street**
   at the edge of a Southern US downtown (e.g. Savannah GA, Charleston SC, New Orleans LA,
   Mobile AL, Tallahassee/Gainesville/Ocala/Lakeland FL, Houston TX ...). A "Lucky Landing"
   sign may be a newer/renamed place not in Google Maps; try local news / Facebook / Instagram /
   OpenStreetMap notes / county property records for "Lucky Landing" in those cities.
3. **Try harder reverse image search** with a public image URL (Yandex/Google Lens/Bing
   "Pages with this image") if the image turns out to be indexed; upload the right-half crop
   (`out/crop_right_half.png`, `out/crop_sign_only.png` already prepared).
4. **Check the Fortnite world tour series pattern**: if the player can see other challenges in the
   series ("fortnite world tour 2/3..."), their places/states may reveal the naming convention
   (e.g. full state name vs abbreviation, lowercase, `lucky_landing` vs `lucky's_landing`).
5. **Most likely flag shapes** (unverified!): `idk{lucky_landing_<state>}` with state one of
   `florida`, `maine`, `arkansas`, `texas`, `north_carolina`, `south_dakota`, `illinois`,
   `mississippi`, `massachusetts`, `california`, `indiana`. The photo's vegetation points to a
   Southern state (Florida / Georgia / Alabama / Louisiana / Texas / Carolinas); the only Southern
   commercial "Lucky Landing" found is Jacksonville, FL, but the photo does not match it.
6. No flag has been verified. Do NOT submit a guess without a photo/location match.

## Files

- `work/fortnite-world-tour-1/art/chall.png` - handout copy.
- `work/fortnite-world-tour-1/out/` - crops and zooms (`crop_sign.png`, `sign_full.png`,
  `signs_zoom.png`, `suv_big.png`, `truck_zoom.png`, `left_trees.png`, `road_full.png`,
  `bg_building.png`, `crop_right_half.png`, `crop_sign_only.png`) and all Google Street View /
  Google Maps / Apple Maps captures (`gsv_jax*.png`, `gsv_me_*.png`, `gsv_atk_*.png`,
  `gsv_sk_*.png`, `gsv_tx_*.png`, `gsv_il_*.png`, `gsv_decatur_*.png`, `gmaps_*.png`,
  `apple_ll.png`, `yandex1.png`, `bing_lens1.png`, `lens1.png` ...).
- `work/fortnite-world-tour-1/scr/` - helper scripts:
  - `gsv_shot.mjs` - open a URL (Google Maps Street View pano / Maps place) in headless Chromium
    and screenshot it.
  - `gmaps_states.mjs` - Google Maps search "Lucky Landing <place>" for a list of places, prints
    the top result names.
  - `gmaps_scroll.mjs` - Google Maps search for a query at a viewport (`lat,lng,zoom`), scrolls the
    results feed and prints names/details.
  - `lens.mjs` - Google Lens upload attempt (blocked by Google captcha).
- `work/fortnite-world-tour-1/data/luckys/` - photos/logo downloaded from luckyslanding.com (IL
  gaming lounges) to compare signage.
- `writeups/fortnite-world-tour-1/assets/raw/` - original dialog screenshot and handout.

## 2026-12-27 - second pass (deep re-check, still no visual match)

Re-ran the "Lucky Landing" search much more broadly than the first pass, because the first pass's
Google Maps viewport was silently geo-biased to the Philippines (IP-based) and single-result queries
jumped straight to the Atkins AR place page.

- Google Maps "Lucky Landing <city>" (city in the query text, so bias actually applies) for ~160
  Southern / Florida / Gulf / Atlantic-coast cities and towns (Jacksonville, Orange Park, Mandarin,
  Gainesville, Ocala, Tallahassee, Pensacola, Panama City, Destin, Mobile, Daphne, Foley, Gulf Shores,
  Biloxi, Gulfport, New Orleans, Baton Rouge, Lafayette, Lake Charles, Houston, Dallas, San Antonio,
  Austin, Corpus Christi, Savannah, Brunswick, Valdosta, Macon, Columbus, Augusta, Athens, Charleston,
  Columbia, Greenville, Myrtle Beach, Charlotte, Raleigh, Wilmington, Fayetteville, Jacksonville NC,
  New Bern, Morehead City, Nashville, Knoxville, Chattanooga, Louisville, Lexington, Richmond, Norfolk,
  Virginia Beach, ... plus ~60 small Florida towns and 25 Southern lakes: Lake Martin, Eufaula,
  Cumberland, Lanier, Hartwell, Murray, Marion, Norman, Wylie, Guntersville, Jordan, Tuscaloosa,
  Seminole, Talquin, Okeechobee, ...). Result: no "Lucky Landing" business anywhere in the South
  except the known permanently-closed Jacksonville FL one (Tasty Lucky Landing, 5675 Timuquana Rd).
- Google Maps spelling/category variants: "Lucky's Landing", "Luckey Landing", "Luckie Landing",
  "Luck Landing", "Lucky Landing restaurant/bar/buffet/seafood/cafe/venue/event center/hall/
  apartments/marina/park/Chinese" in US and per-state; street suffixes "Lucky Landing Dr/Rd/Ln/Way/
  Ct/Cir/Blvd/St"; Canada (ON/QC/BC/AB/NS/NB), Australia (QLD/NSW/VIC/SA/WA/TAS/NT), NZ, South Africa,
  Puerto Rico, USVI, Guam, Hawaii, Bahamas, Jamaica: nothing matching.
- USGS GNIS (all 15 layers, gaz_name LIKE '%Lucky%Landing%' / '%Luck%Landing%'): only Lucky Landing
  (Populated Place, Penobscot ME) and Lucky Shot Landing (AK). OSM Overpass (US, regex Lucky.{0,3}Landing):
  only Glenburn ME neighbourhood+marina, Atkins AR road, Wilmer TX road (same 4 as before).
- Web: DuckDuckGo/Google News RSS/Bing Images for "Lucky Landing" + restaurant/bar/venue/grill/menu/
  openings/Chinese/subdivision/apartments/church/salon/LLC/bizapedia/site:facebook.com/site:yelp.com/
  site:instagram.com. New leads found and checked: Lucky Landing Gameroom (new Facebook page, no public
  location), K.B.H. Lucky Landing (Apollo PA, 2018, not on Maps, no matching scene), LUCKY LANDING LLC
  Cedar Island NC (filed 2026-11-23, rural marsh island), Lucky Landing Stream Mitigation Bank (rural
  conservation bank), Lucky Landing (Iberville Parish LA river landing, aka Lucky Plantation Landing),
  Lucky Landing Ranch (Belton TX, private 10-acre ranch), Lucky Landing Restaurant (Freyming-Merlebach,
  France), Lucky landing (Simi Valley CA drone-inspection business), Lucky Landing (LA food bank).
  None is a Southern commercial plaza with a red "LUCK..." monument sign.
- Jacksonville FL re-checked on the 2025 Street View (Apr 2025): the red metal plaza at 5644/5675
  Timuquana Rd now shows Sandy's Nails / Coin Laundry; the road is a 4-5 lane divided road with a
  centre turn lane. The handout (2-lane road, white dashed centre line, STOP + RIGHT TURN ONLY,
  big lawn with live oaks across) cannot be Timuquana Rd. Still ruled out.
- Image re-inspected at high zoom: sign letters are white bold condensed rounded caps "LUCK" starting
  at the left edge of a black-framed red lightbox cabinet (so the name starts with LUCK, cut by the
  right frame edge). White pickup = white pickup/SUV with blue horizontal body stripe + dark blue
  roof band (looks like a light bar -> possible police/sheriff/company truck). White hatchback across
  the street = Hyundai Ioniq-like. No readable plates, no readable background signs (white pylon +
  red building sign across the street are too low-res), no EXIF (1206x657 RGBA PNG, sRGB/gAMA/pHYs).
- Reverse image: TinEye blocked by Cloudflare, Google Lens/Images blocked by captcha from this IP,
  Bing visual search generic (previous pass). Photo is most likely original / not web-indexed.

Status: still UNSOLVED. Leading hypothesis unchanged: Fortnite POI = Lucky Landing, flag shape
idk{lucky_landing_<state>}; most plausible state from vegetation + the only real post-2018
"Lucky Landing" business in the South = Florida, but the photo does not match the Jacksonville site,
so it stays a guess.

## 2026-12-27 - solved: Lucky Strike Boca Raton -> Paradise Palms, Boca Raton, Florida

- Player supplied the resolution and the flag: **`idk{Paradise_Palms_Florida}`**. The anchor is
  **Lucky Strike Boca Raton**, 21046 Commercial Trail, Boca Raton, FL 33486 (26.364342, -80.125305),
  and the place named after a Fortnite location is the **Paradise Palms** neighbourhood in Boca Raton
  (26.353411, -80.126155), 1.2 km south of the bowling alley.
- The sign reading in the first two passes was wrong. `LUCK...` is **`LUCKY STRIKE`** (white bold
  condensed caps on a red cabinet, the bowling chain's logo), not `Lucky Landing`. That is why every
  real-world Lucky Landing in the US failed to match the photo.
- Verification of the photo location:
  - Lucky Strike's own location page gives the address 21046 Commercial Trail, Boca Raton, FL 33486
    (`luckystrikeent.com/location/lucky-strike-boca-raton`).
  - Google Street View at the plaza exit onto Commercial Trail (26.36485, -80.12510, capture Dec 2026)
    shows the red LUCKY STRIKE cabinet sign on its black base in the grass strip in front of the hedge,
    with the back of the STOP sign post right beside it. The challenge photo is that exit seen from the
    car: STOP + RIGHT TURN ONLY sign on the post, the red sign cut off after `LUCK` at the right edge.
  - Looking out from the same exit across Commercial Trail: lawn with live oaks, parking lot with cars,
    the white RBC Wealth Management building, and the red sign plus white pylon in the distance
    to the left. These are the background elements of the handout photo.
- Verification of the answer place:
  - Google Maps directions Lucky Strike Boca Raton -> Paradise Palms: 1.0 mile (1.6 km), 4 minutes by
    road; straight-line distance 1.2 km south. Paradise Palms sits just north of W Palmetto Park Rd,
    west of S Military Trail (N/S Conference Dr, Bonnie St, Sharon St, Denny Ct, Paulus Ct).
  - `paradisepalmsboca.com`: "Paradise Palms, a quiet residential neighborhood with a hometown feel in
    the heart of Boca Raton, is surrounded on two sides by Cypress Knee Slough Preserve..." and the
    history section: early 1960s, Dr. Ira Lee "Doc" Eshleman, homes for members of Bible town (now
    Boca Raton Community Church), streets named after his children Sharon, Bonnie, Dennis and Paul,
    Conference Drive from the Boca Raton Bible Conference Grounds.
  - Fortnite Wiki (`fortnite.weirdgloop.org/w/Paradise_Palms`): a Named Location in Fortnite Battle
    Royale, Fortnite Reload and Fortnite OG, a big desert resort with modern mansions; introduced in
    Chapter 1 Season 5.
- Flag format `idk{fortnite_location_state}` -> `idk{Paradise_Palms_Florida}`.
- Write-up: `writeups/fortnite-world-tour-1/Fortnite-World-Tour-1.md` (assets 01-11). Ledger copied to
  `writeups/fortnite-world-tour-1/notes.md`.
