#!/usr/bin/env python3
"""Roblox Studio Mobile - draws the app icon set into assets/icons/.

An isometric cube (three white faces) on a violet-to-blue gradient squircle.
Original artwork; it uses no Roblox logo. Needs Pillow and NumPy:

    pip install pillow numpy
    python3 tools/icons/generate.py

Writes rustudio-{16,24,32,48,64,128,256,512,1024}.png, rustudio.ico,
rustudio.svg (the file names the Linux/macOS/Windows packaging scripts and
src/icons.rs already use) and android-512.png (full-bleed, no transparent
corners, for the Android launcher, which masks it itself).
"""
import math
import os

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, "..", "..", "assets", "icons"))
S = 2048  # supersampled canvas

STOPS = [(0.0, (118, 84, 255)), (0.55, (70, 110, 255)), (1.0, (24, 168, 255))]
CUBE_RADIUS = 0.30  # of the canvas: centre to each outer vertex
FACE_SHRINK = 0.93  # each face is drawn a little smaller: thin gaps between them


def gradient(size):
    y, x = np.mgrid[0:size, 0:size].astype(np.float32)
    t = (x + y) / (2.0 * (size - 1))
    out = np.zeros((size, size, 3), np.float32)
    for (t0, c0), (t1, c1) in zip(STOPS, STOPS[1:]):
        m = (t >= t0) & (t <= t1)
        k = ((t - t0) / (t1 - t0))[m][:, None]
        out[m] = np.array(c0, np.float32) * (1 - k) + np.array(c1, np.float32) * k
    # a soft light from the top-left corner
    d = np.sqrt(x * x + y * y) / size
    glow = np.clip(1.0 - d / 0.85, 0.0, 1.0) ** 2 * 0.22
    out = out * (1 - glow[..., None]) + 255.0 * glow[..., None]
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGB")


def cube_faces(cx, cy, r):
    c30, s30 = math.cos(math.radians(30)), math.sin(math.radians(30))
    top = (cx, cy - r)
    ur = (cx + r * c30, cy - r * s30)
    lr = (cx + r * c30, cy + r * s30)
    bottom = (cx, cy + r)
    ll = (cx - r * c30, cy + r * s30)
    ul = (cx - r * c30, cy - r * s30)
    centre = (cx, cy)
    return {
        "top": [top, ur, centre, ul],
        "left": [ul, centre, bottom, ll],
        "right": [centre, ur, lr, bottom],
    }


def shrink(poly, k):
    mx = sum(p[0] for p in poly) / len(poly)
    my = sum(p[1] for p in poly) / len(poly)
    return [(mx + (x - mx) * k, my + (y - my) * k) for x, y in poly]


def draw_cube(base):
    """base: RGB gradient; returns it with the cube (and its shadow) drawn on."""
    cx, cy, r = S / 2, S / 2 + S * 0.005, S * CUBE_RADIUS
    faces = cube_faces(cx, cy, r)
    # shadow
    shadow = Image.new("L", (S, S), 0)
    sd = ImageDraw.Draw(shadow)
    hexagon = faces["top"] + faces["right"][1:] + faces["left"][2:]
    sd.polygon([(x, y + S * 0.035) for x, y in hexagon], fill=95)
    shadow = shadow.filter(ImageFilter.GaussianBlur(S * 0.03))
    dark = Image.new("RGB", (S, S), (22, 18, 80))
    base = Image.composite(dark, base, shadow)
    # faces: white, lit from the top-left
    layer = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    alphas = {"top": 255, "left": 205, "right": 150}
    for name, poly in faces.items():
        ld.polygon(shrink(poly, FACE_SHRINK), fill=(255, 255, 255, alphas[name]))
    # round the face corners a little: blur, then pull the alpha back to a hard edge
    a = layer.getchannel("A").filter(ImageFilter.GaussianBlur(S * 0.006))
    a = a.point(lambda v: 255 if v > 127 else 0) if False else a
    layer.putalpha(ImageChops.lighter(a, layer.getchannel("A")))
    return Image.alpha_composite(base.convert("RGBA"), layer)


def squircle_mask(size, radius_ratio=0.225):
    m = Image.new("L", (size, size), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, size - 1, size - 1), radius=int(size * radius_ratio), fill=255)
    return m


def main():
    os.makedirs(OUT, exist_ok=True)
    art = draw_cube(gradient(S))  # full-bleed RGBA
    # Android: full-bleed, opaque
    art.convert("RGB").resize((512, 512), Image.LANCZOS).save(os.path.join(OUT, "android-512.png"), optimize=True)
    # desktop / packaging: a squircle with transparent corners
    rounded = art.copy()
    rounded.putalpha(squircle_mask(S))
    for n in (16, 24, 32, 48, 64, 128, 256, 512, 1024):
        rounded.resize((n, n), Image.LANCZOS).save(os.path.join(OUT, f"rustudio-{n}.png"), optimize=True)
    rounded.resize((256, 256), Image.LANCZOS).save(
        os.path.join(OUT, "rustudio.ico"), sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
    )
    write_svg(os.path.join(OUT, "rustudio.svg"))
    print("icons written to", OUT)


def write_svg(path):
    n = 1024.0
    faces = cube_faces(n / 2, n / 2 + n * 0.005, n * CUBE_RADIUS)
    alphas = {"top": 1.0, "left": 0.80, "right": 0.59}
    polys = "\n".join(
        '  <polygon points="{}" fill="#fff" fill-opacity="{}"/>'.format(
            " ".join(f"{x:.1f},{y:.1f}" for x, y in shrink(poly, FACE_SHRINK)), alphas[name]
        )
        for name, poly in faces.items()
    )
    shadow = " ".join(f"{x:.1f},{y + n * 0.035:.1f}" for x, y in faces["top"] + faces["right"][1:] + faces["left"][2:])
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 1024" width="1024" height="1024">
  <title>Roblox Studio Mobile</title>
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#7654ff"/>
      <stop offset="0.55" stop-color="#466eff"/>
      <stop offset="1" stop-color="#18a8ff"/>
    </linearGradient>
    <radialGradient id="glow" cx="0" cy="0" r="0.85">
      <stop offset="0" stop-color="#fff" stop-opacity="0.22"/>
      <stop offset="1" stop-color="#fff" stop-opacity="0"/>
    </radialGradient>
    <filter id="soft" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="30"/></filter>
  </defs>
  <rect width="1024" height="1024" rx="230" fill="url(#bg)"/>
  <rect width="1024" height="1024" rx="230" fill="url(#glow)"/>
  <polygon points="{shadow}" fill="#161250" fill-opacity="0.37" filter="url(#soft)"/>
{polys}
</svg>
"""
    with open(path, "w") as f:
        f.write(svg)


if __name__ == "__main__":
    main()
