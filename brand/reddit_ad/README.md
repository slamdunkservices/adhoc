# Slam Dunk Bets — Reddit ads

1080×1080 Reddit ad images. One `<slug>.html` per ad, sharing `ads.css` and
`fit.js` (shrinks headline text to fit); headless Chrome renders each one.

```bash
python3 build.py               # every ad
python3 build.py nba-edge      # just the named slugs
```

Outputs in `out/<slug>.png` (gitignored).

Moved here from the site repo's `_ads/reddit/` on 2026-11-10; the site repo
holds no ads.

## Rules

- Copy and numbers live in the HTML files and must match the site repo
  (`slamdunkservices.github.io`, a sibling of this repo): `faq.qmd` and
  `free-trial.qmd`.
- NFL and NHL ads carry no record claims until those seasons are graded.
- No ad names a player or a sportsbook.

## The units chart

`chart-units.html` draws `units-series.js`, the cumulative units line exported
from the same daily CSV as the site's homepage chart (`_scripts/roi-chart/` in
the site repo; 2022-23 on the +1,610 basis). Regenerate `units-series.js`
whenever that chart is rebuilt.
