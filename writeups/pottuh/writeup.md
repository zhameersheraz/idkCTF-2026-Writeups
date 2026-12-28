# Pottuh

**Category:** OSINT
**Author or team:** zham (0xZen)
**Tools:** Web search, Google Maps

## Challenge

> Harry Potter: oi, Ronald! Went to the park today to feel closer to my mothuh. Bet you can't find it!

OSINT, 100 points, 189 solves, author Anna. Two photos: `1.jpg` (a gazebo in a small park) and `2.jpg` (a flagpole base in a flower bed).

![the Pottuh challenge dialog](assets/01-challenge.png)

## What I tried

Read both photos: a gazebo and a flagpole plaque naming Gatto's Tires. I searched the tire shop, then followed a garden club post about a donated flagpole to Lily Park and compared the gazebo.

## Solution

### Reading the photos

`1.jpg` shows a small roadside park: a wooden gazebo with a brown metal pyramid roof and red, white and blue bunting, a white concrete pedestal, a big green ceramic vase, crotons and other plants, a grey bench facing the street, and a light blue house across the road. `2.jpg` is a flagpole base set in a bed of variegated groundcover with red flowers and brick edging, with a concrete bench with a mosaic top nearby. Neither photo shows a park sign.

![handout 1.jpg: the park gazebo](assets/02-handout-1.jpg)

![handout 2.jpg: the flagpole base and flower bed](assets/03-handout-2.jpg)

The flagpole base carries a small bronze plaque. Zoomed in, it reads:

> This flagpole
> was generously donated by
> GATTO'S TIRES AND AUTO SERVICE
> April 2021

![the plaque on the flagpole base](assets/04-plaque.png)

That is the only written clue in the handout, so it is the place to start.

### Chasing Gatto's Tires

Gatto's Tires & Auto Service is a tyre and auto repair business in Brevard County, Florida: its site says it serves Melbourne, Cocoa, Palm Bay and Merritt Island, and a trade magazine piece calls it Melbourne-based with six locations. So the park should be somewhere in Brevard County.

Finding which park was harder than expected. Gatto's own website sits behind Cloudflare, the local newspapers blocked automated searches, and my first searches for "Gatto's Tires flagpole" came back empty. I also pulled every park, garden and memorial in Brevard County from OpenStreetMap: 212 names, no Potter Park, and no Lily Park either (the park is too small to be mapped there).

The title was a hint I had not used yet. "Pottuh" is "Potter" in a British accent, and the description is Harry Potter talking to Ronald. "Went to the park today to feel closer to my mothuh" then points at Harry's mother, Lily. A park named Lily would fit both the title and the line, but OpenStreetMap only had Lake Lily Park in Maitland, which is in Orange County, not Brevard.

### The garden club connection

Searching for Gatto's Tires together with "flagpole" and "garden club" finally turned up a Facebook post by District VI of Florida Federation of Garden Clubs (the same text appears on a National Garden Clubs video):

> PLANT AMERICA month is proud to share the story behind the Garden Club by the Sea in Indialantic, Florida PLANT AMERICA $1000 Grant. The NGC Grant has allowed the club to transform their beloved Lily Park into a beautiful and educational park for the community and a serene location to honor our military.
>
> Again local businesses made contributions: Gatto's Tires and Auto Service gave them a check for a 50 foot hurricane ready flagpole, Florida Bulb and Ballast donated flood lights to illuminate the marker and flagpole and our local veterans group Combat Veterans Motorcycle Association FL 20-1 paid the costs to run electricity to both the marker ...

There it is: Gatto's Tires paid for the flagpole, and the park is Lily Park. The post is at `facebook.com/districtVIoffloridafederationofgardenclubs/posts/5088338464566134/`.

The club's own site confirms the details. The beautification page says Lily Park is "a public park located at the corner of 8th Avenue and South Riverside Drive in Indialantic, Florida" and that it "was named after Lily Givens who was an early member of Garden Club by the Sea". The Blue Star page records that the club dedicated a Blue Star Memorial By-Way Marker at Lily Park on Veterans Day, 11 November 2021. The town's parks listing gives the address as 407 South Riverside Drive, Indialantic, FL 32903, and lists the amenities: a 6' x 6' gazebo, a sidewalk from the Magnolia Pedway to the gazebo, a bench, native plants, and the Blue Star Memorial Highway marker.

![Garden Club by the Sea page describing Lily Park](assets/06-gcbs-lilypark.png)

### Matching the photos to Lily Park

The club's site has a photo of the Lily Park gazebo (labelled "Photo Gazebo Before") and it is the same gazebo as in `1.jpg`: brown metal pyramid roof, wooden posts, the same red, white and blue bunting, and the flagpole behind it.

![the handout gazebo next to the Lily Park gazebo photo](assets/05-gazebo-match.png)

The park sign is the green "LILY PARK" sign with the "Garden Club by the Sea" board under it, and the Blue Star Memorial By-Way marker sits in the same flower bed as the flagpole. The plaque in `2.jpg` is on the flagpole that the garden club post says Gatto's paid for.

![Lily Park sign and Blue Star Memorial By-Way marker](assets/07-lilypark-sign.png)

So the park is Lily Park, 407 South Riverside Drive (corner of 8th Avenue), Indialantic, Florida.

### Solver and verification

The title "Pottuh" (Potter) and "feel closer to my mothuh" point at Lily, Harry Potter's mother, which matches the park's name. The flag is the park name in lower case with an underscore:

No solver for this one: the answer is the name of the park, found from the plaque and the garden club pages. My working notes are in `notes.md`.

## Why it worked

- The plaque is the pivot: "GATTO'S TIRES AND AUTO SERVICE, April 2021" puts the park in Brevard County, Florida.
- Gatto's is a local business with several shops, so the flagpole alone does not name the park; the garden club post is what connects the donation to Lily Park.
- The title and the "mothuh" line are a second, independent hint: Potter -> Lily (Harry's mother) -> Lily Park. It agreed with the plaque path.
- Small pocket parks are often missing from OpenStreetMap (Lily Park is not mapped as a park there), so a web search for the donor plus "flagpole" was more useful than a map query.
- The photos match: the gazebo, the bunting and the Blue Star marker bed at Lily Park.

## Flag

```
idk{lily_park}
```
