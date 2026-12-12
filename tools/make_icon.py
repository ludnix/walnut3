#!/usr/bin/env python3
"""Generate the Walnut3 add-on icon (original artwork): wood tile, walnut frame, amber 'W'."""
import sys
from PIL import Image, ImageDraw, ImageFont

S = 128
wood = Image.open("theme/images/wood.png").convert("RGB")
tile = wood.crop((40, 40, 40 + S, 40 + S))
mask = Image.new("L", (S * 4, S * 4), 0)
ImageDraw.Draw(mask).rounded_rectangle((0, 0, S * 4 - 1, S * 4 - 1), radius=26 * 4, fill=255)
mask = mask.resize((S, S), Image.LANCZOS)

icon = Image.new("RGBA", (S, S), (0, 0, 0, 0))
base = Image.new("RGBA", (S, S))
base.paste(tile, (0, 0))
d = ImageDraw.Draw(base)
d.rounded_rectangle((3, 3, S - 4, S - 4), radius=23, outline=(0x8A, 0x5A, 0x12), width=6)
font = None
for path in ("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
             "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
    try:
        font = ImageFont.truetype(path, 78); break
    except OSError:
        pass
font = font or ImageFont.load_default()
bbox = d.textbbox((0, 0), "W", font=font)
x = (S - (bbox[2] - bbox[0])) / 2 - bbox[0]
y = (S - (bbox[3] - bbox[1])) / 2 - bbox[1] + 2
d.text((x + 2, y + 3), "W", font=font, fill=(0x4A, 0x2C, 0x06))      # shadow
d.text((x, y), "W", font=font, fill=(0xE1, 0x99, 0x1C))              # amber
icon.paste(base, (0, 0), mask)
out = sys.argv[1] if len(sys.argv) > 1 else "theme/icon.png"
icon.save(out)
icon.resize((48, 48), Image.LANCZOS).save(out.replace("icon.png", "icon-48.png"))
