#!/usr/bin/env python3
"""Render Slam Dunk Bets Whop Ads creative from ads/*.json.

Whop Ads (docs.whop.com/api-reference/ads) takes one base creative per ad plus
optional square / vertical / horizontal versions, and a set of copy fields.
For each config this produces, in out/:
  <slug>-square.png      1080x1080  the base asset (send with no format)
  <slug>-vertical.png    1080x1920  format "vertical"
  <slug>-horizontal.png  1200x628   format "horizontal"
  <slug>-copy.md         primary texts, headlines, descriptions, CTA and the
                         POST /ads body with file-id placeholders

Shares the render helpers and the banned-word list with ../x_ad/build_ad.py.

Usage:
  python3 build_ad.py                        # every ads/*.json
  python3 build_ad.py ads/receipts.json      # just one
  python3 build_ad.py --open                 # ...and reveal the PNGs in Finder
"""
import glob
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ROOT, "..", "x_ad"))
from build_ad import esc, lint, logo_svg, png_dims, run_chrome, REQUIRED_LEGAL  # noqa: E402

OUT_DIR = os.path.join(ROOT, "out")
ADS_DIR = os.path.join(ROOT, "ads")
TEMPLATE = os.path.join(ROOT, "ad.html")
FONTS = os.path.join(ROOT, "..", "make_social_posts", "fonts.css")
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
SCALE = 2

# w/h is the design frame Chrome lays out; out_w/out_h is the delivered PNG.
SIZES = [
    {"id": "square", "w": 1200, "h": 1200, "out_w": 1080, "out_h": 1080, "format": None,
     "use": "1:1 — the base asset; send it with no `format`"},
    {"id": "vertical", "w": 1080, "h": 1920, "out_w": 1080, "out_h": 1920, "format": "vertical",
     "use": "9:16 — Stories / Reels / TikTok"},
    {"id": "horizontal", "w": 1200, "h": 628, "out_w": 1200, "out_h": 628, "format": "horizontal",
     "use": "1.91:1 — feed link placements, Google"},
]

# Whop passes the copy through to Meta, TikTok and Google, and publishes no
# limits of its own; these are Meta's truncation points, the tightest of the three.
PRIMARY_MAX = 125
HEADLINE_MAX = 40
DESCRIPTION_MAX = 30
# The options POST /ads accepts for call_to_action that suit a subscription.
CTAS = {"learn_more", "sign_up", "subscribe", "see_more", "see_details", "visit_site", "get_offer"}
# Whop's own "not allowed" list is fake or unverifiable income claims, fake
# testimonials, adult content and deceptive offers. On top of x_ad's ban-list:
BANNED_HERE = ["income", "earn", "make money", "winnings", "cash", "testimonial", "win rate"]

LEDGER = ["hit", "miss", "hit", "hit", "miss", "hit", "miss"]
LEDGER_BARS = [(46, 20), (38, 26), (52, 14), (34, 22), (44, 18), (40, 24), (48, 16)]


def die(msg):
    sys.exit("build_ad: " + msg)


def lint_all(label, text):
    lint(label, text)
    low = text.lower()
    hits = [w for w in BANNED_HERE if re.search(r"(?<![a-z])" + re.escape(w) + r"(?![a-z])", low)]
    if hits:
        die("%s uses a word Whop's content review reads as an income claim: %s" % (label, ", ".join(hits)))


def ledger_html():
    rows = []
    for kind, (a, b) in zip(LEDGER, LEDGER_BARS):
        rows.append('<div class="row %s"><div class="mark">%s</div>'
                    '<div class="bar" style="width:%d%%"></div><div class="bar b" style="width:%d%%"></div>'
                    '<div class="tag">%s</div></div>'
                    % (kind, "✓" if kind == "hit" else "✕", a, b, "HIT" if kind == "hit" else "MISS"))
    return "".join(rows)


def render(cfg, size, template):
    img = cfg["image"]
    w, h = size["w"], size["h"]
    frame = size["id"]
    photo = img.get("photo")
    if photo:
        path = os.path.abspath(os.path.join(ROOT, photo))
        if not os.path.exists(path):
            die("photo not found: %s" % photo)
        photo_image = 'url("file://%s")' % path
    else:
        photo_image = "none"
        frame += " nophoto"
    crop = cfg.get("crop", {}).get(size["id"], {})
    crop_css = ""
    if crop:
        crop_css = "body.%s .photo{ %s%s}" % (
            size["id"],
            "background-size:%s; " % crop["size"] if "size" in crop else "",
            "background-position:%s; " % crop["pos"] if "pos" in crop else "")
    if size["id"] == "square":
        # One line at 136px holds ~18 characters of Barlow Condensed 800.
        one_line = len(img["headline_1"]) + 1 + len(img["headline_2"])
        if img.get("square_two_lines", one_line > 18):
            frame += " long"
    subs = {
        "W": str(w), "H": str(h), "frame": esc(frame), "crop_css": crop_css,
        "photo_image": photo_image, "photo_filter": esc(img.get("photo_filter", "none")),
        "logo_svg": logo_svg(), "ledger_html": ledger_html(),
    }
    for k in ("kicker", "headline_1", "headline_2", "body", "cta", "url_name", "url_tld", "handle", "legal"):
        subs[k] = esc(img[k])
    src = template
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
    ow, oh = size["out_w"], size["out_h"]
    subprocess.run(["sips", "-z", str(oh), str(ow), big, "--out", png], capture_output=True, check=True)
    if png_dims(png) != (ow, oh):
        die("%s is %sx%s, expected %sx%s" % ((stem,) + png_dims(png) + (ow, oh)))
    os.remove(big)
    os.remove(html_path)
    print("%s  %d x %d px, %.0f KB" % (os.path.relpath(png, ROOT), ow, oh, os.path.getsize(png) / 1024))
    return png


def check_copy(cfg):
    c = cfg["copy"]
    for field, limit in (("primary_texts", PRIMARY_MAX), ("headlines", HEADLINE_MAX), ("descriptions", DESCRIPTION_MAX)):
        if not c.get(field):
            die("%s: copy.%s is empty" % (cfg["slug"], field))
        for t in c[field]:
            if len(t) > limit:
                die("%s: %s entry is %d chars (max %d): %s" % (cfg["slug"], field, len(t), limit, t))
            lint_all("%s %s" % (cfg["slug"], field), t)
    if c["call_to_action"] not in CTAS:
        die("%s: call_to_action %r is not one of %s" % (cfg["slug"], c["call_to_action"], ", ".join(sorted(CTAS))))


def copy_sheet(cfg):
    c = cfg["copy"]
    slug = cfg["slug"]
    lines = ["# %s — Whop ad copy" % slug, "",
             "Destination URL: %s" % cfg["landing_url"],
             "Call to action: `%s`" % c["call_to_action"], ""]
    for title, field, limit in (("Primary text", "primary_texts", PRIMARY_MAX),
                                ("Headline", "headlines", HEADLINE_MAX),
                                ("Description", "descriptions", DESCRIPTION_MAX)):
        lines += ["## %s" % title, "", "Each entry is a variation. Limit %d." % limit, ""]
        lines += ["- %s — %d/%d" % (t, len(t), limit) for t in c[field]]
        lines.append("")
    lines += ["## Images", ""]
    for s in SIZES:
        lines.append("- `%s-%s.png` — %d×%d. %s" % (slug, s["id"], s["out_w"], s["out_h"], s["use"]))
    body = {
        "title": cfg["title"],
        "primary_texts": [{"text": t} for t in c["primary_texts"]],
        "headlines": [{"text": t} for t in c["headlines"]],
        "descriptions": [{"text": t} for t in c["descriptions"]],
        "call_to_action": c["call_to_action"],
        "url": cfg["landing_url"],
        "creatives": [dict({"id": "file_<%s>" % s["id"]}, **({"format": s["format"]} if s["format"] else {}))
                      for s in SIZES],
        "ad_group": {
            "title": "US 21+",
            "budget_amount": 0,
            "budget_type": "daily",
            "regions": {"include": {"countries": ["US"]}},
            "demographics": {"minimum_age": 21},
            "ad_campaign": {"title": "Slam Dunk Bets — Whop", "objective": "sales", "status": "draft"},
        },
    }
    lines += ["", "## `POST /ads` body", "",
              "Upload the three PNGs in the Whop dashboard, swap in their `file_` ids, and set",
              "`budget_amount`. The campaign is created as a **draft** — nothing spends until it is",
              "set active. The ad group targets the US, 21 and over.", "",
              "```json", json.dumps(body, indent=2, ensure_ascii=False), "```"]
    path = os.path.join(OUT_DIR, slug + "-copy.md")
    with open(path, "w") as fh:
        fh.write("\n".join(lines) + "\n")
    print(os.path.relpath(path, ROOT))


def build(cfg_path):
    with open(cfg_path) as fh:
        cfg = json.load(fh)
    img = cfg["image"]
    for k in ("kicker", "headline_1", "headline_2", "body", "cta"):
        lint_all("%s image %s" % (cfg["slug"], k), img[k])
    if REQUIRED_LEGAL not in img["legal"]:
        die("image legal line must include %s" % REQUIRED_LEGAL)
    check_copy(cfg)
    if not os.path.exists(CHROME):
        die("Google Chrome not found at %s" % CHROME)
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(TEMPLATE) as fh:
        template = fh.read()
    pngs = [render(cfg, s, template) for s in SIZES]
    copy_sheet(cfg)
    return pngs


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    cfgs = args or sorted(glob.glob(os.path.join(ADS_DIR, "*.json")))
    if not cfgs:
        die("no ad configs in %s" % ADS_DIR)
    pngs = []
    for c in cfgs:
        pngs += build(c)
    if "--open" in sys.argv:
        subprocess.run(["open", "-R"] + pngs)


if __name__ == "__main__":
    main()
