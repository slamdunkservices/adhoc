# Slam Dunk Bets — X (Twitter) promoted ads

Sport-themed promoted ads for X, one per config in `ads/`. Each renders to two
images (1200×628 website card, 1200×1200 square) plus post text and card
headlines. Same approach as `../whop_banner`: copy in JSON, design in
`ad.html`, headless Chrome renders it.

```bash
python3 build_ad.py                        # renders every ads/*.json
python3 build_ad.py ads/nhl-goal.json      # just one
python3 build_ad.py --open                 # ...and reveals the PNGs in Finder
```

| Config | Headline | Photo | When to run |
|---|---|---|---|
| `ads/nba-first-basket.json` | WHO SCORES FIRST? | Outdoor hoop, blue sky | NBA Oct–Jun, WNBA May–Oct |
| `ads/nfl-touchdown.json` | WHO FINDS PAYDIRT? | Football field and uprights, autumn trees | Sep–Feb |
| `ads/nhl-goal.json` | WHO LIGHTS THE LAMP? | Pond-hockey goal at sunset | Oct–Jun |
| `ads/nhl-who-scores.json` | WHO SCORES A GOAL? | Vintage diving goalie, recolored cyan (`photo_duotone`) | Oct–Jun. **Shows a person and says "odds" (`lint_allow`), both by request. Record the photo's exact CC license and source in `photos/sources.json` first — CC BY needs a credit** |
| `ads/nfl-end-zone.json` | WHO FINDS THE END ZONE? | Vintage ball carrier in the open, black and white with a green outline around the runner | Sep–Feb. **Shows people, says "odds" (`lint_allow`) and names the NFL, all by request. Record the photo's exact CC license and source in `photos/sources.json` first** |
| `ads/nfl-gonna-score.json` | WHO IS GONNA SCORE? | Same vintage ball carrier, pink outline and pink headline accent (`"accent"`) | Sep–Feb. Same flags as `nfl-end-zone` |
| `ads/nba-tipoff.json` | WHO IS GOING TO SCORE THE FIRST BASKET? (copy on the photo, `ad_overlay.html`) | NBA tip-off, top of the jump | NBA Oct–Jun. **Breaks two rules below by request: shows players, says "odds" (`lint_allow`). Confirm the photo's license first** |
| `ads/nba-data.json` | THE BEST NBA DATA (no logo, no button, `big` type) | Outdoor hoop, blue sky (same photo as `nba-first-basket`) | NBA Oct–Jun. **Names the NBA in the image, by request** |
| `ads/mlb-home-run.json` | WHO GOES DEEP? | Ballpark from a drone | **Off-season — hold until Opening Day (late March)** |

Outputs in `out/` (gitignored), per config:

| File | What it is |
|---|---|
| `<slug>-card.png` | 1200×628 (1.91:1). Website card — run this one for clicks to `slamdunk.bet` |
| `<slug>-square.png` | 1200×1200 (1:1). Image ad or square website card |
| `<slug>-copy.md` | Post text and card headline variants with X character counts |

Per-ad crops live in each config's `crop` block (`card` / `square`, each a
CSS `background-size` + `background-position`). In the square, a headline
longer than ~18 characters wraps to two lines and the photo gives up 100px;
force it either way with `"square_two_lines": true|false` under `image`.

`"photo_duotone": [shadow, …, highlight]` under `image` recolors the photo as a
gradient map through those hex colors (for black-and-white photos); the square
then darkens the corner behind the logo.

`"card_headline_px"` / `"square_headline_px"` under `image` override the headline size; a pair `[54, 79]` sets each line at its own size, unwrapped.
`"accent": "#ff3ea5"` under `image` recolors the headline's second line and the photo's edge line (default green).
An empty `"cta"` drops the button; `"card_narrow": true` under `image` stacks the
card's type in a column under a third of the width and gives the photo the rest.
`"big": true` under `image` enlarges the headline and body (the square headline
then always takes two lines).
An empty `"kicker"` drops that line, and `"logo": false` under `image` drops the
logo (`ad.html` only).

A config can pick another layout with `"template"` — `ad_overlay.html` sets the
headline and body on a full-bleed photo (no kicker or CTA pill) — and can
whitelist a banned word with `"lint_allow"`; the build prints a warning when it does.

The builder fails if any post text is over 280 (weighted), is missing the
1-800-GAMBLER line, or if the image or copy uses a banned word (guarantee,
lock, risk-free, odds, units, ROI, profit, bonus, free bet, sportsbook, …).

## The X policy, and what it means for us

Source: X Help Center, *Gambling content* (read 2026-11-09). Re-check it
before buying; it changes.

**We are gambling content no matter how the ad looks.** X's policy covers
"sites or services providing tips, odds, handicapping, sports picks,
forecasts" and "affiliates and other sites driving traffic to gambling". Soft
creative doesn't change that — X judges the advertiser and the landing page.
So:

1. **Get certified first.** Gambling ads need X's pre-approval; start it by
   filing a ticket with X's ads support saying we're a US sports-picks /
   projections service. Running without it is what gets an account suspended.
2. **Target the US only**, 21+. US rules for affiliates/aggregators:
   - advertiser domiciled in the US
   - ads carry appropriate disclaimers — hence the 21+ / 1-800-GAMBLER line
     in both the image and every post text
   - **no direct links to a gambling operator** (sportsbook) — the landing
     page is `slamdunk.bet`, never a book or an affiliate link
   - **no way to place a bet in the ad or on the landing page** — the site
     links out to SharpDuel/Whop for the subscription, which sells access, not bets
3. Nothing aimed at minors (X's *Prohibited content for minors*). No kids,
   cartoons or mascots — and **no people as subjects** in the photos, because
   anyone shown in a gambling ad must be, and look, 21+, and a stock photo's
   subjects can't be checked. (A pond-hockey shot was dropped for this.)

## What the creative deliberately leaves out

- **No odds, units, ROI or profit numbers.** Past-performance claims are what
  ad reviewers read as inducement. The pitch is curiosity — *who scores
  first?* — and the product: projections, every game, every 30 minutes.
- **No "first month free".** It's a subscription trial, not a free bet, but
  bonus/free-offer language is a common rejection trigger; leave it to the
  landing page.
- **No players, team or league logos, or league names in the image.** Real
  player photos are wire/club photos we don't own, and an athlete's likeness
  in an ad implies an endorsement. The brand logo's own
  `NBA · WNBA · MLB · NFL · NHL` line stays, as on every asset.
- **No product brands either.** A Rawlings-stamped baseball close-up was
  dropped (the logo couldn't be removed cleanly), and so was a stack of Air
  Force Academy practice pucks.

## The photos

Public domain or CC0 from Wikimedia Commons, or the Unsplash License: all free
for commercial use, no attribution required. Source URLs, artists and licenses are in
`photos/sources.json`. Unlike the pick-card photos these are committed —
they're ours to use and small.

| File | What | License |
|---|---|---|
| `hoop-blue-sky.jpg` | "Freestanding basketball net", Andy Hu (Unsplash) | CC0 |
| `football-uprights.jpg` | Empty football field with yellow uprights, Alek Kalinowski (Unsplash) | Unsplash License (downloaded from unsplash.com). Replaced a stadium shot that turned out to have a soccer game on the field |
| `hockey-goal-sunset.jpg` | Pond-hockey goal on a frozen lake at sunset, Mike Cox (Unsplash) | Unsplash License (not on Commons — downloaded from unsplash.com) |
| `goalie-dive-vintage.jpg` | Vintage newspaper photo of a goaltender diving across the crease | Creative Commons per Jim (supplied in chat) — exact license and source not yet recorded |
| `football-run-vintage.jpg` | Vintage photo of a ball carrier running into the open field | Creative Commons per Jim (supplied in chat) — exact license and source not yet recorded |
| `football-run-outlined.jpg` | The same, grayscale with a neon-green outline around the runner — made by `photos/outline.swift` (Apple Vision subject lifting; command in `sources.json`) | Derived from `football-run-vintage.jpg` |
| `football-run-outlined-pink.jpg` | The same with a magenta outline | Derived from `football-run-vintage.jpg` |
| `ballpark-aerial.jpg` | Wisconsin Rapids ballpark from a drone, Wikideas1 | CC0. Stadium signage is too small to read at ad size |
