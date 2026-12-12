#!/usr/bin/env python3
"""Generate an original, seamlessly tiling wood-grain texture (no third-party art)."""
import numpy as np
from PIL import Image, ImageFilter
import sys

W, H = 384, 256
rng = np.random.default_rng(3)
x = np.arange(W)[:, None] / W
y = np.arange(H)[None, :] / H
TAU = 2 * np.pi

def pnoise(kx, ky, octaves=4):
    """Periodic value-noise built from integer-frequency sines (tiles exactly)."""
    out = np.zeros((W, H))
    for o in range(octaves):
        for _ in range(3):
            fx, fy = rng.integers(0, kx * 2**o + 1), rng.integers(1, ky * 2**o + 1)
            out += (0.5**o) * np.sin(TAU * (fx * x + fy * y) + rng.uniform(0, TAU))
    return out / out.std()

# Grain runs horizontally: rings vary mostly with y, warped by low-frequency noise along x.
warp = 0.035 * pnoise(2, 3) + 0.01 * pnoise(6, 12)
ring = (y * 9 + warp * 9) * TAU
grain = 0.5 + 0.5 * np.sin(ring)
grain = grain**1.6
fine = pnoise(1, 60, 2) * 0.5 + pnoise(40, 90, 2) * 0.35   # fine pores / streaks
tone = 0.55 * grain + 0.10 * fine + 0.05 * pnoise(1, 4)
tone = (tone - tone.min()) / (tone.max() - tone.min())
tone = 0.55 * tone  # soften: keep grain subtle behind small text

light = np.array([0xF2, 0xD7, 0xA4], float)
dark = np.array([0xCA, 0x91, 0x4C], float)
img = light + (dark - light) * tone[..., None]
im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8).transpose(1, 0, 2))
im = im.filter(ImageFilter.GaussianBlur(0.4))
im.save(sys.argv[1] if len(sys.argv) > 1 else "wood.png")
