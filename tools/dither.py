#!/usr/bin/env python3
"""Turn the stage photos into the images the home page uses.

Usage:  python3 tools/dither.py landscape.jpg [portrait.jpg] [site_dir]

Writes:
  assets/hero.jpg           the landscape photo, realistic, as the hero (wide screens)
  assets/hero-portrait.jpg  the portrait photo (4:5), as the hero on phones
  assets/stage-dither.png   the landscape photo, ordered-dithered (Bayer 8x8) in the TASTE
                            stage ramp, shown fixed behind the other dark sections

Needs Pillow and numpy (pip install pillow numpy).
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image

# Dark to light: house, curtain, red rug, gilt, limelight
RAMP = ["#070304", "#3A0A10", "#8E1712", "#C9A45C", "#F3E3BE"]
DITHER_WIDTH = 480      # pixels across; the page scales it up crisply (image-rendering: pixelated)
CLEAN_WIDTH = 2000
PORTRAIT_WIDTH = 1000

BAYER = np.array([
    [0, 32, 8, 40, 2, 34, 10, 42], [48, 16, 56, 24, 50, 18, 58, 26],
    [12, 44, 4, 36, 14, 46, 6, 38], [60, 28, 52, 20, 62, 30, 54, 22],
    [3, 35, 11, 43, 1, 33, 9, 41], [51, 19, 59, 27, 49, 17, 57, 25],
    [15, 47, 7, 39, 13, 45, 5, 37], [63, 31, 55, 23, 61, 29, 53, 21]]) / 64.0


def hex_rgb(h):
    h = h.lstrip("#")
    return [int(h[i:i + 2], 16) for i in (0, 2, 4)]


def dither(img):
    w = DITHER_WIDTH
    h = round(img.height * w / img.width)
    small = np.asarray(img.convert("RGB").resize((w, h), Image.LANCZOS), dtype=np.float32) / 255
    lum = small @ np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)
    # Keep the reds: a saturated red reads one step brighter than its luminance says.
    red = np.clip(small[..., 0] - small[..., 1:].max(axis=2), 0, 1)
    lum = np.clip(lum ** 1.6 + 0.45 * red, 0, 1)
    n = len(RAMP) - 1
    thr = np.tile(BAYER, (h // 8 + 1, w // 8 + 1))[:h, :w]
    idx = np.clip(np.floor(lum * n + thr), 0, n).astype(np.uint8)
    pal = np.array([hex_rgb(c) for c in RAMP], dtype=np.uint8)
    out = Image.fromarray(idx, "P")
    out.putpalette(pal.flatten().tolist())
    return out


def fit(img, width):
    img = img.convert("RGB")
    if img.width > width:
        img = img.resize((width, round(img.height * width / img.width)), Image.LANCZOS)
    return img


def main():
    args = [Path(a) for a in sys.argv[1:]]
    if not args:
        sys.exit(__doc__)
    site = Path(__file__).resolve().parent.parent
    if args[-1].is_dir():
        site = args.pop()
    land = Image.open(args[0])
    (site / "assets").mkdir(exist_ok=True)
    fit(land, CLEAN_WIDTH).save(site / "assets" / "hero.jpg", quality=78, progressive=True)
    dither(land).save(site / "assets" / "stage-dither.png")
    if len(args) > 1:
        fit(Image.open(args[1]), PORTRAIT_WIDTH).save(site / "assets" / "hero-portrait.jpg", quality=78, progressive=True)
    print("wrote", ", ".join(p.name for p in sorted((site / "assets").glob("*"))))


if __name__ == "__main__":
    main()
