# Slam Dunk Bets — Whop storefront banner

The banner image for the `whop.com/slam-dunk-bets` storefront: a **1200 × 630
PNG** that mirrors the front of `../eddm_mailer` re-proportioned for the wide
frame. Same approach as the mailer: copy in `banner.json`, design in
`banner.html`, headless Chrome renders it.

```bash
python3 build_banner.py            # renders banner.json
python3 build_banner.py --open     # ...and reveals the PNG in Finder
```

Output in `out/` (gitignored): `<slug>.png`, exactly 1200 × 630. The builder
renders at 2× and downsamples with `sips` so the type is cleanly antialiased,
and fails loudly if the result is any other size.

## Config fields (`banner.json`)

| Field | Notes |
|---|---|
| `slug` | Output filename stem |
| `league_pill`, `kicker`, `headline_1`, `headline_2`, `body` | Same as the mailer front. Two headline lines at 88 px — ~20 characters each before they run long; the body fits two lines at ~230 characters |
| `tiles` | Three `{big, label}` stat tiles. `label` may contain `<br>`. **Verify the numbers before re-uploading** (`../social_style_guide.md` §6) |
| `url`, `handle`, `bar_tag` | The bottom bar. `bar_tag` is the pink item at right, where the mailer has its flip line |

There is no legal line, as on the mailer front; the storefront's own listing
copy should carry the age and 1-800-GAMBLER sentence (style guide §5).

## Files

| File | What it is |
|---|---|
| `banner.html` | The template; CSS pixels, 1200 × 630 |
| `build_banner.py` | JSON → HTML → PNG. Inlines `../brand_images/logo-horizontal-dark.svg` so the embedded Barlow Condensed applies to it |
| `../make_social_posts/fonts.css` | Barlow Condensed, base64-embedded; shared by every brand builder |
