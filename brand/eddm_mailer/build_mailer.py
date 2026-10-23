#!/usr/bin/env python3
"""Render the Slam Dunk Bets EDDM mailer from mailer.json.

Produces, in out/:
  <slug>.pdf            two pages (front, address side), 9.25in x 6.5in — trim
                        9in x 6.25in plus 0.125in bleed on every side. Send this
                        to the printer.
  <slug>-front.png      300-dpi proofs of each side (2775 x 1950 px).
  <slug>-back.png
  <slug>-*-guides.png   same proofs with trim (pink) and safe (cyan) lines drawn.

Same approach as ../make_social_posts/build_card.py: a JSON config is
substituted into an HTML/CSS template and rendered by headless Chrome. The
mailer is vector PDF rather than a screenshot so type stays crisp at any
print resolution.

Usage:
  python3 build_mailer.py              # mailer.json
  python3 build_mailer.py other.json --open
"""
import html
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(ROOT, "out")
TEMPLATE = os.path.join(ROOT, "mailer.html")
LOGO_DIR = os.path.join(ROOT, "..", "brand_images")
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

PAGE_W_IN, PAGE_H_IN = 9.25, 6.5        # trim 9 x 6.25 + 0.125 bleed
CSS_DPI = 96
PROOF_DPI = 300
PROOF_W = round(PAGE_W_IN * PROOF_DPI)  # 2775
PROOF_H = round(PAGE_H_IN * PROOF_DPI)  # 1950


def die(msg):
    sys.exit("build_mailer: " + msg)


def esc(s):
    return html.escape(str(s), quote=True)


def logo_svg(name):
    """Inline the brand SVG (so the page's embedded Barlow applies to its
    text) and drop the solid background rect — the page supplies the color."""
    with open(os.path.join(LOGO_DIR, name)) as fh:
        svg = fh.read()
    svg = re.sub(r"<\?xml[^>]*\?>\s*", "", svg)
    # The full-canvas rect is the only one without x/y (the square logo's BETS
    # pill has both), so this matches the background whatever the canvas size.
    svg = re.sub(r'<rect width="\d+" height="\d+" fill="#[0-9a-fA-F]{6}"></rect>\s*', "", svg, count=1)
    return svg


def tiles_html(tiles):
    out = []
    for t in tiles:
        out.append('<div class="tile"><div class="big">%s</div><div class="label">%s</div></div>'
                   % (esc(t["big"]), t["label"]))   # label may carry <br>
    return "".join(out)


def ctas_html(ctas):
    out = []
    for c in ctas:
        out.append('<div class="cta"><div class="n">%s</div><div>'
                   '<div class="verb">%s</div><div class="where">%s</div>'
                   '<div class="note">%s</div></div></div>'
                   % (esc(c["n"]), esc(c["verb"]), esc(c["where"]), esc(c["note"])))
    return "".join(out)


def front_url_html(url):
    # slamdunk.bet -> slamdunk<b>.bet</b>
    if "." in url:
        head, tail = url.rsplit(".", 1)
        return "%s<b>.%s</b>" % (esc(head), esc(tail))
    return esc(url)


def run_chrome(args, timeout=60, tries=2):
    """Headless Chrome occasionally stalls on a screenshot; a timeout plus one
    retry, each in a throwaway profile, keeps a build from hanging."""
    import tempfile
    proc = None
    for attempt in range(tries):
        with tempfile.TemporaryDirectory(prefix="eddm-chrome-") as prof:
            try:
                proc = subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                                       "--allow-file-access-from-files",
                                       "--user-data-dir=" + prof] + args,
                                      capture_output=True, text=True, timeout=timeout)
                return proc
            except subprocess.TimeoutExpired:
                sys.stderr.write("build_mailer: Chrome timed out (attempt %d/%d)\n" % (attempt + 1, tries))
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


def pdf_page_sizes(path):
    """MediaBox of every page, in inches. Enough to confirm the sheet size."""
    data = open(path, "rb").read()
    boxes = re.findall(rb"/MediaBox\s*\[\s*([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s*\]", data)
    return [((float(x1) - float(x0)) / 72, (float(y1) - float(y0)) / 72) for x0, y0, x1, y1 in boxes]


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
        "front_url_html": front_url_html(cfg["front_url"]),
        "front_handle": esc(cfg["front_handle"]),
        "flip_line": esc(cfg["flip_line"]),
        "offer_kicker": esc(cfg["offer_kicker"]),
        "offer_headline": esc(cfg["offer_headline"]),
        "offer_sub": esc(cfg["offer_sub"]),
        "ctas_html": ctas_html(cfg["ctas"]),
        "qr_url": esc(cfg["qr_url"]),
        "qr_caption": esc(cfg["qr_caption"]),
        "legal": esc(cfg["legal"]),
        "return_address_html": ('<div class="ret">%s</div>' % "<br>".join(esc(l) for l in cfg["return_address"]))
                               if cfg.get("return_address") else "",
        "indicia_html": "<br>".join(esc(l) for l in cfg["indicia"]),
        "simplified_address": esc(cfg["simplified_address"]),
        "logo_front_svg": logo_svg("logo-horizontal-dark.svg"),
        "logo_back_svg": logo_svg("logo-horizontal-light.svg"),
    }

    with open(TEMPLATE) as fh:
        src = fh.read()
    for k, v in subs.items():
        src = src.replace("{{%s}}" % k, v)
    # The template references fonts.css and qrcode.min.js relative to itself,
    # but the substituted HTML is written to out/ — point them at absolute
    # paths so Chrome finds them from there.
    src = src.replace('href="../make_social_posts/fonts.css"',
                      'href="file://%s"' % os.path.abspath(os.path.join(ROOT, "..", "make_social_posts", "fonts.css")))
    src = src.replace('src="qrcode.min.js"', 'src="file://%s"' % os.path.join(ROOT, "qrcode.min.js"))
    left = re.findall(r"{{\w+}}", src)
    if left:
        die("unsubstituted placeholders: %s" % ", ".join(sorted(set(left))))

    if not os.path.exists(CHROME):
        die("Google Chrome not found at %s" % CHROME)
    os.makedirs(OUT_DIR, exist_ok=True)
    html_path = os.path.join(OUT_DIR, slug + ".html")
    with open(html_path, "w") as fh:
        fh.write(src)
    url = "file://" + html_path
    made = []

    # 1. Print-ready PDF, both sides.
    pdf_path = os.path.join(OUT_DIR, slug + ".pdf")
    if os.path.exists(pdf_path):
        os.remove(pdf_path)
    proc = run_chrome(["--no-pdf-header-footer", "--print-to-pdf=" + pdf_path, url])
    if not os.path.exists(pdf_path):
        die("Chrome failed to print the PDF\n" + proc.stderr[-2000:])
    sizes = pdf_page_sizes(pdf_path)
    if len(sizes) != 2:
        die("expected 2 PDF pages, got %d" % len(sizes))
    for w, h in sizes:
        if abs(w - PAGE_W_IN) > 0.01 or abs(h - PAGE_H_IN) > 0.01:
            die("PDF page is %.3f x %.3f in, expected %.3f x %.3f" % (w, h, PAGE_W_IN, PAGE_H_IN))
    made.append(pdf_path)

    # 2. 300-dpi PNG proofs, each side, plain and with guides.
    for side in ("front", "back"):
        for guides in (False, True):
            name = "%s-%s%s.png" % (slug, side, "-guides" if guides else "")
            png = os.path.join(OUT_DIR, name)
            if os.path.exists(png):
                os.remove(png)
            q = "?side=%s%s" % (side, "&guides=1" if guides else "")
            proc = run_chrome(["--force-device-scale-factor=%s" % (PROOF_DPI / CSS_DPI),
                               "--window-size=%d,%d" % (round(PAGE_W_IN * CSS_DPI), round(PAGE_H_IN * CSS_DPI)),
                               "--screenshot=" + png, url + q])
            if not os.path.exists(png):
                die("Chrome failed to render %s\n%s" % (name, proc.stderr[-2000:]))
            w, h = png_dims(png)
            if (w, h) != (PROOF_W, PROOF_H):
                die("%s rendered %sx%s, expected %sx%s" % (name, w, h, PROOF_W, PROOF_H))
            made.append(png)

    os.remove(html_path)
    for p in made:
        print(os.path.relpath(p, ROOT))
    print("pdf pages: " + ", ".join("%.3f x %.3f in" % s for s in sizes))
    if open_after:
        subprocess.run(["open", "-R", pdf_path])
    return made


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    cfg = args[0] if args else os.path.join(ROOT, "mailer.json")
    build(cfg, open_after="--open" in sys.argv)


if __name__ == "__main__":
    main()
