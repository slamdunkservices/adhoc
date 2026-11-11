#!/usr/bin/env python3
"""Render every ad page in this folder (<slug>.html, 1080x1080) to out/<slug>.png with headless Chrome.

Run from anywhere:  python3 brand/reddit_ad/build.py [slug ...]
Copy and numbers live in the HTML files and must match the site repo (faq.qmd, free-trial.qmd). NFL and NHL are
still being graded, so their ads carry no record claims. chart-units.html draws units-series.js.
"""
import glob
import os
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def render(src, work):
    slug = os.path.splitext(os.path.basename(src))[0]
    out = os.path.join(OUT, slug + ".png")
    if os.path.exists(out):
        os.remove(out)
    # Chrome often hangs after writing the screenshot, so kill it once the PNG appears.
    proc = subprocess.Popen(
        [CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
         f"--user-data-dir={work}/profile-{slug}", "--window-size=1080,1080", "--virtual-time-budget=2000",
         f"--screenshot={out}", f"file://{src}"],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(40):
        if os.path.exists(out) and os.path.getsize(out) > 0:
            break
        time.sleep(0.5)
    time.sleep(1)
    proc.kill()
    proc.wait()
    print(("wrote " if os.path.exists(out) else "FAILED ") + os.path.relpath(out, HERE))


def main():
    wanted = set(sys.argv[1:])
    os.makedirs(OUT, exist_ok=True)
    with tempfile.TemporaryDirectory() as work:
        for src in sorted(glob.glob(os.path.join(HERE, "*.html"))):
            if not wanted or os.path.splitext(os.path.basename(src))[0] in wanted:
                render(src, work)


if __name__ == "__main__":
    main()
