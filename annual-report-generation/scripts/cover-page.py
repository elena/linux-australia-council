#!/usr/bin/env python3
"""Generate the 2024-style dark annual report cover from scratch.

Colours, artwork, year, logo, font, and output size are configurable so the
cover can be recreated without editing the historical PDF.

Examples:

Simplest (uses defaults for artwork, year, colours, logo, font, and size):
  python3 annual-report-generation/scripts/cover-page.py assets/branding/cover-2026-generated.png

Full (all options):
  python3 annual-report-generation/scripts/cover-page.py assets/branding/cover-2026-generated.png \\
      --art 2026/assets/cover-art-2026.png \\
      --year 2026 \\
      --gradient-start '#ff714f' \\
      --gradient-end '#ffd507' \\
      --dark '#515153' \\
      --text '#ffffff' \\
      --logo assets/branding/linux-australia-logo.png \\
      --font assets/fonts/Cairo-Bold.ttf \\
      --width 1655 \\
      --height 2340

Python requirements:
  pip install numpy Pillow

System requirement:
  rsvg-convert (for the semicircle clip mask)

rsvg-convert installation:
  macOS: brew install librsvg
  Ubuntu/Debian: sudo apt install librsvg2-bin
  Fedora: sudo dnf install librsvg2-tools
  Arch: sudo pacman -S librsvg
"""

import argparse
import os
import subprocess
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

REF_W = 1655
REF_H = 2340
TOP_H = 651
ART_BOX = (165, 56, 1323, 881)  # x, y, width, height at reference size
LOGO_BOX = (273, 887, 1119, 333)
TITLE_LEFT, TITLE_TOP = 165, 1341
YEAR_LEFT, YEAR_TOP = 596, 1606
TITLE_FONT_SIZE = 215
YEAR_FONT_SIZE = 214

SVG_W = 594.984375
SVG_H = 841.5
CLIP_PATH = (
    "M 297.386719 297.371094 "
    "C 166 297.371094 59.488281 190.863281 59.488281 59.472656 "
    "L 535.285156 59.472656 "
    "C 535.285156 190.863281 428.777344 297.371094 297.386719 297.371094 Z"
)


def rgb(value):
    value = value.lstrip("#")
    return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4))


def clip_mask(size):
    with tempfile.TemporaryDirectory() as tmp:
        svg_path = Path(tmp) / "clip.svg"
        png_path = Path(tmp) / "clip.png"
        svg_path.write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{size[0]}" height="{size[1]}" '
            f'viewBox="0 0 {SVG_W} {SVG_H}">'
            f'<rect width="{SVG_W}" height="{SVG_H}" fill="black"/>'
            f'<path fill="white" d="{CLIP_PATH}"/>'
            "</svg>"
        )
        subprocess.run(
            ["rsvg-convert", "-w", str(size[0]), "-h", str(size[1]),
             "-o", str(png_path), str(svg_path)],
            check=True,
        )
        with Image.open(png_path) as im:
            return im.convert("L")


def draw_text_at_top_left(draw, text, font, left, top, fill):
    bbox = font.getbbox(text)
    draw.text((left - bbox[0], top - bbox[1]), text, font=font, fill=fill)


def generate(output, art_path, year, gradient_start, gradient_end, dark, text,
             logo_path, font_path, width, height):
    sx = width / REF_W
    sy = height / REF_H

    start = np.array(rgb(gradient_start), dtype=np.float32)
    end = np.array(rgb(gradient_end), dtype=np.float32)
    t = np.linspace(0, 1, width, dtype=np.float32)[None, :, None]
    gradient = (start * (1 - t) + end * t).astype(np.uint8)
    top = np.repeat(gradient, round(TOP_H * sy), axis=0)

    canvas = Image.new("RGBA", (width, height), rgb(dark) + (255,))
    canvas.paste(Image.fromarray(top).convert("RGBA"), (0, 0))

    ax, ay, aw, ah = ART_BOX
    art_x = round(ax * sx)
    art_y = round(ay * sy)
    art_w = round(aw * sx)
    art_h = round(ah * sy)
    art = Image.open(art_path).convert("RGBA").resize((art_w, art_h), Image.LANCZOS)
    mask = clip_mask((width, height))
    canvas.paste(art, (art_x, art_y), mask.crop((art_x, art_y, art_x + art_w, art_y + art_h)))

    lx, ly, lw, lh = LOGO_BOX
    logo = Image.open(logo_path).convert("RGBA").resize(
        (round(lw * sx), round(lh * sy)), Image.LANCZOS)
    canvas.alpha_composite(logo, (round(lx * sx), round(ly * sy)))

    draw = ImageDraw.Draw(canvas)
    fill = rgb(text) + (255,)
    title_font = ImageFont.truetype(font_path, round(TITLE_FONT_SIZE * sx))
    year_font = ImageFont.truetype(font_path, round(YEAR_FONT_SIZE * sx))
    draw_text_at_top_left(draw, "Annual Report", title_font,
                          round(TITLE_LEFT * sx), round(TITLE_TOP * sy), fill)
    draw_text_at_top_left(draw, str(year), year_font,
                          round(YEAR_LEFT * sx), round(YEAR_TOP * sy), fill)

    canvas.convert("RGB").save(output)
    print(f"Wrote {output} ({width}x{height}, year={year})")


def main():
    os.chdir(Path(__file__).resolve().parent.parent)
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("output")
    ap.add_argument("--art", default="2026/assets/cover-art-2026.png")
    ap.add_argument("--year", default="2026")
    ap.add_argument("--gradient-start", default="#ff714f")
    ap.add_argument("--gradient-end", default="#ffd507")
    ap.add_argument("--dark", default="#515153")
    ap.add_argument("--text", default="#ffffff")
    ap.add_argument("--logo", default="assets/branding/linux-australia-logo.png")
    ap.add_argument("--font", default="assets/fonts/Cairo-Bold.ttf")
    ap.add_argument("--width", type=int, default=REF_W)
    ap.add_argument("--height", type=int, default=REF_H)
    args = ap.parse_args()
    generate(args.output, args.art, args.year, args.gradient_start, args.gradient_end,
             args.dark, args.text, args.logo, args.font, args.width, args.height)


if __name__ == "__main__":
    main()
