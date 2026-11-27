#!/usr/bin/env python3
"""Render Slam Dunk Bets X (Twitter) promoted ads from ads/*.json.

Produces, in out/, for each ad config:
  <slug>-card.png        1200x628 website card
  <slug>-square.png      1200x1200 square
  <slug>-copy.md         post text and card headline variants with X character counts

Same approach as ../whop_banner: JSON into ad.html, headless Chrome renders at
2x, sips downsamples so the type is cleanly antialiased.

Usage:
  python3 build_ad.py                       # every ads/*.json
  python3 build_ad.py ads/nhl-goal.json     # just one
  python3 build_ad.py --open                # ...and reveal the PNGs in Finder
"""
import glob
import html
import json
import os
import re
import subprocess
import sys
import tempfile
import unicodedata

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(ROOT, "out")
TEMPLATE = os.path.join(ROOT, "ad.html")
LOGO = os.path.join(ROOT, "..", "brand_images", "logo-horizontal-dark.svg")
FONTS = os.path.join(ROOT, "..", "make_social_posts", "fonts.css")
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
SCALE = 2
ADS_DIR = os.path.join(ROOT, "ads")
SIZES = [
    {"id": "card", "w": 1200, "h": 628, "use": "Website card (1.91:1) — the format to run for clicks"},
    {"id": "square", "w": 1200, "h": 1200, "use": "Square (1:1) — image ad or website card"},
]

POST_MAX = 280          # X post text, weighted (emoji and CJK count 2)
HEADLINE_MAX = 70       # website card headline
# Words that read as inducement or a profit promise. The ad must not use them
# (../social_style_guide.md §5 ban-list, plus odds/stake language — the image
# and copy sell projections, never a bet).
BANNED = ["guarantee", "lock", "risk-free", "risk free", "can't lose", "free money", "get rich",
          "easy money", "sure thing", "parlay", "odds", "units", "roi", "profit", "bonus", "free bet",
          "wager", "sportsbook"]
REQUIRED_LEGAL = "1-800-GAMBLER"


def die(msg):
    sys.exit("build_ad: " + msg)


def esc(s):
    return html.escape(str(s), quote=True)


def logo_svg():
    """Inline the brand SVG so the embedded Barlow applies to its text, and drop
    its full-canvas background rect so the photo/page shows through."""
    with open(LOGO) as fh:
        svg = fh.read()
    svg = re.sub(r"<\?xml[^>]*\?>\s*", "", svg)
    svg = re.sub(r'<rect width="\d+" height="\d+" fill="#[0-9a-fA-F]{6}"></rect>\s*', "", svg, count=1)
    return svg


def duotone(stops):
    """An SVG gradient-map filter (#duo): the photo goes to luminance, then
    shadows -> stops[0] ... highlights -> stops[-1]. Lets a black-and-white
    photo wear the brand colors. Set by "photo_duotone" in a config's image block."""
    rgb = [[int(c.lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4)] for c in stops]
    funcs = "".join('<feFunc%s type="table" tableValues="%s"/>' % (ch, " ".join("%.4f" % c[i] for c in rgb))
                    for i, ch in enumerate("RGB"))
    return ('<svg width="0" height="0" style="position:absolute"><filter id="duo" color-interpolation-filters="sRGB">'
            '<feColorMatrix type="matrix" values=".2126 .7152 .0722 0 0 .2126 .7152 .0722 0 0 .2126 .7152 .0722 0 0 0 0 0 1 0"/>'
            '<feComponentTransfer>%s</feComponentTransfer></filter></svg>' % funcs)


def x_len(text):
    """X's weighted length: most Latin text counts 1, emoji/wide chars count 2,
    any URL counts 23. Close enough to catch an over-long draft."""
    text = re.sub(r"https?://\S+", "x" * 23, text)
    n = 0
    for ch in text:
        if unicodedata.category(ch) == "Mn" or ch == "️":
            continue
        n += 2 if (ord(ch) > 0x2FFF or unicodedata.east_asian_width(ch) in "WF") else 1
    return n


def lint(label, text, allow=()):
    low = text.lower()
    hits = [w for w in BANNED if w not in allow and re.search(r"(?<![a-z])" + re.escape(w) + r"(?![a-z])", low)]
    if hits:
        die("%s uses banned ad word(s): %s" % (label, ", ".join(hits)))


def run_chrome(args, timeout=60, tries=2):
    proc = None
    for attempt in range(tries):
        with tempfile.TemporaryDirectory(prefix="xad-chrome-") as prof:
            try:
                return subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                                       "--allow-file-access-from-files", "--user-data-dir=" + prof] + args,
                                      capture_output=True, text=True, timeout=timeout)
            except subprocess.TimeoutExpired:
                sys.stderr.write("build_ad: Chrome timed out (attempt %d/%d)\n" % (attempt + 1, tries))
    return proc


def png_dims(path):
    out = subprocess.run(["sips", "-g", "pixelWidth", "-g", "pixelHeight", path],
                         capture_output=True, text=True).stdout
    w = h = None
    for line in out.splitlines():
        if "pixelWidth:" in line:
            w = int(line.split(":")[1])
        if "pixelHeight:" in line:
            h = int(line.split(":")[1])
    return w, h


def render(cfg, size, src_template):
    img = cfg["image"]
    w, h = size["w"], size["h"]
    photo = os.path.join(ROOT, img["photo"])
    if not os.path.exists(photo):
        die("photo not found: %s (see photos/sources.json to re-fetch)" % img["photo"])
    crop = cfg.get("crop", {}).get(size["id"], {})
    crop_css = ""
    if crop:
        crop_css = "body.%s .photo{ %s%s}" % (
            size["id"],
            "background-size:%s; " % crop["size"] if "size" in crop else "",
            "background-position:%s; " % crop["pos"] if "pos" in crop else "")
    if img.get("accent"):   # headline line 2 and the photo's edge line; default brand green
        crop_css += " :root{ --accent:%s; }" % esc(img["accent"])
    px = img.get("%s_headline_px" % size["id"])   # e.g. "card_headline_px": 86 for a long headline
    if isinstance(px, list):   # [line 1, line 2]: each line set solid at its own size, no wrapping
        crop_css += " body.%s .headline .l1{ font-size:%dpx; white-space:nowrap; } body.%s .headline .l2{ font-size:%dpx; white-space:nowrap; }" % (
            size["id"], px[0], size["id"], px[1])
    elif px:
        crop_css += " body.%s .headline{ font-size:%dpx !important; }" % (size["id"], px)
    frame = size["id"]
    if frame == "square":
        # One line at 136px holds ~18 characters of Barlow Condensed 800.
        one_line = len(img["headline_1"]) + 1 + len(img["headline_2"])  # ad.html only
        if img.get("big") or img.get("square_two_lines", one_line > 18):
            frame += " long"
    duo = img.get("photo_duotone")
    photo_filter = img.get("photo_filter", "none")
    if duo:
        # tone first, then the color map, so contrast/brightness shape which stop a pixel lands on
        photo_filter = ("" if photo_filter == "none" else photo_filter + " ") + "url(#duo)"
    show_logo = img.get("logo", True)
    if not show_logo:
        frame += " nologo"
    if img.get("big"):
        frame += " big"   # larger headline and body
    if not img.get("cta"):
        frame += " nocta"
    if size["id"] == "card" and img.get("card_narrow"):
        frame += " narrow"   # type in a column under a third of the width; the photo takes the rest
    if duo and show_logo:
        frame += " duo"   # ad.html darkens the corner behind the logo: a duotone has no dark sky to sit on
    subs = {
        "W": str(w), "H": str(h), "frame": esc(frame), "crop_css": crop_css,
        "photo_url": "file://" + photo,
        "photo_filter": esc(photo_filter),
        "photo_defs": duotone(duo) if duo else "",
        "logo_svg": logo_svg() if show_logo else "",
    }
    for k in ("kicker", "headline_1", "headline_2", "body", "cta", "url_name", "url_tld", "handle", "legal"):
        subs[k] = esc(img.get(k, ""))
    src = src_template
    for k, v in subs.items():
        src = src.replace("{{%s}}" % k, v)
    src = src.replace('href="../make_social_posts/fonts.css"', 'href="file://%s"' % os.path.abspath(FONTS))
    left = re.findall(r"{{\w+}}", src)
    if left:
        die("unsubstituted placeholders: %s" % ", ".join(sorted(set(left))))

    stem = "%s-%s" % (cfg["slug"], size["id"])
    html_path = os.path.join(OUT_DIR, stem + ".html")
    with open(html_path, "w") as fh:
        fh.write(src)
    big = os.path.join(OUT_DIR, stem + "-%dx.png" % SCALE)
    png = os.path.join(OUT_DIR, stem + ".png")
    for p in (big, png):
        if os.path.exists(p):
            os.remove(p)
    proc = run_chrome(["--force-device-scale-factor=%d" % SCALE, "--window-size=%d,%d" % (w, h),
                       "--screenshot=" + big, "file://" + html_path])
    if not os.path.exists(big):
        die("Chrome failed to render %s\n%s" % (stem, proc.stderr[-2000:] if proc else ""))
    if png_dims(big) != (w * SCALE, h * SCALE):
        die("%s 2x render is %sx%s" % ((stem,) + png_dims(big)))
    subprocess.run(["sips", "-z", str(h), str(w), big, "--out", png], capture_output=True, check=True)
    if png_dims(png) != (w, h):
        die("%s is %sx%s, expected %sx%s" % ((stem,) + png_dims(png) + (w, h)))
    os.remove(big)
    os.remove(html_path)
    kb = os.path.getsize(png) / 1024
    if kb > 5 * 1024:
        die("%s is %.0f KB; X caps images at 5 MB" % (stem, kb))
    print("%s  %d x %d px, %.0f KB" % (os.path.relpath(png, ROOT), w, h, kb))
    return png


def copy_sheet(cfg):
    lines = ["# %s — X ad copy" % cfg["slug"], "",
             "Landing URL: %s" % cfg["landing_url"], ""]
    lines += ["## Post text", "", "Every variant must carry the disclaimer line. Limit %d (weighted)." % POST_MAX, ""]
    for v in cfg["post_text"]:
        n = x_len(v["text"])
        if n > POST_MAX:
            die("post_text %s is %d chars (max %d)" % (v["id"], n, POST_MAX))
        if REQUIRED_LEGAL not in v["text"]:
            die("post_text %s is missing the %s disclaimer" % (v["id"], REQUIRED_LEGAL))
        lint("post_text " + v["id"], v["text"], cfg.get("lint_allow", ()))
        lines += ["### `%s` — %d/%d" % (v["id"], n, POST_MAX), "", "```", v["text"], "```", ""]
    lines += ["## Website card headline", "", "Limit %d." % HEADLINE_MAX, ""]
    for hl in cfg["card_headlines"]:
        if len(hl) > HEADLINE_MAX:
            die("card headline over %d chars: %s" % (HEADLINE_MAX, hl))
        lint("card headline", hl, cfg.get("lint_allow", ()))
        lines.append("- %s — %d/%d" % (hl, len(hl), HEADLINE_MAX))
    lines += ["", "## Images", ""]
    for s in SIZES:
        lines.append("- `%s-%s.png` — %d×%d. %s" % (cfg["slug"], s["id"], s["w"], s["h"], s["use"]))
    path = os.path.join(OUT_DIR, cfg["slug"] + "-copy.md")
    with open(path, "w") as fh:
        fh.write("\n".join(lines) + "\n")
    print(os.path.relpath(path, ROOT))


def build(cfg_path):
    with open(cfg_path) as fh:
        cfg = json.load(fh)
    img = cfg["image"]
    allow = cfg.get("lint_allow", [])
    if allow:
        sys.stderr.write("build_ad: %s allows banned word(s): %s\n" % (cfg["slug"], ", ".join(allow)))
    for k in ("kicker", "headline_1", "headline_2", "body", "cta"):
        lint("image " + k, img.get(k, ""), allow)
    if REQUIRED_LEGAL not in img["legal"]:
        die("image legal line must include %s" % REQUIRED_LEGAL)
    if not os.path.exists(CHROME):
        die("Google Chrome not found at %s" % CHROME)
    os.makedirs(OUT_DIR, exist_ok=True)
    # "template": another layout in this folder, e.g. ad_overlay.html (copy on the photo)
    with open(os.path.join(ROOT, cfg.get("template", os.path.basename(TEMPLATE)))) as fh:
        template = fh.read()
    pngs = [render(cfg, s, template) for s in SIZES]
    copy_sheet(cfg)
    return pngs


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    cfgs = args or sorted(glob.glob(os.path.join(ADS_DIR, "*.json")))
    if not cfgs:
        die("no ad configs in %s" % ADS_DIR)
    slugs = {}
    pngs = []
    for c in cfgs:
        with open(c) as fh:
            slug = json.load(fh)["slug"]
        if slug in slugs:
            die("slug %s is used by both %s and %s" % (slug, slugs[slug], c))
        slugs[slug] = c
        pngs += build(c)
    if "--open" in sys.argv:
        subprocess.run(["open", "-R"] + pngs)


if __name__ == "__main__":
    main()
