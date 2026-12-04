#!/usr/bin/env python3
"""Dither the eye bands for the sidebar floor (issue #6) and draw the review sheets.

    python3 preview/eye-bands/make_bands.py      # needs Pillow and NumPy

Input: renders/<theme>.png, a clean greyscale close-up of the eye of each theme's main
collage fragment, already cut to 4:1 (960x240). Output: <theme>.png, 120x30 px, in the
inks of that theme's collage (docs/assets/art/<theme>-bottom.png), with the level
nearest the theme's ground left transparent, as in the collage. One pipeline for all
eighteen: sharpen, reduce, give each level a share of the band, firm the tones, then
Floyd-Steinberg error diffusion onto three levels (two for Nyx, which has one ink).

Also writes bands.json (sizes and inks), sheet.png (all eighteen on their grounds) and
compare.png (each band beside the crop that Taelyos's rectangle in issue #6 takes from
the collage).
"""
import json
from collections import Counter
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
ART = REPO / "docs" / "assets" / "art"

BAND_W, BAND_H = 120, 30  # 4:1; 240x60 at the 2x the sidebar art is drawn at

# Share of the band at each level, darkest first. The ground is the first level on a
# dark theme and the last on a light one. Keyed by (number of inks, light theme).
SHARES = {(2, False): [0.24, 0.42, 0.34], (2, True): [0.20, 0.46, 0.34], (1, False): [0.48, 0.52]}
BALANCE = 0.6    # how far toward those shares (0 leaves the render's own tones)
FIRM = 1.7       # pull toward the nearest level, so the dither stays at the transitions
SHARPEN = 120    # unsharp mask, percent, before the last reduction
LOW, HIGH = 4, 96  # percentiles taken as black and white

# The rectangles [x, y, w, h] in the 160x133 collage from issue #6, by Taelyos: the
# reference for which fragment and which eye each band shows.
REFERENCE = {
    "olympus": [19, 75, 82, 20], "hera": [16, 84, 88, 22], "poseidon": [14, 76, 94, 24],
    "demeter": [16, 85, 81, 20], "athena": [4, 85, 82, 20], "apollo": [8, 85, 104, 26],
    "artemis": [16, 77, 88, 22], "mars": [8, 73, 94, 24], "aphrodite": [17, 71, 87, 22],
    "hephaestus": [17, 61, 90, 22], "hestia": [4, 76, 90, 22], "dionysus": [18, 72, 104, 26],
    "caduceus": [8, 86, 96, 24], "hades": [7, 64, 86, 22], "nyx": [8, 65, 94, 24],
    "helios": [19, 74, 95, 24], "selene": [15, 74, 90, 22], "medusa": [10, 76, 90, 22],
}


def themes():
    src = (REPO / "docs" / "assets" / "themes.js").read_text()
    return json.loads(src[src.index("["):src.rindex("]") + 1])


def rgb(hex_colour):
    h = hex_colour.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def collage_inks(name, light):
    """The opaque colours of the theme's collage, in the order of the levels they take:
    tone then highlight on a dark theme, tone then ink on a light one."""
    im = Image.open(ART / f"{name}-bottom.png").convert("RGBA")
    colours = [c[:3] for c, _ in Counter(im.get_flattened_data()).most_common() if c[3] == 255]
    lum = lambda c: 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
    return sorted(colours, key=lum, reverse=light)


def stretch(g):
    lo, hi = np.percentile(g, [LOW, HIGH])
    return np.clip((g - lo) / max(hi - lo, 1e-6), 0, 1)


def balance(g, shares):
    """Blend g with a rank mapping that gives each level its share of the band, so that
    no band is mostly empty ground or mostly one ink."""
    n = len(shares) - 1
    edges = np.concatenate([[0.0], np.cumsum(shares)])
    cuts = np.concatenate([[0.0], (np.arange(n) + 0.5) / n, [1.0]])  # where one level gives way to the next
    flat = g.ravel()
    rank = np.empty(flat.size)
    rank[np.argsort(flat, kind="stable")] = (np.arange(flat.size) + 0.5) / flat.size
    return (1 - BALANCE) * g + BALANCE * np.interp(rank, edges, cuts).reshape(g.shape)


def firm(g, steps):
    """Pull tones toward the nearest level: flat marble stays one flat ink."""
    n = steps - 1
    f = g * n
    base = np.minimum(np.floor(f), n - 1)
    return (base + np.clip((f - base - 0.5) * FIRM + 0.5, 0, 1)) / n


def diffuse(g, steps):
    """Floyd-Steinberg error diffusion of g (0..1) onto evenly spaced levels; returns their indices."""
    g = g.astype(np.float64).copy()
    h, w = g.shape
    out = np.zeros((h, w), np.uint8)
    n = steps - 1
    for y in range(h):
        for x in range(w):
            old = g[y, x]
            q = min(max(int(round(old * n)), 0), n)
            out[y, x] = q
            err = old - q / n
            if x + 1 < w:
                g[y, x + 1] += err * 7 / 16
            if y + 1 < h:
                if x > 0:
                    g[y + 1, x - 1] += err * 3 / 16
                g[y + 1, x] += err * 5 / 16
                if x + 1 < w:
                    g[y + 1, x + 1] += err * 1 / 16
    return out


def band(render, inks, light):
    small = render.convert("L").resize((BAND_W * 4, BAND_H * 4), Image.LANCZOS)
    small = small.filter(ImageFilter.UnsharpMask(radius=3, percent=SHARPEN, threshold=0))
    small = small.resize((BAND_W, BAND_H), Image.BOX)
    steps = len(inks) + 1
    g = stretch(np.asarray(small, np.float64) / 255)
    g = firm(balance(g, SHARES[(len(inks), light)]), steps)
    levels = diffuse(g, steps)
    rgba = np.zeros((BAND_H, BAND_W, 4), np.uint8)
    for i, ink in enumerate(inks):
        # dark theme: level 0 is the ground. light theme: the brightest level is.
        rgba[levels == ((len(inks) - 1 - i) if light else (i + 1))] = tuple(ink) + (255,)
    return Image.fromarray(rgba, "RGBA")


# ── review sheets ────────────────────────────────────────────────────────────

def font(size):
    for path in ("/System/Library/Fonts/Menlo.ttc", "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
                 "C:/Windows/Fonts/consola.ttf"):
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            pass
    return ImageFont.load_default()


def brackets(draw, x0, y0, x1, y1, colour, length=8):
    for x, y, sx, sy in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
        for k in range(0, length, 3):
            draw.point((x + sx * k, y), fill=colour)
            draw.point((x, y + sy * k), fill=colour)


def place(cell, theme, image, width, x, y):
    """Draw `image` at `width` px wide (nearest neighbour, as the sidebar does) with its brackets."""
    big = image.resize((width, round(image.height * width / image.width)), Image.NEAREST)
    cell.paste(big, (x, y), big)
    brackets(ImageDraw.Draw(cell), x - 7, y - 7, x + big.width + 6, y + big.height + 6, rgb(theme["dim"]))
    return big.height


def label(theme):
    return theme["label"].lower() + ("" if theme["label"].lower() == theme["name"] else f" ({theme['name']})")


def sheet(path, all_themes, bands):
    cols, cw, ch, pad, top = 3, 300, 104, 6, 30
    rows = -(-len(all_themes) // cols)
    out = Image.new("RGB", (cols * (cw + pad) + pad, top + rows * (ch + pad) + pad), (28, 28, 28))
    ImageDraw.Draw(out).text((pad + 2, 8), f"Eye bands, {BAND_W}x{BAND_H} px, drawn at 2x on each theme's ground",
                             fill=(220, 220, 220), font=font(13))
    for i, t in enumerate(all_themes):
        cell = Image.new("RGB", (cw, ch), rgb(t["bg"]))
        ImageDraw.Draw(cell).text((10, 6), label(t), fill=rgb(t["ink"]), font=font(12))
        place(cell, t, bands[t["name"]], BAND_W * 2, (cw - BAND_W * 2) // 2, 32)
        out.paste(cell, (pad + (i % cols) * (cw + pad), top + pad + (i // cols) * (ch + pad)))
    out.save(path, optimize=True)


def compare(path, all_themes, bands):
    cols, cw, ch, pad, top = 2, 560, 112, 6, 30
    rows = -(-len(all_themes) // cols)
    out = Image.new("RGB", (cols * (cw + pad) + pad, top + rows * (ch + pad) + pad), (28, 28, 28))
    ImageDraw.Draw(out).text((pad + 2, 8), "Left: the crop of the collage at the rectangle from issue #6.  "
                             "Right: the generated band.  Both 240 px wide.", fill=(220, 220, 220), font=font(13))
    for i, t in enumerate(all_themes):
        x, y, w, h = REFERENCE[t["name"]]
        crop = Image.open(ART / f"{t['name']}-bottom.png").convert("RGBA").crop((x, y, x + w, y + h))
        cell = Image.new("RGB", (cw, ch), rgb(t["bg"]))
        ImageDraw.Draw(cell).text((10, 6), label(t), fill=rgb(t["ink"]), font=font(12))
        place(cell, t, crop, 240, 24, 34)
        place(cell, t, bands[t["name"]], 240, 24 + 240 + 32, 34)
        out.paste(cell, (pad + (i % cols) * (cw + pad), top + pad + (i // cols) * (ch + pad)))
    out.save(path, optimize=True)


def main():
    all_themes = themes()
    bands, meta = {}, {}
    for t in all_themes:
        name = t["name"]
        inks = collage_inks(name, t["light"])
        bands[name] = band(Image.open(HERE / "renders" / f"{name}.png"), inks, t["light"])
        bands[name].save(HERE / f"{name}.png", optimize=True)
        meta[name] = {"file": f"{name}.png", "width": BAND_W, "height": BAND_H,
                      "inks": ["#%02x%02x%02x" % c for c in inks], "reference": REFERENCE[name]}
    (HERE / "bands.json").write_text(json.dumps(meta, indent=1) + "\n")
    sheet(HERE / "sheet.png", all_themes, bands)
    compare(HERE / "compare.png", all_themes, bands)


if __name__ == "__main__":
    main()
