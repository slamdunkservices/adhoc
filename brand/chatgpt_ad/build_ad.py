#!/usr/bin/env python3
"""Render the ChatGPT chat-card ad assets from ad.json.

Outputs in out/ (gitignored):
  <slug>-image-1024.png   square creative (1:1, PNG)
  <slug>-image-512.png    same, downsampled to the ~512 px thumbnail size
  <slug>-favicon-128.png  advertiser favicon from ../brand_images/favicon-128.svg
  <slug>-copy.md          title/copy variants with character counts and limit checks

Same approach as ../make_social_posts: HTML/CSS template, headless Chrome.
"""
import html, json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
FONTS = os.path.join(HERE, "..", "make_social_posts", "fonts.css")
FAVICON_SVG = os.path.join(HERE, "..", "brand_images", "favicon-128.svg")

TITLE_REC, TITLE_MAX = (16, 24), 50
COPY_REC, COPY_MAX = (32, 48), 100


def die(m): sys.exit("build_ad: " + m)


def shot(html_path, png_path, size):
    if os.path.exists(png_path): os.remove(png_path)
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                    "--force-device-scale-factor=1", "--window-size=%d,%d" % (size, size),
                    "--screenshot=" + png_path, "file://" + html_path],
                   capture_output=True, text=True, timeout=60)
    if not os.path.exists(png_path): die("Chrome failed to render " + png_path)


def main():
    cfg_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "ad.json")
    cfg = json.load(open(cfg_path))
    slug = cfg["slug"]
    os.makedirs(OUT, exist_ok=True)
    if not os.path.exists(CHROME): die("Google Chrome not found at " + CHROME)

    # --- square image ---
    # "image" is the one to upload. Each entry in "image_variants" (optional)
    # is a dict of fields that override it, plus an "id" that names the file,
    # so headline options can be rendered side by side.
    base_tpl = open(os.path.join(HERE, "ad.html")).read().replace("{{fonts_css}}", open(FONTS).read())
    renders = [("", cfg["image"])] + [("-" + v["id"], {**cfg["image"], **v}) for v in cfg.get("image_variants", [])]
    for suffix, fields in renders:
        tpl = base_tpl
        for k, v in fields.items():
            if k != "id":
                tpl = tpl.replace("{{%s}}" % k, html.escape(v))
        hp = os.path.join(OUT, slug + "-image%s.html" % suffix)
        open(hp, "w").write(tpl)
        img1024 = os.path.join(OUT, slug + "-image%s-1024.png" % suffix)
        shot(hp, img1024, 1024)
        img512 = os.path.join(OUT, slug + "-image%s-512.png" % suffix)
        subprocess.run(["sips", "-Z", "512", img1024, "--out", img512], capture_output=True)

    # --- favicon ---
    fav_html = os.path.join(OUT, slug + "-favicon.html")
    svg = open(FAVICON_SVG).read().split("?>", 1)[-1]
    open(fav_html, "w").write("<!doctype html><style>%s html,body{margin:0;background:transparent}svg{display:block;width:512px;height:512px}</style>%s"
                              % (open(FONTS).read(), svg))
    # Chrome stalls on very small windows; render at 512 and downsample.
    fav512 = os.path.join(OUT, slug + "-favicon-512.png")
    shot(fav_html, fav512, 512)
    subprocess.run(["sips", "-Z", "128", fav512, "--out", os.path.join(OUT, slug + "-favicon-128.png")], capture_output=True)
    os.remove(fav512)

    # --- copy sheet ---
    lines = ["# %s — ChatGPT chat card copy" % cfg["advertiser"], "",
             "Advertiser: %s  " % cfg["advertiser"], "Landing URL: %s" % cfg["landing_url"], "",
             "Title: %d–%d chars recommended, %d max. Copy: %d–%d recommended, %d max." %
             (TITLE_REC + (TITLE_MAX,) + COPY_REC + (COPY_MAX,)), "",
             "| id | title | n | copy | n |", "|---|---|---|---|---|"]
    bad = []
    for v in cfg["variants"]:
        t, c = v["title"], v["copy"]
        if len(t) > TITLE_MAX: bad.append("%s title over %d" % (v["id"], TITLE_MAX))
        if len(c) > COPY_MAX: bad.append("%s copy over %d" % (v["id"], COPY_MAX))
        flag_t = "" if TITLE_REC[0] <= len(t) <= TITLE_REC[1] else " ⚠"
        flag_c = "" if COPY_REC[0] <= len(c) <= COPY_REC[1] else " ⚠"
        lines.append("| %s | %s | %d%s | %s | %d%s |" % (v["id"], t, len(t), flag_t, c, len(c), flag_c))
    lines += ["", "⚠ = outside the recommended range (still under the hard cap; may truncate on the card)."]
    open(os.path.join(OUT, slug + "-copy.md"), "w").write("\n".join(lines) + "\n")
    if bad: die("over hard cap: " + "; ".join(bad))
    for f in sorted(os.listdir(OUT)):
        if f.startswith(slug) and not f.endswith(".html"): print("out/" + f)


if __name__ == "__main__":
    main()
