# Slam Dunk Bets — Whop Ads creative

Ad creative for [Whop Ads](https://docs.whop.com/manage-your-business/growth-marketing/ads),
one ad per config in `ads/`. Each renders to the three image formats Whop takes
plus a copy sheet. Same approach as `../x_ad`, whose layout, photos and
banned-word list this reuses.

```bash
python3 build_ad.py                        # renders every ads/*.json
python3 build_ad.py ads/receipts.json      # just one
python3 build_ad.py --open                 # ...and reveals the PNGs in Finder
```

| Config | Headline | Backdrop | When to run |
|---|---|---|---|
| `ads/nba-first-basket.json` | WHO SCORES FIRST? | Outdoor hoop, blue sky | NBA Oct–Jun, WNBA May–Oct |
| `ads/nfl-touchdown.json` | WHO FINDS PAYDIRT? | Football field and uprights | Sep–Feb |
| `ads/nhl-goal.json` | WHO LIGHTS THE LAMP? | Pond-hockey goal at sunset | Oct–Jun |
| `ads/receipts.json` | EVERY PICK. EVERY RESULT. | No photo — a ledger of graded rows, hits and misses | Year-round |

Outputs in `out/` (gitignored), per config:

| File | What it is |
|---|---|
| `<slug>-square.png` | 1080×1080. The base asset — the `creatives` entry with no `format` |
| `<slug>-vertical.png` | 1080×1920. `format: "vertical"`. Logo, copy and footer sit inside the Stories/Reels safe zone; the bottom band is empty on purpose |
| `<slug>-horizontal.png` | 1200×628. `format: "horizontal"` |
| `<slug>-copy.md` | Primary texts, headlines, descriptions, CTA, and a ready `POST /ads` body |

A config with no `image.photo` gets the ledger backdrop. Per-format photo crops
live in the config's `crop` block (`square` / `vertical` / `horizontal`).

## Whop's rules, and what they mean for us

Read 2026-11-12 from the Whop docs (*Whop Ads*, *Advertise with Whop Ads*, the
Ads API reference). Re-check before buying.

- **Sports picks and handicapping are on Whop's allowed list.** Not allowed:
  fake or unverifiable income claims, fake testimonials, adult content,
  scam-style or deceptive offers.
- **Whop is not the last reviewer.** The ads run on Whop-owned accounts on
  Meta, TikTok and Google. Each ad's `content_review` says which networks it is
  recommended for and which rules it breaks; a network can still reject it
  afterwards, which shows up in the ad's `issues`. So the creative is built to
  Meta's standard, the same one the pick cards follow: probabilities and
  projections, nothing about books, prices or stakes.
- **No results numbers.** Unit totals and ROI are the kind of claim a reviewer
  reads as an income claim. The `receipts` ad makes the point without a figure:
  every pick is graded, misses included. The builder rejects the X ban-list
  plus income wording.
- **No testimonials, no players, no league marks** in the image, as in `../x_ad`.
- **Destination is `whop.com/slam-dunk-bets`.** A whop.com store page needs no
  pixel. Pointing an ad at `slamdunk.bet` instead needs the Whop pixel
  installed there first, or the API returns a 400.
- **US only, 21+.** The generated request body sets `regions` to the US and
  `demographics.minimum_age` to 21. Whop refuses SD, RU, CU, IR and KP outright.
- **The age and 1-800-GAMBLER line** is in every image and every primary text.

## Copy limits

Whop publishes no character limits; the builder enforces Meta's truncation
points — primary text 125, headline 40, description 30. `call_to_action` must
be one of the API's options; these use `learn_more`.

## Launching

Upload the three PNGs for an ad in the Whop dashboard's Ads tab, or take their
`file_` ids and send the body from `<slug>-copy.md` to `POST /ads`. That body
creates the campaign as a **draft** with a zero budget — set `budget_amount`,
then activate it. Launching needs an ads payment method on the account and an
API key with `ad_campaign:create`.

The docs describe `square` / `vertical` / `horizontal` as crops of the base
asset. These are three separately laid-out images, each sent as its own file;
confirm in the dashboard preview that each format shows the right one.
