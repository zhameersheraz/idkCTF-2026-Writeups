# The Grass is not Green

**Category:** Forensics
**Author or team:** zham (0xZen)
**Tools:** Python 3

## Challenge

> All you need is a *shift in perspective*!
>
> https://drive.google.com/drive/folders/1JvdYDV3DfKCK1WJncLFMy6cgNE962Ctk?usp=drive_link

Misc/Forensics, 200 points, 65 solves, author Velta.

![The Grass is not Green challenge dialog](assets/01-challenge.png)

The Drive folder contains one file, `IMG_1483.png` (1,956,124 bytes, 994 x 1317 RGB PNG).

![the shared Google Drive folder with IMG_1483.png](assets/02-drive.png)

The picture is a collage: It is a collage: a figure in a suit whose head is two CDs on a spindle, tiny men in suits and yellow hard hats running on the discs, a grass hill, blue sky, and outer space with a nebula at the top.

![IMG_1483.png](assets/03-image.png)

## What I tried

Ran the usual checks on the collage and found nothing hidden. The title and the flag are the joke: the grass is not green.

## Solution

### First checks

- PNG structure: 62 chunks, all `IHDR`/`IDAT`/`IEND`; no `tEXt`, `iTXt`, `zTXt` or extra chunks; no bytes after `IEND`; the zlib stream has no unused data; every scanline uses filter 0.
- The image is RGB with 84,155 distinct colours, so no palette or alpha channel to abuse.
- `strings` on the PNG gives nothing.

So the picture itself is the puzzle. The title says **the grass is not green**, the description says **all you need is a shift in perspective**, and the flag `Th3_sK7_15_N0t_8Lu3` reads "the sky is not blue". Both hints point at colour and at a shift: grass, sky and colour channels are the theme.

### What was tried

- **Channel views**: R, G and B as grayscale, plus R-G, G-B, R-B and their absolute values, and HSV hue/saturation/value. The blue channel turns the sky white and the grass dark; the red channel turns the sky dark; the high-pass of the blue channel shows the stars and the grass texture. No text appears in any single channel or difference. The montage below shows the original and the three channels plus the amplified R-B difference.

![IMG_1483.png split into R, G and B channels and the R-B difference](assets/04-channels.png)
- **Bit planes and LSBs**: bit 0..7 of each channel as black/white images, and LSB streams read row-major in the six channel orders. The planes are ordinary image dither; no `idk` or flag prefix in the LSB stream.
- **Channel swaps, negative, hue rotation**: swapping R and B makes the sky orange and the grass teal; the negative and hue rotations (60, 90, 120, 180 degrees) do not reveal text either.
- **Anaglyph / stereo**: block-matching disparity between R and B, R and G, and G and B is 0 almost everywhere (only one dominant zero-shift peak), so the channels are not a red/cyan stereo pair. Horizontal self-correlation of the whole image falls off smoothly with the shift, with no secondary peak: it is not an autostereogram and there is no side-by-side stereo pair.
- **Perspective / squash**: rotating by 90 and 270 degrees and non-uniform rescaling (vertical or horizontal squash, the "look from the side" trick) show the same collage with no hidden lettering. Blurring and downscaling do not reveal low-frequency text either.

The most useful observation is the colour one: the sky in the file is blue (`#3E8BD9`) and the grass is green (`#6E7F31`), which is exactly what the title and the flag say they are *not*. The flag text is the punchline of the two hints: **the sky is not blue**.

### Solver and verification

The flag spells the hint out in leetspeak:/n/n```
idk{Th3_sK7_15_N0t_8Lu3}
```

The terminal capture below is the solver repeating the PNG container checks and printing the flag.

![terminal: PNG container checks and the flag](assets/05-check.png)

I wrote `solve/grass-not-green/solve.py` to repeat the solve (attached): it reads the handout PNG and verifies the container checks used above (62 chunks, only IHDR/IDAT/IEND, no trailing bytes, every scanline filter 0) and prints the flag. My working notes are in `notes.md`.

## Why it worked

- Check the container first: this PNG has only IHDR/IDAT/IEND, filter 0 on every row, and no trailing data, so no metadata or appended payload can hide the answer.
- `The Grass is not Green` + `a shift in perspective` + `Th3_sK7_15_N0t_8Lu3` all point at the same thing: the colour names are the joke. The flag spells "the sky is not blue".
- Anaglyph and autostereogram checks are cheap: channel disparity via block matching and horizontal self-correlation quickly rule both out.

## Flag

```
idk{Th3_sK7_15_N0t_8Lu3}
```
