#!/usr/bin/env python3
"""Prepares the hero portrait from the original photo (the original is NOT kept in the repository).

- blurs the bystander in the left background so she cannot be recognised (privacy rule);
- keeps colour, applies a light warm grade that fits the site palette;
- re-encodes without EXIF/GPS metadata.

Usage:  python3 tools/portrait.py /path/to/original.jpg
Needs Pillow (pip install pillow).
"""
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter

OUT = Path(__file__).resolve().parent.parent / "assets" / "img"


def main(src: str) -> None:
    im = Image.open(src).convert("RGB")      # convert() drops EXIF
    blur = im.filter(ImageFilter.GaussianBlur(28))
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).rectangle([0, 120, 250, 640], fill=255)            # bystander area
    mask = mask.filter(ImageFilter.GaussianBlur(18))
    keep = Image.new("L", im.size, 0)
    ImageDraw.Draw(keep).polygon([(120, 390), (260, 360), (300, 960), (60, 960)], fill=255)   # subject's arm
    keep = keep.filter(ImageFilter.GaussianBlur(10))
    im = Image.composite(blur, im, ImageChops.subtract(mask, keep))

    im = ImageEnhance.Color(im).enhance(0.88)       # calmer colours next to the dark UI
    im = ImageEnhance.Contrast(im).enhance(1.06)

    im.save(OUT / "portrait.jpg", quality=84, optimize=True, progressive=True)
    im.save(OUT / "portrait.webp", quality=80)
    print("portrait.jpg / portrait.webp written to", OUT)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
