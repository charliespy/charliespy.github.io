"""Rebuild every favicon file from the Source Serif 4 font.

The "CS" letters are traced from the font into SVG paths, so the icon looks the
same on every device. The PNG and ICO files are drawn from those SVGs with
headless Chromium, so they always match favicon.svg.

Setup (once, outside the repo). The versions below are the ones that made the
committed icons; other versions may smooth edges slightly differently.
    python3 -m venv /tmp/favicon-venv
    /tmp/favicon-venv/bin/pip install fonttools==4.69.1 pillow==13.0.0 playwright==1.65.3
    /tmp/favicon-venv/bin/playwright install chromium
    curl -L -o /tmp/ss4.ttf \
      'https://github.com/google/fonts/raw/7b203a635ebe80801c80f29633d4fc467cd1214e/ofl/sourceserif4/SourceSerif4%5Bopsz,wght%5D.ttf'

Run from anywhere:
    /tmp/favicon-venv/bin/python tools/favicon/make_favicons.py /tmp/ss4.ttf

Browsers cache favicons for a long time. After changing the icon, add or bump a
"?v=N" on the icon links in _includes/head.html so returning visitors see it.
"""
import argparse
import base64
import io
import pathlib

from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from PIL import Image
from playwright.sync_api import sync_playwright

BG = "#2f5d8a"   # site --accent
FG = "#f7f5f0"   # site --bg
TEXT = "CS"
WGHT, OPSZ = 700, 8    # bold-ish, caption optical size: sturdier strokes at 16 px
TRACK = -40            # tighten the C-S gap, in font units
ROOT = pathlib.Path(__file__).resolve().parents[2]
ICONS = ROOT / "assets/img/icons"


def trace(font, ink_height, rx):
    """Return a 64x64 SVG: tile (rounded unless rx=0) + the letters, ink box centered.

    ink_height=32 puts the letters' top and bottom exactly on pixel edges at
    16 px (4 px to 12 px), which keeps them sharp in a browser tab.
    """
    gs, cmap, hmtx = font.getGlyphSet(), font.getBestCmap(), font["hmtx"]
    placed, x = [], 0
    for ch in TEXT:
        g = cmap[ord(ch)]
        placed.append((g, x))
        x += hmtx[g][0] + TRACK
    bp = BoundsPen(gs)
    for g, dx in placed:
        gs[g].draw(TransformPen(bp, (1, 0, 0, 1, dx, 0)))
    xmin, ymin, xmax, ymax = bp.bounds
    s = ink_height / (ymax - ymin)
    ox = 32 - (xmin + xmax) / 2 * s
    oy = 32 + (ymin + ymax) / 2 * s
    sp = SVGPathPen(gs, ntos=lambda v: ("%.2f" % v).rstrip("0").rstrip("."))
    for g, dx in placed:
        gs[g].draw(TransformPen(sp, (s, 0, 0, -s, ox + dx * s, oy)))
    corner = f' rx="{rx}"' if rx else ""
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
            f'<rect width="64" height="64"{corner} fill="{BG}"/>'
            f'<path fill="{FG}" d="{sp.getCommands()}"/></svg>\n')


def rasterize(page, svg, n):
    uri = "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()
    page.set_viewport_size({"width": n, "height": n})
    page.set_content(f'<body style="margin:0"><img src="{uri}" width="{n}" height="{n}" '
                     'style="display:block"></body>')
    if not page.evaluate("document.images[0].naturalWidth > 0"):
        raise RuntimeError(f"SVG failed to load at {n}px")
    png = page.screenshot(omit_background=True, clip={"x": 0, "y": 0, "width": n, "height": n})
    return Image.open(io.BytesIO(png)).convert("RGBA")


def main():
    ap = argparse.ArgumentParser(description="Rebuild the site favicons.")
    ap.add_argument("font", help="path to SourceSerif4[opsz,wght].ttf (see setup notes)")
    font = instantiateVariableFont(TTFont(ap.parse_args().font), {"wght": WGHT, "opsz": OPSZ})

    small = trace(font, 32, 12)   # tab sizes: big letters, pixel-snapped
    large = trace(font, 24, 12)   # home-screen sizes: more breathing room
    square = trace(font, 24, 0)   # iOS / maskable: full-bleed, the OS rounds it
    (ROOT / "favicon.svg").write_text(small)
    ICONS.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        pg = b.new_page(device_scale_factor=1)
        ico = [rasterize(pg, small, n) for n in (16, 32, 48)]
        ico[2].save(ROOT / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)],
                    append_images=ico[:2])
        rasterize(pg, square, 180).convert("RGB").save(ROOT / "apple-touch-icon.png", optimize=True)
        rasterize(pg, large, 192).save(ICONS / "icon-192.png", optimize=True)
        rasterize(pg, large, 512).save(ICONS / "icon-512.png", optimize=True)
        rasterize(pg, square, 512).convert("RGB").save(ICONS / "icon-maskable-512.png", optimize=True)
        b.close()


if __name__ == "__main__":
    main()
