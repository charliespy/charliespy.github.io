"""Draw a link-preview card (og:image) for every blog post.

Each card is 1200x630: a short kicker line, the post title in Source Serif 4, a small
accent rule, and a thin-line graphic on the right. The HTML template next to this file
(card.html) is filled in for each post and photographed with headless Chromium.
Cards are saved as assets/img/og/<slug>.<hash>.png (see card_path), and
_data/og_cards.json gives _includes/head.html each post's card and its alt text. The fonts are in
fonts/ (Latin subsets from Google Fonts, SIL Open Font License) and are served to the
browser from disk, so no network is needed.

Which posts get a card comes from Jekyll itself: the built site has /og-cards.json
(made by og-cards.json in the repo root), listing exactly the posts Jekyll publishes.
So the steps are: build, draw the cards, build again. On the second build
_includes/head.html finds each post's card in _data/og_cards.json; a post without one
falls back to the site card, so a failed card never leaves a broken image link.
The GitHub Action does this on every deploy, so a new post gets its card automatically.
The cards and the map are not committed (both are in .gitignore).

Optional front matter, all of it optional:
    image: /assets/img/own.png    use this image instead of the card (a path from the site
                                  root, or a full URL; also image: {path: ..., alt: ...})
    image_alt: "..."              alt text for that image (default: the post title)
    card_kicker: "So, what does"  small italic line above the title
    card_title: "Shorter title"   text for the card instead of the post title
    card_accent: [FDE]            words or phrases in the title to color in the accent
    card_art: venn                built-in graphic (orbits, venn, spiral) or an SVG path
                                  in the repo, e.g. /assets/img/art/foo.svg (needs a viewBox;
                                  draw with currentColor, class="a" for the accent)
    card_labels: [a, b, c]        small labels for the venn graphic
    card_theme: light             light or dark (default: --theme below)

Setup (once, outside the repo):
    python3 -m venv /tmp/og-venv
    /tmp/og-venv/bin/pip install -r tools/og/requirements.txt
    /tmp/og-venv/bin/playwright install chromium

Run from the repo root. Build once, draw the
cards, then build or serve again:
    bundle exec jekyll build
    /tmp/og-venv/bin/python tools/og/make_og_cards.py
    bundle exec jekyll serve
    /tmp/og-venv/bin/python tools/og/make_og_cards.py --title "Try a title" --out /tmp/t.png
"""
import argparse
import hashlib
import html
import json
import math
import pathlib
import re
import string
import sys

from playwright.sync_api import Error as PlaywrightError, sync_playwright

ROOT = pathlib.Path(__file__).resolve().parents[2]
HERE = pathlib.Path(__file__).parent


class CardTemplate(string.Template):
    delimiter = "@@"                  # card.html uses @@name, so "$" in its CSS or JS is safe


TEMPLATE = CardTemplate((HERE / "card.html").read_text(encoding="utf-8"))
# (family, style, weight, file): the Latin subsets from Google Fonts, same as the site uses.
FONT_FILES = (("Source Serif 4", "normal", 600, "SourceSerif4-Semibold-latin.woff2"),
              ("Source Serif 4", "italic", 400, "SourceSerif4-Italic-latin.woff2"),
              ("IBM Plex Mono", "normal", 400, "IBMPlexMono-Regular-latin.woff2"))
SITE_LIST = ROOT / "_site/og-cards.json"
SITE_CSS = ROOT / "assets/css/style.css"
CARD_MAP = ROOT / "_data/og_cards.json"   # slug -> {path, alt}, read by _includes/head.html
OUT = ROOT / "assets/img/og"
MARK = (ROOT / "CNAME").read_text(encoding="utf-8").strip()   # the site's domain, e.g. charliesun.io
DEFAULT_THEME = "dark"
DEFAULT_ART = "orbits"
# The card_* front matter this script understands. Any other card_* key is a typo: an error.
CARD_FIELDS = {"card_title", "card_kicker", "card_accent", "card_art", "card_labels", "card_theme"}



# Built-in graphics. Each is drawn in a 400x400 box with thin lines in the text color;
# class="a" picks the accent color.

def art_orbits(_labels):
    rings = "".join(f'<circle cx="200" cy="200" r="{r}"/>' for r in (64, 118, 172))
    a = math.radians(-38)
    x, y = 200 + 118 * math.cos(a), 200 + 118 * math.sin(a)
    return ('<svg viewBox="0 0 400 400" aria-hidden="true">'
            f'<g fill="none" stroke="currentColor" stroke-width="1.5" opacity=".55">{rings}</g>'
            '<circle cx="200" cy="200" r="3" fill="currentColor" opacity=".55"/>'
            f'<circle class="a" cx="{x:.1f}" cy="{y:.1f}" r="9" fill="currentColor"/></svg>')


def art_venn(labels):
    labels = (list(labels or []) + ["", "", ""])[:3]
    circles = "".join(f'<circle cx="{x}" cy="{y}" r="96"/>' for x, y in ((200, 140), (142, 240), (258, 240)))
    text = "".join(f'<text x="{x}" y="{y}" text-anchor="middle">{html.escape(str(t))}</text>'
                   for (x, y), t in zip(((200, 26), (112, 372), (288, 372)), labels))
    return ('<svg viewBox="0 0 400 400" aria-hidden="true">'
            f'<g fill="none" stroke="currentColor" stroke-width="1.5" opacity=".6">{circles}</g>'
            f'<circle class="a" cx="200" cy="207" r="8" fill="currentColor"/>{text}</svg>')


def art_spiral(_labels):
    pts = []
    for i in range(0, 721):          # three turns, out to a radius of about 176
        t = math.radians(i * 1.5)
        r = 6 + 9 * t
        pts.append(f"{200 + r * math.cos(t):.1f},{200 + r * math.sin(t):.1f}")
    end = pts[-1].split(",")
    return ('<svg viewBox="0 0 400 400" aria-hidden="true">'
            f'<polyline points="{" ".join(pts)}" fill="none" stroke="currentColor" '
            'stroke-width="1.5" opacity=".55"/>'
            f'<circle class="a" cx="{end[0]}" cy="{end[1]}" r="8" fill="currentColor"/></svg>')


ARTS = {"orbits": art_orbits, "venn": art_venn, "spiral": art_spiral}


def as_list(value):
    """Front matter that may be one value or a list (e.g. `card_accent: FDE`) as a list of strings."""
    if value is None:
        return []
    return [str(v) for v in value] if isinstance(value, list) else [str(value)]


def site_palette():
    """The card colors, taken from the site's own tokens in style.css so they never drift."""
    css = SITE_CSS.read_text(encoding="utf-8")
    themes = {}
    for theme, selector in (("light", r":root"), ("dark", r':root\[data-theme="dark"\]')):
        block = re.search(rf"(?m)^{selector}\s*\{{([^}}]*)\}}", css)
        if not block:
            raise SystemExit(f"{SITE_CSS}: can't find the {theme} color tokens ({selector} {{ ... }})")
        tokens = dict(re.findall(r"--([\w-]+):\s*([^;]+);", block.group(1)))
        try:
            themes[theme] = "; ".join(f"--{k}: {tokens[s]}" for k, s in
                                      (("bg", "bg"), ("ink", "text"), ("muted", "muted"),
                                       ("faint", "faint"), ("accent", "accent")))
        except KeyError as e:
            raise SystemExit(f"{SITE_CSS} has no --{e.args[0]} for the {theme} theme")
    return "\n".join(f"  .{k} {{ {v}; }}" for k, v in themes.items())


def art_svg(name, labels):
    if not isinstance(name, str):
        raise ValueError(f"card_art must be one name or path, not {name!r}")
    if name in ARTS:
        return ARTS[name](labels)
    path = (ROOT / name.lstrip("/")).resolve()
    if path.suffix != ".svg" or ROOT not in path.parents or not path.is_file():
        raise ValueError(f"card_art: {name!r} is not a built-in ({', '.join(ARTS)}) or an SVG in the repo")
    svg = re.sub(r"<\?xml.*?\?>|<!DOCTYPE[^>]*>|<!--.*?-->", "", path.read_text(encoding="utf-8"), flags=re.S).strip()
    # It is pasted into the card, so it must scale to the art box and not restyle the card.
    if (not re.match(r"<svg\b[^>]*\bviewBox=", svg)
            or re.search(r"<(style|script|foreignObject)\b|\son\w+\s*=|\bhref\s*=\s*(?![\"']?#)"
                         r"|url\(\s*(?![\"']?#)", svg, re.I)):
        raise ValueError(f"card_art {name}: needs a viewBox on <svg>, and no <style>, <script>, "
                         "<foreignObject>, on...= handlers or outside links (use currentColor, and "
                         "class=\"a\" for the accent)")
    return svg


def title_html(text, accents):
    """Escape the title and wrap the first whole-word match of each accent phrase in <em>.

    Matches are found in the plain text first, so phrases never match inside each other's tags.
    """
    spans = []
    for phrase in accents:
        phrase = str(phrase)
        for m in re.finditer(rf"(?<!\w){re.escape(phrase)}(?!\w)", text):
            if all(m.end() <= s or m.start() >= e for s, e in spans):
                spans.append(m.span())
                break
        else:
            raise ValueError(f"card_accent {phrase!r} is not a whole word or phrase in {text!r}")
    out, pos = [], 0
    for s, e in sorted(spans):
        out += [html.escape(text[pos:s], quote=False), "<em>", html.escape(text[s:e], quote=False), "</em>"]
        pos = e
    return "".join(out) + html.escape(text[pos:], quote=False)


FONT_BYTES = {name: (HERE / "fonts" / name).read_bytes() for *_, name in FONT_FILES}
FONT_HOST = "https://og-card.invalid/fonts/"   # never fetched: new_page() serves these files


def font_faces():
    return "\n".join(
        f'  @font-face {{ font-family: "{family}"; font-style: {style}; font-weight: {weight}; '
        f'font-display: block; src: url({FONT_HOST}{name}) format("woff2"); }}'
        for family, style, weight, name in FONT_FILES)


def new_page(browser):
    """A 1200x630 page that answers the card's font requests from tools/og/fonts/, so
    nothing goes to the network."""
    page = browser.new_page(viewport={"width": 1200, "height": 630}, device_scale_factor=1)

    def handle(route):
        body = FONT_BYTES.get(route.request.url[len(FONT_HOST):])
        if body is None:
            return route.abort()
        route.fulfill(body=body, content_type="font/woff2", headers={"Access-Control-Allow-Origin": "*"})
    page.route(FONT_HOST + "*", handle)
    return page


# Characters the bundled Latin font subsets can draw (their unicode-range from Google Fonts).
# Others are drawn in whatever fallback font the machine has; render() checks they don't
# come out as empty boxes.
COVERED = re.compile("[\u0000-\u00ff\u0131\u0152\u0153\u02bb\u02bc\u02c6\u02da\u02dc\u0304\u0308"
                     "\u0329\u2000-\u206f\u20ac\u2122\u2191\u2193\u2212\u2215\ufeff\ufffd]")

# Draws each character on a canvas and compares it with a character no font has (U+10FFFD):
# a match means this machine has no font for it, so the card would show a box.
# Each field is checked in the font the card draws it in (the CSS font-family stacks).
FIND_BOXES = """byFont => {
  const fonts = { title: '600 40px "Source Serif 4", Georgia, serif',
                  kicker: 'italic 400 40px "Source Serif 4", Georgia, serif',
                  labels: '400 40px "IBM Plex Mono", ui-monospace, monospace' };
  const c = document.createElement("canvas"); c.width = c.height = 80;
  const g = c.getContext("2d", { willReadFrequently: true });
  const draw = ch => { g.clearRect(0, 0, 80, 80); g.fillText(ch, 10, 55);
                       return g.measureText(ch).width + ":" + g.getImageData(0, 0, 80, 80).data.join(); };
  const boxes = [];
  for (const [field, chars] of Object.entries(byFont)) {
    g.font = fonts[field];
    const box = draw("\\u{10FFFD}");
    for (const ch of chars) if (draw(ch) === box) boxes.push(ch);
  }
  return boxes;
}"""


def card_html(fm, theme, palette, fonts):
    """Fill in card.html. Returns (html, the words on the card, and for each font the
    characters outside the bundled subsets)."""
    if unknown := sorted(k for k in fm if k.startswith("card_") and k not in CARD_FIELDS):
        raise ValueError(f"unknown front matter {', '.join(unknown)} (known: {', '.join(sorted(CARD_FIELDS))})")
    theme = fm.get("card_theme") or theme
    if theme not in ("light", "dark"):
        raise ValueError(f"card_theme must be light or dark, not {theme!r}")
    title = str(fm.get("card_title") or fm.get("title") or "")
    kicker = str(fm.get("card_kicker") or "")
    labels = as_list(fm.get("card_labels"))
    doc = TEMPLATE.substitute(
        theme=theme,
        palette=palette,
        fonts=fonts,
        kicker=html.escape(kicker, quote=False),
        title=title_html(title, as_list(fm.get("card_accent"))),
        art=art_svg(fm.get("card_art") or DEFAULT_ART, labels),
        mark=MARK,
    )
    extra = lambda text: sorted({c for c in text if not COVERED.match(c)})
    return doc, f"{kicker} {title}".strip(), {"title": extra(title), "kicker": extra(kicker),
                                               "labels": extra("".join(labels))}


def render(page, doc, extra_chars):
    """Draw one card. Returns (png bytes, title size); raises RuntimeError if it can't.

    extra_chars: {"title"|"kicker"|"labels": characters outside the bundled fonts}."""
    page.set_content(doc, wait_until="load")
    wanted = [f'{style} {weight} 40px "{family}"' for family, style, weight, _ in FONT_FILES]
    loaded = page.evaluate("fs => Promise.all(fs.map(f => document.fonts.load(f).then(l => l.length)))", wanted)
    if missing := [f for f, n in zip(wanted, loaded) if not n]:
        raise RuntimeError(f"fonts did not load: {', '.join(missing)}")
    if any(extra_chars.values()):
        if boxes := page.evaluate(FIND_BOXES, extra_chars):
            raise RuntimeError(f"no font on this machine for: {' '.join(sorted(set(boxes)))}")
        other = sorted({c for chars in extra_chars.values() for c in chars})
        print(f"::warning::{' '.join(other)} drawn in a fallback font", file=sys.stderr)
    fit = page.evaluate("fitTitle()")
    if not fit["fits"]:
        raise RuntimeError(f"card does not fit: {fit['why']}")
    return page.screenshot(clip={"x": 0, "y": 0, "width": 1200, "height": 630}), fit["size"]


# Anything that changes how a card is drawn, besides the filled-in HTML: the fonts and this
# script. (The browser version is added in main().)
DRAW_DIGEST = hashlib.sha256(b"".join(FONT_BYTES.values()) + pathlib.Path(__file__).read_bytes()).hexdigest()


def card_path(slug, doc, browser_version):
    """assets/img/og/<slug>.<hash>.png. The slug is made safe for a file name. The hash covers
    the filled-in card HTML (text, colors, graphic), the fonts, this script and the browser
    version, so any change to the card changes its address: X, LinkedIn and iMessage keep
    images by address and fetch the new one. An unchanged card keeps its address (and is not
    redrawn when it's already there, e.g. from the GitHub Actions cache)."""
    safe = re.sub(r"[^\w.-]+", "-", slug).strip("-.") or "post"
    digest = hashlib.sha256(f"{doc}\n{DRAW_DIGEST}\n{browser_version}".encode()).hexdigest()[:10]
    return OUT / f"{safe}.{digest}.png"


def write_card_map(cards):
    """Tell Jekyll each post's card and its alt text (the words on it), and remove any card
    file not in the map (old versions, deleted posts, and posts whose card failed this time,
    which then fall back to the site card)."""
    CARD_MAP.parent.mkdir(exist_ok=True)
    CARD_MAP.write_text(json.dumps(cards, indent=2, sort_keys=True, ensure_ascii=False) + "\n",
                        encoding="utf-8")
    keep = {c["path"].rsplit("/", 1)[1] for c in cards.values()}
    for old in OUT.glob("*.png"):
        if re.fullmatch(r".+\.[0-9a-f]{10}\.png", old.name) and old.name not in keep:
            old.unlink()


def main():
    ap = argparse.ArgumentParser(description="Draw a link-preview card for every blog post.")
    ap.add_argument("--theme", choices=("light", "dark"), default=DEFAULT_THEME,
                    help="default theme for posts without card_theme")
    ap.add_argument("--list", type=pathlib.Path, default=SITE_LIST,
                    help="the og-cards.json from a Jekyll build (default: _site/og-cards.json)")
    ap.add_argument("--channel", help='browser to use, e.g. "chrome" for the installed Google Chrome '
                    "(used in GitHub Actions, so no Chromium download is needed)")
    ap.add_argument("--title", help="draw one test card with this title instead of the posts")
    ap.add_argument("--kicker", help="kicker for the --title test card")
    ap.add_argument("--art", help="graphic for the --title test card")
    ap.add_argument("--out", type=pathlib.Path, help="where to save the --title test card")
    args = ap.parse_args()

    palette, fonts = site_palette(), font_faces()
    # If the browser itself can't start, this stops here and leaves earlier cards as they are.
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel=args.channel)
        if args.title:
            sys.exit(draw_test_card(args, new_page(browser), palette, fonts))
        if not args.list.is_file():
            ap.error(f"{args.list} not found: run `bundle exec jekyll build` first")
        jobs = json.loads(args.list.read_text(encoding="utf-8"))
        OUT.mkdir(parents=True, exist_ok=True)
        cards, failed = {}, 0
        page = new_page(browser)
        for fm in jobs:
            slug = str(fm.get("slug") or "")
            try:
                doc, words, extra_chars = card_html(fm, args.theme, palette, fonts)
                out = card_path(slug, doc, browser.version)
                if out.exists():
                    note = "unchanged"
                else:
                    png, size = render(page, doc, extra_chars)
                    out.write_bytes(png)
                    note = f"title {size}px"
                cards[slug] = {"path": "/" + out.relative_to(ROOT).as_posix(), "alt": words}
                print(f"{out}  ({note})")
            except Exception as e:   # one bad post must not cost the others their cards
                failed += 1
                print(f"::error::no card for {slug or fm}: {e}", file=sys.stderr)
                if isinstance(e, PlaywrightError):   # the page may be broken; start a fresh one
                    try:
                        page.close()
                        page = new_page(browser)
                    except PlaywrightError:      # the browser itself is gone: stop drawing
                        failed += 1
                        print("::error::the browser stopped; posts not yet drawn use the site card",
                              file=sys.stderr)
                        break
        try:
            browser.close()
        except PlaywrightError:
            pass
    write_card_map(cards)   # the cards that did get drawn still count
    sys.exit(1 if failed else 0)


def draw_test_card(args, page, palette, fonts):
    if not args.out:
        sys.exit("--title needs --out")
    fm = {"slug": "test", "title": args.title, "card_kicker": args.kicker, "card_art": args.art}
    try:
        doc, _, extra_chars = card_html(fm, args.theme, palette, fonts)
        png, size = render(page, doc, extra_chars)
    except (RuntimeError, ValueError, PlaywrightError) as e:
        print(f"::error::no card: {e}", file=sys.stderr)
        return 1
    args.out.write_bytes(png)
    print(f"{args.out}  (title {size}px)")
    return 0


if __name__ == "__main__":
    main()
