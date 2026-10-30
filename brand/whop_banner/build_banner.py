#!/usr/bin/env python3
"""Render the Slam Dunk Bets Whop storefront banner from banner.json.

Produces out/<slug>.png, exactly 1200 x 630. The design is the EDDM mailer's
front (../eddm_mailer) re-proportioned for the wide frame; same JSON-into-HTML
approach, rendered by headless Chrome at 2x and downsampled with sips so the
type is cleanly antialiased at the final size.

Usage:
  python3 build_banner.py              # banner.json
  python3 build_banner.py other.json --open
"""
import html
import json
import os
import re
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(ROOT, "out")
TEMPLATE = os.path.join(ROOT, "banner.html")
LOGO = os.path.join(ROOT, "..", "brand_images", "logo-horizontal-dark.svg")
FONTS = os.path.join(ROOT, "..", "make_social_posts", "fonts.css")
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

W, H = 1200, 630
SCALE = 2


def die(msg):
    sys.exit("build_banner: " + msg)


def esc(s):
    return html.escape(str(s), quote=True)


def logo_svg():
    """Inline the brand SVG so the embedded Barlow applies to its text, and
    drop its full-canvas background rect so the page color shows through."""
    with open(LOGO) as fh:
        svg = fh.read()
    svg = re.sub(r"<\?xml[^>]*\?>\s*", "", svg)
    svg = re.sub(r'<rect width="\d+" height="\d+" fill="#[0-9a-fA-F]{6}"></rect>\s*', "", svg, count=1)
    return svg


def tiles_html(tiles):
    out = []
    for t in tiles:
        out.append('<div class="tile"><div class="big">%s</div><div class="label">%s</div></div>'
                   % (esc(t["big"]), t["label"]))   # label may carry <br>
    return "".join(out)


def url_html(url):
    # slamdunk.bet -> slamdunk<b>.bet</b>
    if "." in url:
        head, tail = url.rsplit(".", 1)
        return "%s<b>.%s</b>" % (esc(head), esc(tail))
    return esc(url)


def run_chrome(args, timeout=60, tries=2):
    proc = None
    for attempt in range(tries):
        with tempfile.TemporaryDirectory(prefix="whop-chrome-") as prof:
            try:
                proc = subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                                       "--allow-file-access-from-files",
                                       "--user-data-dir=" + prof] + args,
                                      capture_output=True, text=True, timeout=timeout)
                return proc
            except subprocess.TimeoutExpired:
                sys.stderr.write("build_banner: Chrome timed out (attempt %d/%d)\n" % (attempt + 1, tries))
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


def build(cfg_path, open_after=False):
    with open(cfg_path) as fh:
        cfg = json.load(fh)
    slug = cfg["slug"]

    subs = {
        "league_pill": esc(cfg["league_pill"]),
        "kicker": esc(cfg["kicker"]),
        "headline_1": esc(cfg["headline_1"]),
        "headline_2": esc(cfg["headline_2"]),
        "body": esc(cfg["body"]),
        "tiles_html": tiles_html(cfg["tiles"]),
        "url_html": url_html(cfg["url"]),
        "handle": esc(cfg["handle"]),
        "bar_tag": esc(cfg["bar_tag"]),
        "logo_svg": logo_svg(),
    }
    with open(TEMPLATE) as fh:
        src = fh.read()
    for k, v in subs.items():
        src = src.replace("{{%s}}" % k, v)
    # The substituted HTML is written to out/, so point the font sheet at an
    # absolute path.
    src = src.replace('href="../make_social_posts/fonts.css"', 'href="file://%s"' % os.path.abspath(FONTS))
    left = re.findall(r"{{\w+}}", src)
    if left:
        die("unsubstituted placeholders: %s" % ", ".join(sorted(set(left))))

    if not os.path.exists(CHROME):
        die("Google Chrome not found at %s" % CHROME)
    os.makedirs(OUT_DIR, exist_ok=True)
    html_path = os.path.join(OUT_DIR, slug + ".html")
    with open(html_path, "w") as fh:
        fh.write(src)

    big = os.path.join(OUT_DIR, slug + "-%dx.png" % SCALE)
    png = os.path.join(OUT_DIR, slug + ".png")
    for p in (big, png):
        if os.path.exists(p):
            os.remove(p)
    proc = run_chrome(["--force-device-scale-factor=%d" % SCALE, "--window-size=%d,%d" % (W, H),
                       "--screenshot=" + big, "file://" + html_path])
    if not os.path.exists(big):
        die("Chrome failed to render the banner\n" + (proc.stderr[-2000:] if proc else ""))
    if png_dims(big) != (W * SCALE, H * SCALE):
        die("2x render is %sx%s, expected %sx%s" % (png_dims(big) + (W * SCALE, H * SCALE)))
    subprocess.run(["sips", "-z", str(H), str(W), big, "--out", png], capture_output=True, check=True)
    if png_dims(png) != (W, H):
        die("banner is %sx%s, expected %sx%s" % (png_dims(png) + (W, H)))
    os.remove(big)
    os.remove(html_path)
    print(os.path.relpath(png, ROOT))
    print("%d x %d px, %.0f KB" % (W, H, os.path.getsize(png) / 1024))
    if open_after:
        subprocess.run(["open", "-R", png])
    return png


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    cfg = args[0] if args else os.path.join(ROOT, "banner.json")
    build(cfg, open_after="--open" in sys.argv)


if __name__ == "__main__":
    main()
