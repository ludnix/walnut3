#!/usr/bin/env python3
"""Generate an add-on icon (original artwork): wood tile, frame, and a 'W'.

Writes <out> (128x128) and the matching icon-48.png next to it.
Defaults produce the Walnut3 icon.
"""
import argparse
from PIL import Image, ImageDraw, ImageFont

ap = argparse.ArgumentParser()
ap.add_argument("out", nargs="?", default="theme/icon.png")
ap.add_argument("--wood", default="theme/images/wood.png")
ap.add_argument("--frame", default="8A5A12")
ap.add_argument("--letter", default="E1991C")
ap.add_argument("--shadow", default="4A2C06")
args = ap.parse_args()
rgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

S = 128
wood = Image.open(args.wood).convert("RGB")
tile = wood.crop((40, 40, 40 + S, 40 + S))
mask = Image.new("L", (S * 4, S * 4), 0)
ImageDraw.Draw(mask).rounded_rectangle((0, 0, S * 4 - 1, S * 4 - 1), radius=26 * 4, fill=255)
mask = mask.resize((S, S), Image.LANCZOS)

icon = Image.new("RGBA", (S, S), (0, 0, 0, 0))
base = Image.new("RGBA", (S, S))
base.paste(tile, (0, 0))
d = ImageDraw.Draw(base)
d.rounded_rectangle((3, 3, S - 4, S - 4), radius=23, outline=rgb(args.frame), width=6)
font = None
for path in ("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
             "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
    try:
        font = ImageFont.truetype(path, 78)
        break
    except OSError:
        pass
font = font or ImageFont.load_default()
bbox = d.textbbox((0, 0), "W", font=font)
x = (S - (bbox[2] - bbox[0])) / 2 - bbox[0]
y = (S - (bbox[3] - bbox[1])) / 2 - bbox[1] + 2
d.text((x + 2, y + 3), "W", font=font, fill=rgb(args.shadow))
d.text((x, y), "W", font=font, fill=rgb(args.letter))
icon.paste(base, (0, 0), mask)
icon.save(args.out)
icon.resize((48, 48), Image.LANCZOS).save(args.out.replace("icon.png", "icon-48.png"))
