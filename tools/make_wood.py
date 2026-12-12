#!/usr/bin/env python3
"""Generate an original, seamlessly tiling wood-grain texture (no third-party art)."""
import numpy as np
from PIL import Image, ImageFilter
import argparse

ap = argparse.ArgumentParser()
ap.add_argument("out", nargs="?", default="wood.png")
ap.add_argument("--light", default="EEDCA8")
ap.add_argument("--dark", default="C49A52")
ap.add_argument("--gamma", type=float, default=1.0, help="<1 pushes toward the dark colour")
ap.add_argument("--contrast", type=float, default=0.55, help="grain contrast 0..1 (softened by default)")
ap.add_argument("--style", choices=["soft", "walnut"], default="soft",
                help="soft: broad low-contrast grain (UI-friendly); walnut: fine pores, thin ring lines, figure")
ap.add_argument("--mid", default=None, help="middle colour stop (walnut style)")
ap.add_argument("--seed", type=int, default=3)
args = ap.parse_args()
hx = lambda h: np.array([int(h[i:i+2], 16) for i in (0, 2, 4)], float)

W, H = (512, 384) if args.style == "walnut" else (384, 256)
rng = np.random.default_rng(args.seed)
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

def walnut_tone():
    """Fine horizontal pores, thin dark ring lines, and a swirling cathedral figure."""
    bump = lambda cx, cy, wx, wy: np.exp((np.cos(TAU * (x - cx)) - 1) / wx + (np.cos(TAU * (y - cy)) - 1) / wy)
    fig = bump(0.58, 0.42, 0.16, 0.08)                      # where the grain bends and converges
    swirl = 0.045 * fig * np.sin(TAU * (x * 3.0 + y * 1.0))
    # ring spacing drifts slowly with height so lines bunch and spread like real growth rings
    drift = 0.020 * pnoise(1, 5, 2)
    warp = 0.006 * pnoise(2, 3) + 0.003 * pnoise(5, 9) + swirl + 0.045 * fig + drift
    phase = (y * 54 + warp * 54) * TAU
    rings = 0.5 + 0.5 * np.sin(phase + 0.7 * np.sin(phase * 0.31 + pnoise(1, 4, 2) * 0.6))
    thin = rings ** 5                                       # thin dark ring lines
    streak = 0.5 + 0.5 * np.sin((y * 230 + warp * 230 + pnoise(1, 3) * 0.5) * TAU)
    pores = pnoise(40, 260, 2) * 0.6 + pnoise(90, 330, 1) * 0.4   # short horizontal pore dashes
    t = 0.40 * thin + 0.14 * streak + 0.10 * pores + 0.05 * pnoise(1, 8) - 0.34 * fig
    t = (t - t.min()) / (t.max() - t.min())
    return t


# Grain runs horizontally: rings vary mostly with y, warped by low-frequency noise along x.
warp = 0.035 * pnoise(2, 3) + 0.01 * pnoise(6, 12)
ring = (y * 9 + warp * 9) * TAU
grain = 0.5 + 0.5 * np.sin(ring)
grain = grain**1.6
fine = pnoise(1, 60, 2) * 0.5 + pnoise(40, 90, 2) * 0.35   # fine pores / streaks
tone = 0.55 * grain + 0.10 * fine + 0.05 * pnoise(1, 4)
tone = (tone - tone.min()) / (tone.max() - tone.min())
tone = args.contrast * tone  # soften: keep grain subtle behind small text

if args.style == "walnut":
    t = walnut_tone() ** args.gamma
    t = 0.5 + (t - 0.5) * (args.contrast / 0.55)            # --contrast 0.55 leaves it as designed
    t = np.clip(t, 0, 1)
    stops = [hx(args.light), hx(args.mid or args.dark), hx(args.dark)]
    img = np.stack([np.interp(t, [0, 0.5, 1], [c[i] for c in stops]) for i in range(3)], axis=-1)
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8).transpose(1, 0, 2))
    im = im.filter(ImageFilter.GaussianBlur(0.5))
    im.save(args.out)
    raise SystemExit(0)

light = hx(args.light)
dark = hx(args.dark)
tone = tone ** args.gamma
img = light + (dark - light) * tone[..., None]
im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8).transpose(1, 0, 2))
im = im.filter(ImageFilter.GaussianBlur(0.4))
im.save(args.out)
