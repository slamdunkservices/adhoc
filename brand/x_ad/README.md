# Slam Dunk Bets — X (Twitter) promoted ad

A basketball-themed promoted ad for X: two images (1200×628 website card,
1200×1200 square) plus post text and card headlines. Same approach as
`../whop_banner`: copy in `ad.json`, design in `ad.html`, headless Chrome
renders it.

```bash
python3 build_ad.py            # renders ad.json
python3 build_ad.py --open     # ...and reveals the PNGs in Finder
```

Outputs in `out/` (gitignored):

| File | What it is |
|---|---|
| `<slug>-card.png` | 1200×628 (1.91:1). Website card — run this one for clicks to `slamdunk.bet` |
| `<slug>-square.png` | 1200×1200 (1:1). Image ad or square website card |
| `<slug>-copy.md` | Post text and card headline variants with X character counts |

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
3. Nothing aimed at minors (X's *Prohibited content for minors*). The photo
   is an empty outdoor hoop; no kids, cartoons or mascots.

## What the creative deliberately leaves out

- **No odds, units, ROI or profit numbers.** Past-performance claims are what
  ad reviewers read as inducement. The pitch is curiosity — *who scores
  first?* — and the product: projections, every game, every 30 minutes.
- **No "first month free".** It's a subscription trial, not a free bet, but
  bonus/free-offer language is a common rejection trigger; leave it to the
  landing page.
- **No players, team or league logos, or league names in the image.** Real
  player photos are wire/club photos we don't own, and an athlete's likeness
  in an ad implies an endorsement. The photo is CC0 (see below). The brand
  logo's own `NBA · WNBA · MLB · NFL · NHL` line stays, as on every asset.

## The photo

`photos/hoop-blue-sky.jpg` — "Freestanding basketball net" by Andy Hu,
via Wikimedia Commons (originally Unsplash), **CC0 1.0**: free for commercial
use, no attribution required. Source URLs in `photos/sources.json`. Unlike
the pick-card photos it is committed — it's ours to use and ~215 KB.
