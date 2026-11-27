# Slam Dunk Bets — pick card generator

Renders branded **1080×1350** (Instagram 4:5 portrait) pick cards from a JSON
config. Every card takes a source photo, the player, the market and a number
block, and stages them differently.

Cards are HTML/CSS screenshotted by headless Chrome, so tweaking the design
means editing CSS, not fighting an image editor.

## Modes

The number block comes in two flavours, picked by `mode` in the config or
`--prob` / `--odds` on the command line (the flag wins):

| `mode` | The number block | When |
|---|---|---|
| `prob` (default) | The model's probability of the event — `11.9%` in the accent, `1 IN 8` beside it — a `MODEL PROJECTION` footer, and the lockup reads `SLAM DUNK [DATA]`. **Nothing about books, prices, stakes or edges.** | Instagram and anything else on Meta, which reject gambling content. Set 2026-11-07 |
| `odds` | The original pick card: `SLAM DUNK [BETS]` lockup, model price, the book's price, the stake, `21+ · Gamble responsibly` footer | Only when asked for in words — Discord, X, places that allow it |

Both modes live in the same five templates: each frame carries an `only-prob`
and an `only-odds` block and the `.mode-<x>` class on the card hides the other
one. In prob mode the probability is derived from `proj` (the model's American
price) unless the config gives `prob` directly, and the builder prints what it
rendered — `16.0%, or about 1 in 6` — so the caption can quote the same
figure. A config with no `mode` renders as prob, which means re-rendering one
of the older configs without `--odds` gives you its probability version.

## Frames

Five of them, picked with the `template` field. They all render one book; they
differ in how the photo is cropped and where the type sits, so a week of posts
doesn't read as one template on repeat.

**The photo is the card** (set 2026-11-09, *"make the images take up more of
the post space"*): every frame gave its photo window 15–25% more of the
1080×1350, and the type under it got tighter to pay for it. The exact windows
are in [Tuning the photo](#tuning-the-photo). In prob mode the number block is
**one rectangle** on every frame but `poster` — the percentage, the
plain-language `1 IN 4` and the `MODEL PROJECTION` label share a single box
instead of two tiles / two rows / two stubs. `poster` keeps its two flanking
columns, because the panel between them is the design.

| `template` | Layout | Reach for it when |
|---|---|---|
| `base` (default) | 880px landscape photo band (790 in odds mode), name over it; prob mode puts the whole number in one wide bar, odds mode keeps three tiles | The house look. Action shots with room on either side |
| `fullbleed` | Photo edge to edge, scrim only on the bottom half; name and pick stacked bottom left; one horizontal bar | Tall or full-body shots that a landscape band would waste |
| `split` | Type column on the left, 660px photo column on the right cut on a diagonal; prob mode is one accent-edged block, odds mode stacks the two prices | Portrait crops, and when you want the copy to lead |
| `ticket` | 640px circular photo medallion over a stub; prob mode is one slip row, percentage left and `1 IN N` right | Junk backgrounds — the circle throws the background away |
| `poster` | Photo *contained* in a 610×990 portrait panel, name over its lower edge, the two numbers flanking it left and right | Tall full-body shots the other frames would crop the head off — the panel matches the photo's own aspect instead of forcing 4:5 |

A sixth frame, `recap`, isn't a pick card at all — see [Recap cards](#recap-cards).

### Retired: `bigprice`

`card_bigprice.html` still builds (odds mode only — it never got a probability
block), but **don't post cards with it.** It stages
the available price at 300px over a photo graded to `grayscale(.55)
brightness(.52)`, which turns the player into atmosphere and throws away the
action shot the rest of this workflow exists to crop well. Fighting the grading
back with `photo_filter: brightness(2.5)` gets you a legible jersey on a murky
background, not a good card. Retired 2026-08-10. If the price really is the
story, use a frame that keeps the player legible and let the copy carry it.

## Usage

```bash
python3 build_card.py cards/yordan-alvarez-2026-07-25.json
python3 build_card.py cards/yordan-alvarez-2026-07-25.json --odds   # the book-price card
```

Batch, and reveal the first result in Finder:

```bash
python3 build_card.py cards/*.json --open
```

Renders land in `out/<slug>.png`. The builder asserts the output is exactly
1080×1350 and fails loudly if a template and the builder drift apart.

### Reviewing a batch

```bash
python3 build_card.py cards/a.json cards/b.json cards/c.json --contact-sheet
```

Tiles the cards it just built into `out/_contact.png`, three across, each
labelled with its slug. At a third scale the crop, the scrim and the type are
all still judgeable, so a five-card night is one image to look at instead of
five. Rendered through the same headless Chrome as the cards, so it adds no
dependency.

## Photos

`photos/` is gitignored except for `sources.json`, which records where each
photo came from — the URL, the resolver that found it, and its dimensions.
Fetch them with the skill's helper rather than by hand:

```bash
python3 ../../.claude/skills/pick-post/get_photo.py --player "Riley Greene"
```

MLB and NHL action shots resolve automatically from the player id (NHL's is
1296×729, so it suits `base` and `ticket` best). WNBA and NFL need a page or
image URL, because their official CDNs only carry headshots. See
`.claude/skills/pick-post/SKILL.md` step 3.

## Making a new card

1. Drop the photo in `photos/`.
2. Copy an existing config in `cards/` and edit the fields.
3. Render, look at it, and tune the three `photo_*` fields (see below).

Step 3 is the only fiddly part — every photo crops differently, and each frame
crops to a different shape.

## Config fields

Required on every frame:

| Field | Example | Notes |
|---|---|---|
| `slug` | `yordan-alvarez-hr-2026-07-25` | Output filename, no extension |
| `photo` | `photos/yordan-alvarez.jpg` | Path relative to this folder; jpg/png/webp |
| `name` | `YORDAN ALVAREZ` | Uppercase. ~16 chars before it crowds `base`; the other frames wrap |
| `team` | `HOUSTON` | City, not nickname |
| `jersey` | `44` | Used in the meta line *and* the big background watermark |

Required in **prob mode** (one of the two):

| Field | Example | Notes |
|---|---|---|
| `proj` | `+737` | The model's American price for the event; the builder converts it to `11.9%` / `1 IN 8` |
| `prob` | `"11.9%"` (or `0.119`) | The probability directly, when you have it as one |

Required in **odds mode**:

| Field | Example | Notes |
|---|---|---|
| `proj` | `+237` | Our model's fair odds — the **expected** price |
| `book` | `KALSHI` | Book/exchange name, uppercase |
| `odds` | `+257` | The **available** price we're taking |
| `stake` | `0.8u` | |

A prob-mode config should leave `book` / `books` / `odds` / `stake` out
entirely rather than carry them unused — the pick-post skill's `lint_copy.py`
warns when they're there.

Also required on `fullbleed`, `split`, `ticket` and `poster`:

| Field | Example | Notes |
|---|---|---|
| `pick_text` | `HOME RUN` | The headline. Required so the copy is deliberate per sport — `HOME RUN`, `FIRST BASKET`, `3+ THREES`. `base` defaults it to `HOME RUN` |

Optional on every frame:

| Field | Default | Notes |
|---|---|---|
| `template` | `base` | One of the six above |
| `mode` | `prob` | `prob` or `odds` — see [Modes](#modes) |
| `accent` | `green` (`cyan` on `fullbleed`, `pink` on `split`) | `green`, `cyan` or `pink` — see below |
| `league` | `MLB` | Cyan pill, top right. `NBA`, `WNBA`, whatever |
| `tag_sub` | prob: `MODEL PROBABILITY` (`HOME RUN PROBABILITY` on `base`) · odds: `PLAYER PROP` (`HOME RUN PROP` on `base`) | Under the league pill. In prob mode name the market without the word `PROP`: `FIRST BASKET`, `ANYTIME TD` |
| `chip` | none (`1+` on `base`) | Filled accent chip next to the pick text. Leave it out and nothing renders — no empty box |
| `note` | none | Optional grey explainer line under the pick. The matchup (`@ NOP`, `vs BOS · 7:30 PM ET`) — no stats; in odds mode also the model price and book count |
| `prob_sub` | `model projection` | Prob mode: the small line under / beside the probability |
| `footer_note` | prob: `MODEL PROJECTION · REFRESHED EVERY 30 MIN` · odds: `21+ · Gamble responsibly · 1-800-GAMBLER` | Right-hand footer text |
| `brand_pill` | prob: `DATA` · odds: `BETS` | The word in the lockup's green pill |
| `photo_pos` | `50% 12%` | CSS `background-position` |
| `photo_size` | `cover` | CSS `background-size`; use e.g. `118%` to zoom in |
| `photo_filter` | `none` | CSS `filter` for per-photo grading |
| `photo_preset` | none | `auto`, or a `<template>-<shape>` key — see below |

### `photo_preset`

Every frame crops to a different window, so the same photo needs different
`photo_pos`/`photo_size` in each one — which is why a new card usually costs a
render or two before the crop is right. `photo_preset` supplies a sane starting
point for that combination:

```json
"photo_preset": "auto"
```

`auto` measures the photo and classifies it **tall** (aspect < 0.80), **square**
(0.80–1.20) or **landscape** (> 1.20), then applies the preset for that shape
and the chosen template. Name a key directly — `poster-tall`, `ticket-landscape`
— to force one.

A preset only ever fills in what the config leaves out: an explicit
`photo_pos`, `photo_size` or `photo_filter` always wins. It is also opt-in, so
every config written before it existed renders byte-for-byte identically.

It gets the first render close. It does not replace looking at the result.

`get_photo.py` prints the shape and the frames that suit it when it saves a
photo, so the template choice and the preset agree by construction.

### `base` only

| Field | Default | Notes |
|---|---|---|
| `pick_sub` | prob: empty · odds: `book line beats our model = value` | Grey explainer line. **`base` has no `note` slot — this IS its note line**, so put the matchup (and in odds mode the model/books copy) here; a `note` set on a `base` card renders nowhere |
| `stake_sub` | `units` | Small text under the stake (odds mode) |

### Market copy

No frame knows what market it's rendering — `tag_sub`, `chip` and `pick_text`
carry that, and they only read as a set if we write them the same
way every time. The tables give the odds-mode `tag_sub`; **in prob mode drop
the trailing word `PROP`** (`HOME RUN`, `FIRST BASKET BY TEAM`, `ANYTIME TD`,
`ANYTIME GOAL`) — a prop is a bet, and the card isn't about one. `chip` and
`pick_text` are the same in both modes. The MLB player props:

| Market | `tag_sub` | `chip` | `pick_text` |
|---|---|---|---|
| Home run (1+) | `HOME RUN PROP` | `1+` | `HOME RUN` |
| Stolen base (1+) | `STOLEN BASE PROP` | `SB` | `STOLEN BASE` |
| Total bases (2+) | `TOTAL BASES PROP` | `2+` | `TOTAL BASES` |
| RBI (1+) | `RBI PROP` | `1+` | `RBI` |
| Run scored (1+) | `RUN SCORED PROP` | `1+` | `RUN SCORED` |

The two stolen-base cards built before this table existed (Keaschall 09-02,
Lopez 09-03) used a generic `PLAYER PROP` / `1+` set; rendered
cards stand, but new ones follow the rows above.

Home-run cards have always carried `1+` in the chip and keep it. The steal chip
is `SB` instead: both MLB feeds call their rung "1+", and on a card with no
other market word, `1+` alone reads as the home-run prop the last twenty cards
were. The batter props keep the rung in the chip — total bases is the one `2+`
market, and it matters — because their `pick_text` already names the market.

And the WNBA first-event markets:

| Market | `tag_sub` | `chip` | `pick_text` |
|---|---|---|---|
| First basket (whole game) | `FIRST BASKET PROP` | `1ST` | `FIRST BASKET` |
| First basket by team | `FIRST BASKET BY TEAM PROP` | `TEAM` | `FIRST BASKET BY TEAM` |
| First basket by team **exact** | `FIRST BASKET BY TEAM EXACT` | `2PT` / `3PT` / `LAYUP` / `FT` | `FIRST BASKET BY TEAM` |
| First three by team | `FIRST THREE BY TEAM PROP` | `TEAM 3` | `FIRST THREE BY TEAM` |

And the NBA first-event markets. First basket and first basket by team copy
the WNBA rows; NBA adds a game-wide first three, first two-pointer and first assist:

| Market | `tag_sub` | `chip` | `pick_text` |
|---|---|---|---|
| First basket (whole game) | `FIRST BASKET PROP` | `1ST` | `FIRST BASKET` |
| First basket by team | `FIRST BASKET BY TEAM PROP` | `TEAM` | `FIRST BASKET BY TEAM` |
| First three (whole game) | `FIRST THREE PROP` | `1ST 3` | `FIRST THREE` |
| First two-pointer (whole game) | `FIRST 2-POINTER PROP` | `2PT` | `FIRST 2-POINTER` |
| First assist (whole game) | `FIRST ASSIST PROP` | `1ST` | `FIRST ASSIST` |
| First three by team | `FIRST THREE BY TEAM PROP` | `TEAM 3` | `FIRST THREE BY TEAM` |
| First basket **exact** (whole game) | `FIRST BASKET EXACT` | `2PT` / `3PT` / `LAYUP` / `DUNK` / `FT` | `FIRST BASKET` |
| First basket by team **exact** | `FIRST BASKET BY TEAM EXACT` | `2PT` / `3PT` / `LAYUP` / `DUNK` | `FIRST BASKET BY TEAM` |
| First dunk (whole game) | `FIRST DUNK PROP` | `DUNK` | `FIRST DUNK` |
| First free throw (whole game) | `FIRST FREE THROW PROP` | `FT` | `FIRST FREE THROW` |
| First rebound (whole game) | `FIRST REBOUND PROP` | `REB` | `FIRST REBOUND` |
| First block (whole game) | `FIRST BLOCK PROP` | `BLK` | `FIRST BLOCK` |
| First steal (whole game) | `FIRST STEAL PROP` | `STL` | `FIRST STEAL` |
| Not first basket | `NOT FIRST BASKET PROP` | `NOT 1ST` | `NOT FIRST BASKET` |

Those are every player-level market the NBA tracker prices. On the exact rows
the `chip` is the method, as on the WNBA exact cards. Not-first-basket is
listed for completeness — it is alerted, but a ~90% card says little; build it
only on request.

**"By team" is a different bet and the card must say so.** First basket by team
(a.k.a. first team basket) is the first score by *his team*; plain first basket
is the first score of the *game*. Never let a by-team card read `FIRST BASKET`
alone — `tag_sub`, `pick_text` and the caption all carry "by team".

Set `league` to `NBA`. The `note` carries the model that grades the book on the card —
`Model: +373 points · +399 FG` for first basket and first basket by team (some
books settle on any point, others on a made field goal), the single price for
every other row: first three (and by team), first two-pointer, dunk, free
throw, assist, rebound, block, steal, and the exact markets (the price for the
method on the card).

And the NFL touchdown scorer markets:

| Market | `tag_sub` | `chip` | `pick_text` |
|---|---|---|---|
| Anytime TD (1+) | `ANYTIME TD PROP` | `ATD` | `TOUCHDOWN` |
| Anytime TD 2+ | `ANYTIME TD PROP` | `2+` | `TOUCHDOWNS` |
| First touchdown (game) | `FIRST TD PROP` | `1ST` | `FIRST TOUCHDOWN` |
| First touchdown by team | `TEAM FIRST TD PROP` | `1ST` | `FIRST TOUCHDOWN` |

The anytime chip is `ATD`, not `1+`, for the same reason the steal chip is
`SB`: a bare `1+` reads as the home-run prop. `tag_sub`
says `TEAM` because the game-first and team-first prices sit about 2× apart
for the same player. `FIRST TOUCHDOWN` fits `base` on
one line and wraps cleanly to two on `split`. Set `league` to `NFL`, and write
the matchup in the note as `@ CHI` / `vs CHI` like the other leagues.

And NHL anytime goalscorer:

| Market | `tag_sub` | `chip` | `pick_text` |
|---|---|---|---|
| Anytime goal (1+) | `ANYTIME GOAL PROP` | `AGS` | `GOAL` |

`AGS` (anytime goalscorer) rather than `1+`, for the same reason as `ATD`. Set
`league` to `NHL`; `team` is the city (`SAN JOSE`, `TAMPA BAY`) and `jersey`
comes straight off the NHL roster.

The exact-method markets are the reason `chip` exists as a separate field —
the method belongs in the chip, not welded into `pick_text`, so the headline
stays the same size card to card while the method reads as the qualifier it is.

In prob mode the number on the card is one probability, derived from the
`proj` you pass, so pass the one for *this* market (the paragraphs below say
which) — and for the basketball first-basket markets pass the **FG** price,
since a basket is a made field goal and the points-vs-FG distinction is a
sportsbook settlement rule. The `note` then carries the matchup only.

In odds mode the `note` line carries the model price — **the model the market
actually settles on**, which is not the same one every time:

- **Points-settled** markets (plain first basket, first basket by team) can be
  won on a free throw, so they carry both: `Model: +961 points · +888 FG`,
  points first.
- **Exact-method** markets (`fg2`, `fg3`) only settle on a made field goal, so
  the points model is noise. Carry the FG number alone: `Model: +653`. Quoting
  a points price next to it invites the reader to compare two numbers only one
  of which grades the bet.
- **MLB** carries one number, from the model that grades that market: `p_hr_cal`
  for a home run, `p_sb_cal` for a steal, `p_2tb` for total bases 2+, `p_rbi`
  for an RBI, `p_run` for a run scored. They come out of the same sim snapshot
  and are not interchangeable.
- **NFL** carries one number too, and each TD market has its own model:
  anytime 1+ prices off `any_td_full`, 2+ off `two_plus_td_full`, and first
  touchdown off `first_td_full` (a competing-processes model over every player
  and D/ST in the game), and first touchdown by team off
  `team_first_td_scorer_full`. `player_brief.py` names them `model_price_td` /
  `model_price_td2` / `model_price_ftd` / `model_price_tftd`.
- **NHL** carries one number: anytime goal prices off the `any_goal`
  prediction (conditional on dressing). The edge row sits beside a first-goal
  price for the same player, which is a different market — `player_brief.py`
  names them `model_price_goal` / `model_price_first_goal`, and an anytime card
  quotes `model_price_goal` only.

`stake` is not something to derive here — take the recommended units straight
from the model outputs for that play and market, and quote the model that
matches it.

Add `· DK is the only board posting it` (or `· best of 8 books`) when the book
count is itself part of the story.

### Shopping multiple books (odds mode)

Every frame renders one book. If the pick was shopped, hand the config a
`books` list instead of `book`/`odds`/`stake` and the builder collapses it to
the single best price:

```json
"books": [
  { "book": "BETRIVERS", "odds": "+800", "stake": "1.3u", "best": true },
  { "book": "BETMGM",    "odds": "+750", "stake": "1.0u" },
  { "book": "FANATICS",  "odds": "+700", "stake": "0.6u" }
]
```

Mark one entry `"best": true` to force it. Mark none and the longest price
wins, compared on decimal odds — so `+800` beats `+750`, and `-110` beats
`-140`. An explicit `book`/`odds`/`stake` on the config always overrides the
list.

## Accents

Neon green `#39ff14`, electric cyan `#00e5ff` and magenta `#ff3ea5` are all
brand colors; `accent` picks which one carries the pick and the value price on
a given card:

| `accent` | Pick / value / chip / glows |
|---|---|
| `green` | `#39ff14` |
| `cyan` | `#00e5ff` |
| `pink` | `#ff3ea5` |

Three things never change color: the `SLAM DUNK [DATA]` / `[BETS]` lockup,
the `slamdunk.bet` wordmark in the footer, and the card frame. Those stay neon
green so a pink card still reads as ours.

## Tuning the photo

Each frame crops to a different window, so a `photo_pos` tuned for one frame is
usually wrong for another:

| Frame | Photo window | What to watch |
|---|---|---|
| `base` | ~1036×880 landscape band (×790 in odds mode) | Tall sources get cropped to a horizontal band. `photo_pos`'s **second** value picks it: `0%` is the top of the photo, `100%` the bottom. The band is 2:1-and-a-bit now, so a 3:2 action shot fits with `cover` and a nudge |
| `fullbleed` | the full 1080×1350 | Wide sources get cropped hard on the sides. `cover` is almost always right; the bottom ~35% sits under the scrim so put the subject high |
| `split` | ~660×1306 portrait column | Keep the subject right of centre — the diagonal eats the lower-left corner of the photo, and the left edge is veiled dark. On a landscape source `cover` + a `photo_pos` first value of 35–45% usually finds the player |
| `ticket` | 640×640 circle | Square crop. Aim the face at roughly `50% 15%`; everything outside the circle is gone, which is the point. The NHL hero shot (1296×729) upscales a touch at this size — fine, but a bigger source is better |
| `poster` | 610×990 panel (aspect ≈0.62) | Sized for a tall portrait source, so `cover` crops almost nothing. Aim `photo_pos` near `50% 6%` and check the head clears the top edge; the bottom ~20% sits under the name scrim. Sides of the card show the same photo blurred, so a busy crowd still reads as texture, not detail |

General guidance, still true:

- **Tight headshot** (e.g. Mookie) — `cover` is usually right; nudge
  `photo_pos` until the face sits in the upper two-thirds.
- **Full-body action shot** (e.g. Yordan) — on `base`, `cover` leaves the
  subject small with dead space under them; zoom with `photo_size: 118%` and
  pull `photo_pos` toward `0%`. On `fullbleed` the tall window handles it
  without zooming.
- **Busy or bright crowd** — dial it back with `photo_filter`, e.g.
  `brightness(0.88) saturate(0.90) contrast(1.07)`, so the white type and the
  accent stay dominant. Also helps bury stadium ad boards, which the bottom
  scrim otherwise only partly hides.
- **Press-conference shot** (e.g. Caitlin Clark) — the sponsor backdrop sits
  right behind the subject's head where no scrim reaches. `ticket` solves this
  outright by cropping to a circle; on the other frames, zoom past the backdrop
  *and* grade it down.

If a percentage `photo_size` looks like it's repeating, it isn't — every frame
sets `background-repeat:no-repeat`. It's cropping.

## Recap cards

`template: "recap"` renders a results card: no photo, no pick. Scope and
window up top, net units as the hero number, three tiles (record, ROI, units
staked), and up to eight breakdown rows. Built from the graded ledgers by the
`recap-post` skill — don't write one by hand:

```bash
python3 ../../.claude/skills/recap-post/recap_card.py --days 7 --rows market --render
```

| Field | Example | Notes |
|---|---|---|
| `title` | `NFL RESULTS` | Headline |
| `period` | `OCT 5 – 11, 2026` | Window line under it |
| `net` | `+129.3u` | Hero. A leading `-` turns it, and the frame's tone, pink |
| `record` / `roi` / `staked` | `312-2360` / `+4.8%` / `2686.9u` | The three tiles |
| `rows` | `[{"label": "FIRST TD", "sub": "NFL", "mid": "1-10", "net": "+1.6u"}]` | 1–8 rows. `sub` and `mid` optional; `net` colors itself by sign. Five or fewer rows render larger |
| `table_label` | `BY MARKET` | Line above the rows — says when a table is a subset |
| `league` / `tag_sub` / `kicker` | `ALL SPORTS` / `RESULTS` / `THE RECEIPTS` | `league` and `tag_sub` are the same slots as the pick frames; `kicker` is the small line above the title (recap only) |

`accent` takes `green` or `cyan`. Pink works but don't use it here: on this
frame pink means a losing number.

## Brand

Pulled from the [site repo](../../slamdunkservices.github.io): neon green
`#39ff14`, electric cyan `#00e5ff`, magenta `#ff3ea5` on near-black `#0a0a0a`,
Barlow Condensed type, and the dashed-stroke motif from the logo.

The logo itself is the five-sport **lineup** (October 2026): `SLAM DUNK` in
Barlow 500, a dashed green rule broken by four outline icons — basketball,
football, baseball, puck — then `BETS` letterspaced in green and
`NBA · WNBA · MLB · NFL · NHL` beneath. The files live in
[`../brand_images/`](../brand_images/README.md), copied verbatim from the site
repo's `images/brand/`; that repo is the source of truth, so change the logo
there and re-copy rather than editing here.

The cards don't embed the logo file. The header lockup is typeset — `SLAM
DUNK` white, a word reversed in a green pill — which is the square logo's
treatment, and the background arc is the logo's dashed rule bent into a curve.
The pill reads `BETS` in odds mode and `DATA` in prob mode (`brand_pill`),
since "bets" is itself a betting reference. Keep the colors as they are; the
league is already in the header tag, so the icon row isn't repeated on the
card.

Every card carries `slamdunk.bet` in the footer, with `footer_note` beside it:
`MODEL PROJECTION · REFRESHED EVERY 30 MIN` in prob mode, `21+ · Gamble
responsibly · 1-800-GAMBLER` in odds mode — keep both as they are.

## Files

| Path | Purpose |
|---|---|
| `build_card.py` | The generator |
| `card_base.html` | Default frame — `{{PLACEHOLDER}}` fields, plus `__FONTS__` / `__IMG__` injection points; one `probbar` in prob mode |
| `card_fullbleed.html` | Edge-to-edge photo, one bar |
| `card_split.html` | Diagonal split, type left / photo right; one `probblock` in prob mode |
| `card_ticket.html` | Circular medallion over a stub; one `row.prob` in prob mode |
| `card_bigprice.html` | Price-as-hero over a graded backdrop — **retired**, see Frames |
| `card_poster.html` | Contained portrait panel, prices flanking it left and right |
| `card_recap.html` | Results recap — no photo; hero net units, tiles, breakdown rows |
| `fonts.css` | Barlow Condensed 500/600/700/800, base64-embedded |
| `fetch_fonts.sh` | Regenerates `fonts.css` (only needed to add weights) |
| `cards/*.json` | One config per card |
| `photos/` | Source photos |
| `out/` | Rendered PNGs |

Fonts are embedded as base64 so renders are deterministic and work offline —
no flash of fallback type mid-screenshot. Only 500/600/700/800 are available;
a template asking for 400 or 900 gets a synthesized weight that renders soft.

### Adding a frame

Write `card_<name>.html` next to the others, copying the `:root` palette, the
`.accent-*` blocks, the `.mode-*` rule, the `.frame` and the footer from an
existing one, and give it both number blocks (`only-prob` / `only-odds`).
Register it in `TEMPLATES` in `build_card.py` with `file` / `required` /
`defaults` / `fields` (`defaults` may nest per-mode values under `by_mode`). Tokens are `{{UPPERCASE}}` versions of the lowercase keys in
`fields` — `COMMON_FIELDS` covers the shared set, and any `{{TOKEN}}` the
builder doesn't substitute trips the drift guard at render time.

## Requirements

Google Chrome at `/Applications/Google Chrome.app`, Python 3, and `sips`
(macOS built-in). No pip installs.
