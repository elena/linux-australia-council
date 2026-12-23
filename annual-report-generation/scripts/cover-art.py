#!/usr/bin/env python3
"""Generate cover-art-2026.png: spectrum-gradient, semi-transparent bubbles.

Combines the random bubble feel of earlier Linux Australia cover artwork with
dot-ring motifs from the Linux Australia logo, using a broad HSV colour
range and soft radial gradients. Reproducible via --seed.

Examples:

Simplest (uses defaults):
  python3 annual-report-generation/scripts/cover-art.py --output 2026/assets/cover-art-2026.png

Full (all options, fixed central Tux layout):
  python3 annual-report-generation/scripts/cover-art.py --output 2026/assets/cover-art-2026.png \\
      --seed 2026 --width 1642 --height 1095 --bubbles 45 --saturation 0.7 \\
      --tux 3 --tux-svg assets/branding/tux.svg --tux-bubbles --tux-size 2.0 \\
      --tux-alpha 0.5 --tux-central --tux-coat-light 0.95 \\
      --tux-random-rotation --tux-saturation 0.12 --tux-seed 42

For random positions, sizes, and rotations, add --tux-random-layout; it overrides
--tux-size, --tux-central, and --tux-random-rotation.

Official Tux artwork: assets/branding/tux.svg from Wikimedia Commons
(File:Tux.svg). Pass --tux-svg assets/branding/tux.svg to recolour and use it;
add --tux-bubbles to fill the body with desaturated bubble gradients instead.
Both official-Tux modes require rsvg-convert.
"""

import argparse
import io
import math
import os
import random
import re
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw


def hsv(h, s, v):
    h = (h % 360) / 60.0
    i = int(h) % 6
    f = h - int(h)
    p = v * (1 - s)
    q = v * (1 - f * s)
    t = v * (1 - (1 - f) * s)
    r, g, b = [(v, t, p), (q, v, p), (p, v, t), (p, q, v), (t, p, v), (v, p, q)][i]
    return np.array([r, g, b], dtype=np.float32)


def rgb_to_hsv(rgb):
    r, g, b = rgb
    maxc = max(rgb)
    minc = min(rgb)
    delta = maxc - minc
    if delta == 0:
        h = 0.0
    elif maxc == r:
        h = ((g - b) / delta) % 6
    elif maxc == g:
        h = (b - r) / delta + 2
    else:
        h = (r - g) / delta + 4
    return h * 60, (0 if maxc == 0 else delta / maxc), maxc


def recolour_svg(svg_text, body_rgb, saturation):
    """Remap Tux's greys to a body colour ramp and orange to muted orange."""
    def repl(m):
        hexv = m.group(0)[1:]
        rgb = tuple(int(hexv[i:i + 2], 16) / 255 for i in (0, 2, 4))
        h, s, v = rgb_to_hsv(rgb)
        if 15 <= h <= 65 and s > 0.25 and v > 0.05:
            new = hsv(35, min(1.0, s * 0.55 * saturation), v)
        elif v >= 0.75:
            new = tuple(0.97 + 0.03 * c for c in body_rgb)
        else:
            t = min(v / 0.75, 1.0)
            dark = body_rgb * 0.38
            light = body_rgb * 0.75 + 0.25
            new = tuple(dark * (1 - t) + light * t)
        return '#%02x%02x%02x' % tuple(
            int(round(max(0, min(1, c)) * 255)) for c in new)

    return re.sub(r'#[0-9a-fA-F]{6}', repl, svg_text)


def official_tux_sprite(svg_text, size, body_rgb, saturation):
    """Render the official Tux SVG, recoloured, using rsvg-convert."""
    recoloured = recolour_svg(svg_text, body_rgb, saturation)
    render_w = size * 4
    render_h = round(render_w * 256 / 216)
    result = subprocess.run(
        ["rsvg-convert", "-w", str(render_w), "-h", str(render_h)],
        input=recoloured.encode(), capture_output=True, check=True)
    with Image.open(io.BytesIO(result.stdout)) as im:
        sprite = im.convert("RGBA")
    sprite = sprite.resize((size, round(size * 256 / 216)), Image.LANCZOS)
    sprite.putalpha(sprite.getchannel("A").point(lambda a: int(a * 0.92)))
    return sprite


def rgb_to_hsv_arr(arr):
    r, g, b = arr[..., 0], arr[..., 1], arr[..., 2]
    maxc = arr.max(-1)
    minc = arr.min(-1)
    delta = maxc - minc
    s = np.where(maxc > 0, delta / np.maximum(maxc, 1e-6), 0)
    h = np.zeros_like(maxc)
    mask = delta > 1e-6
    idx = mask & (maxc == r)
    h[idx] = ((g - b)[idx] / delta[idx]) % 6
    idx = mask & (maxc == g)
    h[idx] = (b - r)[idx] / delta[idx] + 2
    idx = mask & (maxc == b)
    h[idx] = (r - g)[idx] / delta[idx] + 4
    return h * 60, s, maxc


def bubble_texture(w, h, seed=2026, sat=0.3):
    """Small desaturated spectrum-gradient bubble texture, upscaled smoothly."""
    tw = th = 64
    rng = random.Random(seed)
    canvas = np.zeros((th, tw, 3), dtype=np.float32)
    for y in range(th):
        for x in range(tw):
            hue = (180 + 200 * x / tw + 120 * y / th) % 360
            canvas[y, x] = hsv(hue, sat, 1.0)
    for _ in range(14):
        cx = rng.uniform(0, tw)
        cy = rng.uniform(0, th)
        r = rng.uniform(8, 24)
        hue = rng.uniform(0, 360)
        hue2 = (hue + rng.uniform(35, 90)) % 360
        alpha = rng.uniform(0.45, 0.75)
        x0, x1 = max(0, int(cx - r - 2)), min(tw, int(cx + r + 3))
        y0, y1 = max(0, int(cy - r - 2)), min(th, int(cy + r + 3))
        if x0 >= x1 or y0 >= y1:
            continue
        ys, xs = np.ogrid[y0:y1, x0:x1]
        dist = np.sqrt((xs - cx) ** 2 + (ys - cy) ** 2) / r
        mask = dist <= 1.0
        a = alpha * np.clip(1 - dist**2, 0, 1) ** 0.6 * mask
        c0 = hsv(hue, sat, 1.0)
        c1 = hsv(hue2, sat, 1.0)
        t = np.clip(dist, 0, 1)[..., None]
        col = c0 * (1 - t) + c1 * t
        hx, hy = cx - 0.35 * r, cy - 0.35 * r
        ha = 0.6 * np.exp(-(((xs - hx) ** 2 + (ys - hy) ** 2) / (0.18 * r) ** 2)) * mask
        region = canvas[y0:y1, x0:x1]
        a3 = a[..., None]
        region[:] = region * (1 - a3) + col * a3
        region[:] = region * (1 - ha[..., None]) + ha[..., None]
    img = Image.fromarray((np.clip(canvas, 0, 1) * 255).astype(np.uint8))
    return np.asarray(img.resize((w, h), Image.BICUBIC), dtype=np.float32) / 255


def bubble_tux_sprite(svg_text, size, seed=2026, coat_light=0.78, saturation=0.3):
    """Official Tux with the black body replaced by desaturated bubble gradients."""
    render_w = size * 4
    render_h = round(render_w * 256 / 216)
    result = subprocess.run(
        ["rsvg-convert", "-w", str(render_w), "-h", str(render_h)],
        input=svg_text.encode(), capture_output=True, check=True)
    with Image.open(io.BytesIO(result.stdout)) as im:
        sprite = im.convert("RGBA")
    arr = np.asarray(sprite, dtype=np.float32) / 255
    rgb = arr[..., :3]
    alpha = arr[..., 3]
    h, s, v = rgb_to_hsv_arr(rgb)
    H, W = v.shape
    yy, xx = np.mgrid[0:H, 0:W]
    xn = xx / W
    yn = yy / H
    # Eye regions of the official Tux layout; neutral blacks there stay greyscale.
    eye = (((xn > 0.30) & (xn < 0.47)) | ((xn > 0.53) & (xn < 0.70))) \
        & (yn > 0.12) & (yn < 0.26)
    orange = (h >= 15) & (h <= 65) & (s > 0.25) & (v > 0.05)
    white = (~orange) & (v >= 0.75)
    dark = (~orange) & (~white) & (alpha > 0)
    eyes = dark & eye & (s < 0.1)
    body = dark & ~eyes

    tex = bubble_texture(W, H, seed, sat=saturation)
    out = np.ones_like(rgb)
    vv = v[orange][:, None]
    out[orange] = vv + (rgb[orange] - vv) * saturation * 0.4  # desaturate beak/feet
    shade = coat_light + (1 - coat_light) * np.clip(v / 0.75, 0, 1)
    out[body] = tex[body] * shade[body, None]
    out[eyes] = np.stack([v[eyes] * 0.9, v[eyes] * 0.9, v[eyes] * 0.95], axis=-1)
    other = ~(orange | white | dark)
    out[other] = rgb[other]
    rgba = np.dstack([np.clip(out, 0, 1), alpha])
    sprite = Image.fromarray((rgba * 255).astype(np.uint8))
    return sprite.resize((size, round(size * 256 / 216)), Image.LANCZOS)


def composite_sprite(base, sprite, x, y):
    """Alpha-composite a sprite, cropping it at the canvas edges if needed."""
    left = max(0, x)
    top = max(0, y)
    right = min(base.width, x + sprite.width)
    bottom = min(base.height, y + sprite.height)
    if left >= right or top >= bottom:
        return
    crop = sprite.crop((left - x, top - y, right - x, bottom - y))
    base.alpha_composite(crop, (left, top))


def tux_sprite(size, body_rgb, belly_rgb, beak_rgb, alpha=225):
    """Draw a simple front-facing Tux-like penguin as an RGBA sprite."""
    scale = 4
    w = size * scale
    h = int(size * 1.2) * scale
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    def col(rgb, a=alpha):
        return tuple(int(max(0, min(1, c)) * 255) for c in rgb) + (a,)

    def ellipse(x0, y0, x1, y1, fill):
        d.ellipse([x0 * w, y0 * h, x1 * w, y1 * h], fill=fill)

    body = col(body_rgb)
    belly = col(belly_rgb)
    beak = col(beak_rgb)
    dark = col((0.12, 0.12, 0.16))
    white = col((1.0, 1.0, 1.0))

    ellipse(0.22, 0.93, 0.46, 1.00, beak)  # feet
    ellipse(0.54, 0.93, 0.78, 1.00, beak)
    ellipse(0.02, 0.42, 0.22, 0.82, body)  # flippers
    ellipse(0.78, 0.42, 0.98, 0.82, body)
    ellipse(0.14, 0.22, 0.86, 0.96, body)  # body
    ellipse(0.26, 0.02, 0.74, 0.42, body)  # head
    ellipse(0.30, 0.36, 0.70, 0.90, belly)  # belly
    ellipse(0.30, 0.10, 0.48, 0.30, white)  # eye patches
    ellipse(0.52, 0.10, 0.70, 0.30, white)
    ellipse(0.37, 0.16, 0.44, 0.24, dark)  # pupils
    ellipse(0.56, 0.16, 0.63, 0.24, dark)
    ellipse(0.42, 0.25, 0.58, 0.36, beak)  # beak

    return img.resize((size, int(size * 1.2)), Image.LANCZOS)


def main():
    os.chdir(Path(__file__).resolve().parent.parent)
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--output", default="2026/assets/cover-art-2026.png")
    ap.add_argument("--seed", type=int, default=2026)
    ap.add_argument("--width", type=int, default=1642)
    ap.add_argument("--height", type=int, default=1095)
    ap.add_argument("--bubbles", type=int, default=90)
    ap.add_argument("--saturation", type=float, default=1.0,
                    help="Multiplier for bubble colour saturation (1.0 = original)")
    ap.add_argument("--tux", type=int, default=0,
                    help="Number of Tux penguins to float in the artwork")
    ap.add_argument("--tux-svg", default=None,
                    help="Official Tux SVG to recolour and use instead of the drawn sprite")
    ap.add_argument("--tux-bubbles", action="store_true",
                    help="Fill the official Tux body with desaturated bubble gradients")
    ap.add_argument("--tux-size", type=float, default=1.0,
                    help="Multiplier for Tux sprite sizes")
    ap.add_argument("--tux-alpha", type=float, default=1.0,
                    help="Opacity multiplier for Tux sprites")
    ap.add_argument("--tux-central", action="store_true",
                    help="Move Tux sprites toward the centre of the artwork")
    ap.add_argument("--tux-coat-light", type=float, default=0.78,
                    help="Minimum brightness of the bubble-filled Tux coat")
    ap.add_argument("--tux-random-rotation", action="store_true",
                    help="Give Tux sprites random rotations instead of fixed angles")
    ap.add_argument("--tux-random-layout", action="store_true",
                    help="Randomize Tux positions, sizes, and rotations; allow edge clipping")
    ap.add_argument("--tux-saturation", type=float, default=0.3,
                    help="Saturation of the bubble-filled Tux coat")
    ap.add_argument("--tux-seed", type=int, default=None,
                    help="Seed for Tux layout/rotation only; background uses --seed")
    args = ap.parse_args()

    rng = random.Random(args.seed)
    W, H = args.width, args.height
    canvas = np.ones((H, W, 3), dtype=np.float32)  # white background
    specs = []
    n = args.bubbles

    for i in range(n):
        if i < n * 0.6:  # diagonal band, like cover-art.png
            t = rng.random()
            cx = W * 0.1 + t * W * 0.8 + rng.gauss(0, W * 0.08)
            cy = H * 0.15 + t * H * 0.7 + rng.gauss(0, H * 0.12)
        else:  # scattered
            cx = rng.uniform(0, W)
            cy = rng.uniform(0, H)
        r = rng.choice([rng.uniform(15, 45), rng.uniform(45, 110), rng.uniform(110, 220)])
        hue = (i * 360.0 / n + rng.uniform(-18, 18)) % 360
        hue2 = (hue + rng.uniform(35, 90)) % 360
        alpha = rng.uniform(0.35, 0.65)
        specs.append((cx, cy, r, hue, hue2, alpha))

    # Dot-ring motifs echoing the Linux Australia logo.
    for rcx, rcy, ring_r, count in [(W * 0.22, H * 0.68, 90, 12), (W * 0.75, H * 0.30, 70, 9)]:
        for k in range(count):
            ang = 2 * math.pi * k / count
            specs.append(
                (
                    rcx + ring_r * math.cos(ang),
                    rcy + ring_r * math.sin(ang),
                    rng.uniform(10, 26),
                    (k * 360.0 / count) % 360,
                    (k * 360.0 / count + 50) % 360,
                    rng.uniform(0.5, 0.8),
                )
            )

    for cx, cy, r, hue, hue2, alpha in specs:
        x0, x1 = max(0, int(cx - r - 2)), min(W, int(cx + r + 3))
        y0, y1 = max(0, int(cy - r - 2)), min(H, int(cy + r + 3))
        if x0 >= x1 or y0 >= y1:
            continue
        ys, xs = np.ogrid[y0:y1, x0:x1]
        dist = np.sqrt((xs - cx) ** 2 + (ys - cy) ** 2) / r
        mask = dist <= 1.0
        a = alpha * np.clip(1 - dist**2, 0, 1) ** 0.6 * mask
        c0 = hsv(hue, 0.85 * args.saturation, 1.0)
        c1 = hsv(hue2, 0.9 * args.saturation, 1.0)
        t = np.clip(dist, 0, 1)[..., None]
        col = c0 * (1 - t) + c1 * t
        hx, hy = cx - 0.35 * r, cy - 0.35 * r
        ha = 0.55 * np.exp(-(((xs - hx) ** 2 + (ys - hy) ** 2) / (0.18 * r) ** 2)) * mask
        region = canvas[y0:y1, x0:x1]
        a3 = a[..., None]
        region[:] = region * (1 - a3) + col * a3
        region[:] = region * (1 - ha[..., None]) + ha[..., None]

    out = Image.fromarray((np.clip(canvas, 0, 1) * 255).astype(np.uint8)).convert("RGBA")

    if args.tux:
        # Fixed placements keep the existing bubbles and ring motifs unchanged.
        placements = [
            (0.06, 0.06, 120, -12, 215),
            (0.88, 0.52, 100, 10, 275),
            (0.46, 0.82, 140, -6, 145),
        ]
        if args.tux_central:
            placements = [
                (0.22, 0.10, 120, -12, 215),
                (0.60, 0.30, 100, 10, 275),
                (0.38, 0.50, 140, -6, 145),
            ]
        svg_text = None
        if args.tux_svg:
            with open(args.tux_svg, encoding="utf-8") as f:
                svg_text = f.read()
        tux_rng = random.Random(args.tux_seed if args.tux_seed is not None else args.seed + 1000)

        def render_tux(size, hue, angle):
            body = hsv(hue, 0.7 * args.saturation, 0.9)
            if svg_text is not None and args.tux_bubbles:
                sprite = bubble_tux_sprite(
                    svg_text, size, seed=2026 + int(hue) % 1000,
                    coat_light=args.tux_coat_light, saturation=args.tux_saturation)
            elif svg_text is not None:
                sprite = official_tux_sprite(svg_text, size, body, args.saturation)
            else:
                belly = np.clip(0.82 + 0.18 * body, 0, 1)
                beak = hsv(35, 0.6 * args.saturation, 1.0)
                sprite = tux_sprite(size, body, belly, beak)
            if args.tux_alpha < 1.0:
                sprite.putalpha(sprite.getchannel("A").point(
                    lambda a: int(a * args.tux_alpha)))
            return sprite.rotate(angle, expand=True, resample=Image.BICUBIC)

        if args.tux_random_layout:
            for _ in range(args.tux):
                cx = tux_rng.uniform(0, W)
                cy = tux_rng.uniform(0, H)
                size = int(tux_rng.uniform(140, 340))
                angle = tux_rng.uniform(-180, 180)
                hue = tux_rng.uniform(0, 360)
                sprite = render_tux(size, hue, angle)
                composite_sprite(out, sprite, int(cx - sprite.width / 2),
                                 int(cy - sprite.height / 2))
        else:
            for fx, fy, base_size, angle, hue in placements[: args.tux]:
                if args.tux_random_rotation:
                    angle = tux_rng.uniform(-180, 180)
                size = max(8, round(base_size * args.tux_size))
                sprite = render_tux(size, hue, angle)
                # Scale around the original centre and keep the sprite on canvas.
                x = int(fx * W + (base_size - size) / 2)
                y = int(fy * H + (base_size * 1.2 - size * 1.2) / 2)
                x = max(0, min(x, W - sprite.width))
                y = max(0, min(y, H - sprite.height))
                out.alpha_composite(sprite, (x, y))

    out.convert("RGB").save(args.output)
    print(f"Wrote {args.output} ({W}x{H}, {len(specs)} bubbles, seed={args.seed})")


if __name__ == "__main__":
    main()
