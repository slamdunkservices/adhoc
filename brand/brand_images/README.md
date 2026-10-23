# Brand images

A verbatim copy of the site repo's brand assets
(`../../slamdunkservices.github.io/images/brand/`, plus the two square SVGs it
keeps in `images/_unused/`). **The site repo is the source of truth.** Don't
edit these here — change them there (`_og/*.html` are the raster sources,
`agents.md` §Images has the headless-Chrome recipe) and re-copy:

```bash
W=../../slamdunkservices.github.io/images
cp $W/brand/logo-horizontal-{dark,light}.svg $W/_unused/logo-square-{dark,light}.svg \
   $W/brand/{logo-square,apple-touch-icon,og-default,profile-avatar,profile-avatar-400,profile-avatar-light,profile-avatar-light-400,x-header,x-header-light}.png \
   $W/brand/favicon-{32,128}.svg .
```

Last synced from site commit `bf31125` (2026-10-17).

## The mark

The **lineup** logo (October 2026, replacing the arc-and-ball lockup): `SLAM
DUNK` in Barlow Condensed 500, a dashed green rule broken by four outline sport
icons — basketball, football, baseball, puck — `BETS` letterspaced in green,
and `NBA · WNBA · MLB · NFL · NHL` underneath. The square version drops the
league line and sets `BETS` reversed in a green pill. Dark versions sit on
`#0a0a0a`; light versions on `#f0f0ee` with the green darkened to `#1a9f00`
for contrast.

The SVGs reference `'Barlow Condensed'` by name and embed no font, so they
only render correctly where that face is loaded — on the site, or inlined into
a page that carries `../make_social_posts/fonts.css` (what `build_mailer.py`
does). Viewed bare in a browser or Finder they fall back to a system sans.
Use the PNGs anywhere the font can't be guaranteed.

## Files

| File | Size | Use |
|---|---|---|
| `logo-horizontal-dark.svg` / `-light.svg` | 600×220 | Full lockup with league line. Site banner; mailer front/back |
| `logo-square-dark.svg` / `-light.svg` | 400×400 | Square lockup, `BETS` pill. Source for `logo-square.png` |
| `logo-square.png` | 512×512 | Rasterized square mark (dark). Site JSON-LD logo; anywhere an SVG won't do |
| `apple-touch-icon.png` | 180×180 | `logo-square.png` downsized |
| `og-default.png` | 1200×630 | Default social share card: horizontal logo, tagline, URL |
| `profile-avatar.png` / `-light.png` | 1080×1080 | Profile image for X and Instagram — `SLAM / DUNK` stacked over a `BETS` pill |
| `profile-avatar-400.png` / `-light-400.png` | 400×400 | Same at upload size |
| `x-header.png` / `-light.png` | 1500×500 | X profile header: lineup logo plus tagline |
| `favicon-32.svg`, `favicon-128.svg` | — | Site favicon; `../chatgpt_ad/build_ad.py` rasterizes the 128 for the ad's advertiser icon |

The site also keeps `.jpg` twins of every profile and header PNG for uploaders
that reject PNG; they're not copied here. Make one when needed:

```bash
sips -s format jpeg -s formatOptions 92 x-header.png --out x-header.jpg
```

## Who reads these

| Consumer | Files |
|---|---|
| `../eddm_mailer/build_mailer.py` | `logo-horizontal-dark.svg`, `logo-horizontal-light.svg` (inlined, background rect stripped) |
| `../chatgpt_ad/build_ad.py` | `favicon-128.svg` |
| `../make_social_posts/card_*.html` | none — the card lockup is typeset to match the square logo, not embedded. See that README's "Brand" |
