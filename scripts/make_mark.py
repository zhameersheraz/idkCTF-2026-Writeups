"""Turn the rendered idktheCTF flag tile into the site mark and icons.

Source: scripts/logo-tile.png (384x384, transparent corners, rendered from
assets/idkthectf.svg by scripts/render_logo.mjs).
Outputs:
  assets/mark.png             96x96  the flag tile, used in the header and footer
  assets/favicon.png          64x64  same tile
  assets/apple-touch-icon.png 180x180 tile on a cream ground
"""

import os

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = os.path.join(HERE, "logo-tile.png")
OUT = os.path.join(ROOT, "assets")

CREAM = (243, 238, 227, 255)


def main():
    tile = Image.open(SRC).convert("RGBA")
    tile.resize((96, 96), Image.LANCZOS).save(os.path.join(OUT, "mark.png"), optimize=True)
    tile.resize((64, 64), Image.LANCZOS).save(os.path.join(OUT, "favicon.png"), optimize=True)

    s = 180
    canvas = Image.new("RGBA", (s, s), CREAM)
    inner = int(s * 0.78)
    t = tile.resize((inner, inner), Image.LANCZOS)
    canvas.alpha_composite(t, ((s - t.width) // 2, (s - t.height) // 2))
    canvas.convert("RGB").save(os.path.join(OUT, "apple-touch-icon.png"), optimize=True)
    print("wrote mark.png, favicon.png, apple-touch-icon.png")


if __name__ == "__main__":
    main()
