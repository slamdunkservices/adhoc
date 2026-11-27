---
name: pick-post
description: Turn a Slam Dunk Bets pick alert into a finished social post — the branded 1080×1350 card PNG plus Instagram caption, hashtag comment, and tweet. By default the post is about the model's probability of the event (first basket, goal, touchdown, home run…) and the stats behind it, with no books, odds, stakes or edges anywhere — Instagram/Meta reject gambling content; the book-price version is odds mode, on request. Use whenever the user pastes an alert line like `Jhostynxon Garcia 1+ (proj +873): +1200 br (0.7u)` or asks for a social card, pick card, branded Instagram post, caption, tweet, or hashtag comment for a home run, stolen base, total bases, RBI, run scored, WNBA first basket / first-basket-exact / first-three, any NBA player-level first-event market (first basket, first basket by team, first basket exact, first basket by team exact, not first basket, first three, first three by team, first two-pointer, first dunk, first free throw, first assist, first rebound, first block, first steal), NFL anytime touchdown (1+ / 2+), NFL first touchdown scorer, NFL first touchdown by team, or NHL anytime goalscorer play.
---

# Pick post

The repeated job in this repo: a pick alert goes in, a postable bundle comes out.

**Default deliverables** — card + Instagram caption + hashtag comment. Add a
tweet only when the request names one ("and a tweet", "twitter post"). Produce
what was asked; don't pad the set.

**Default mode: probability, not betting.** Instagram and Meta reject
gambling content, so by default nothing in the bundle — card, caption, hashtag
comment, tweet — refers to betting. No sportsbooks, no prices or odds, no
stakes or units, no edges, no "value", no "play" or "pick", no book hashtags,
no responsible-gambling line. The post is about the **probability our model
gives a player of doing the thing** — scoring the first basket, a goal, a
touchdown or the first touchdown, hitting a home run, driving in a run — and
the statistics behind that number. The edge is how a play gets *selected*
(`find_plays.py` still reads the edge tables); it never appears in anything
that gets posted. Hard rule 0 has the vocabulary list and the linter.

The original betting bundle still exists as **odds mode**. Build it only when
the request asks for it in words — "odds card", "the betting version", "with
the book price" — by passing `--odds` to `build_card.py` or setting
`"mode": "odds"` in the config. Rules below marked *(odds mode)* apply only
then; everything else applies to both.

Paths below are relative to the repo root.

Mechanics of the generator live in `brand/make_social_posts/README.md` —
templates, config fields, accents, photo tuning, the market-copy table. Read it
for *how the card renders*. This skill is *how the post gets made*, and the
things that have gone wrong before.

Three scripts sit next to this file and do the mechanical work. Run them rather
than rediscovering what they know:

| Script | What it answers |
|---|---|
| `find_plays.py` | What's postable today, at what price, for what stake |
| `player_brief.py` | Everything true about the player, plus the caveats a caption must respect |
| `get_photo.py` | Fetch, validate, name and cache the photo; suggest the frame |

All three are read-only, take `--player` with or without accents, and speak
`--json`.

Brand voice, platform register, and truth rules live in
`brand/social_style_guide.md`. Sections 2 (voice), 4.1–4.2 (X and IG), and 6
(truth rules) are the ones that bind here. §1 "Brand look" has the colors and
the logo; the files themselves are in `brand/brand_images/` (a copy of the
site repo's). The card templates typeset the lockup — `SLAM DUNK [DATA]` in
prob mode, `SLAM DUNK [BETS]` in odds mode — don't paste a logo PNG onto a
card, and don't change the lockup's colors.

---

## Hard rules

These are all things that were corrected after the fact. Get them right the
first time.

**0. The default bundle carries no gambling vocabulary.** Set 2026-11-07,
after Meta pushed back on betting content: *"the content and images should
focus specifically on the probability of players to do things … and be
centered around the statistics and probabilities, not edges vs sportsbooks.
there shouldn't be any mention of edges at all."* In prob mode, none of these
appear anywhere in the card, caption, hashtag comment or tweet:

- bet / bets / betting / wager / gamble, and `#…Bets` / `#SportsBetting` /
  `#GamblingTwitter` / `#BettingPicks` / `#PropBets` / `#FreePicks` / `#…Picks`
- odds, a price in American format (`+737`, `-110`), "line", "price"
- any sportsbook or exchange by name or hashtag (DraftKings, FanDuel, BetMGM,
  Caesars, bet365, Fanatics, BetRivers, Hard Rock, Kalshi, Novig, Polymarket…)
- stake, units, `1.3u`, Kelly, bankroll, ROI
- edge, +EV, value, fair value, mispriced, "the books"
- prop / props (`#PlayerProps`, `#NBAProps`) — a prop is a bet
- play / pick / tail / cash / ticket / lock / parlay / "Good luck"
- `21+`, "Gamble responsibly", 1-800-GAMBLER

The brand hashtag `#SlamDunkBets` contains the word too, so the default
hashtag comment leaves it out; add it back only if asked. The lockup on the
card follows the mode: `SLAM DUNK [DATA]` in prob mode, `SLAM DUNK [BETS]` in
odds mode (`brand_pill` in the config overrides the word; the colors never
change). The `slamdunk.bet` wordmark in the footer is the site's domain and
stays in both modes.

Run the linter over the copy file and the configs before handing anything
over; it fails on the hard list and warns on the soft one:

```bash
python3 .claude/skills/pick-post/lint_copy.py brand/make_social_posts/out/posts-<date>.txt brand/make_social_posts/cards/<slug>.json
```

The vocabulary that replaces it: probability, chance, "our model gives him an
11.9% chance", "about 1 in 8", projection, "the model has him at…", likely /
unlikely, "opens the scoring", "finds the net", "gets in the end zone", and
the stats themselves.

**1. The caption is about the player and the probability, not the bet.** This
has been corrected more than any other single thing — *"make the caption more
about season performance"*, *"not as much detail about the relative edge
size"*, *"focus on player performance information not bet information"*, and
now rule 0.

**Prob mode:** the first line states the probability as a plain sentence —
*"Our model gives Ayo Dosunmu an 11.9% chance to score the first basket
tonight, about 1 in 8."* — using the exact figure `build_card.py` printed when
it rendered the card, so the image and the copy agree. Then build the rest out
of performance — form, splits, role, matchup — the way the stats below
describe, and end on the matchup. It is a statement about what the model
thinks will happen, never about what to do with that: no "we like", no "we're
on", no price.

**Odds mode:** lead with a real season number and build the whole caption out
of performance. The model-vs-book gap is **not** the story and usually
shouldn't be mentioned at all.

**The caption carries no price and no closing tag block** (both modes). It
used to end on two lines naming the play and the game; that was cut — *"no
longer add that last 2 line piece at the bottom (the play and the game), ppl
know that already."* The card is in the post with the market and the matchup
already on it, so those lines spent the closing beat of the copy on what the
reader is looking at. End on the matchup or on performance and stop.

**2. The photo must show the player on their current team.** Corrected twice
(*"use a pic of him on the rangers please"*, *"ok got one in an As uniform,
final answer"*). A stale-uniform shot gets rejected — verify the team against
the roster before spending time tuning the crop.

**3. Quote the model for *this* market, and only this market.** Corrected on
DeWanna Bonner: *"this market only cares about field goals not points, please
remove the points number."* Every market below has its own model column, and a
card or caption quoting a neighbouring one is quoting a number that isn't about
the event on the card. The paragraphs below say which column each market
uses; `find_plays.py` and `player_brief.py` already pick the right one.

**Prob mode carries one probability.** `build_card.py` derives it from the
`proj` you pass (or an explicit `prob`), prints it (`11.9% · 1 in 8`), and
that figure is the one the caption states. For the basketball first-basket
markets the two settle rules (points vs field goal) are a sportsbook
distinction that doesn't exist on a probability card: pass the **FG** price —
a basket is a made field goal — and the card reads `FIRST BASKET · 11.7%`.
The caption says "score the first basket" / "score Charlotte's first basket",
not "first points".

**Odds mode** keeps the settle-rule rule: exact-method markets (`fg2`/`fg3`)
settle on a made field goal only → carry the FG number alone (`Model: +916`).
Points-settled markets (plain first basket, first basket by team) can be won on
a free throw → carry both, points first (`Model: +961 points · +888 FG`).
README §"Market copy" has the full table.

The MLB version of the same rule: home runs price off `p_hr_cal` and steals off
`p_sb_cal`, two different columns of the same sim snapshot. A steal card that
quotes the HR model — or a HR card that quotes the steal one — is quoting a
number that does not grade the bet. Each edge row names its own basis in
`probability_source` (`model_p_sb_cal`, or `model_p_sb` when the calibrator
wasn't on disk for that run); `find_plays.py` already picks the right one.

The batter props follow suit, each off its own uncalibrated column: total bases
2+ on `p_2tb`, RBI on `p_rbi`, run scored on `p_run` (`probability_source`
`model_p_2tb` / `model_p_rbi` / `model_p_run`). `player_brief.py` carries them as
`model_price_tb` / `model_price_rbi` / `model_price_run` — never quote
`model_price` (the HR one) on one of these cards.

The NFL version: anytime TD 1+ prices off `any_td_full`, 2+ off
`two_plus_td_full`, first touchdown off `first_td_full`, first touchdown by
team off `team_first_td_scorer_full` — a row per player per market in
`td_edges_current.csv`, keyed by `market` (`1+` / `2+` / `FTD` / `TFTD`), each
with its own `projection`. `player_brief.py` carries them as `model_price_td` /
`model_price_td2` / `model_price_ftd` / `model_price_tftd`. A first-TD card
quoting the anytime price (+319 vs +1824 for the same player, same night) is
off by a factor of six — and game-first vs team-first is off by about two
(Kyren Williams 2026-10-12: +514 game, +222 team).

The NHL version: anytime goal prices off the `any_goal` prediction; the same
edge table also prices first goalscorer for every player, off `first_goal`.
`player_brief.py` carries them as `model_price_goal` /
`model_price_first_goal` — Couturier on 2026-10-05 was +641 anytime and +3643
first goal. An anytime card quotes `model_price_goal` only.

The NBA version: one combined table, `first_events_edges_current.csv`, holds
a model price per row in `fair_american_odds`, tagged by the book's
`settle_rule`. First basket and first basket by team are priced twice —
`First Points` books (FanDuel, Caesars) can be won on a free throw, `First
FGM` books (DraftKings, Fanatics) can't — so the card carries both, points
first (`Model: +373 points · +399 FG`), exactly as the WNBA rule above. First
three and first three by team settle on `First Three` (`fg3m`), first
two-pointer on `First Two` (`fg2m`, free throws and threes don't count), and
first dunk, first free throw, first assist, first rebound, first block and
first steal each on their own rule (`First Dunk`, `First Rebound`…); each
carries one price. The two **exact** markets are a player × a method
(`shot_type`: two point field goal, three point field goal, layup, dunk, free
throw, other) — one price per method, and the card quotes the one for the
method on the card. First basket by team exact settles `First FGM`; first
basket exact settles `First Points`, which is why it has a free-throw rung.
Not first basket is the complement of first basket, priced as its own row.
By-team is always its own row at about half the price of the game-wide one —
Kingston Flemings on 2026-11-13 was +344 first three by team. `player_brief.py --league nba` gives them as
`model_price_<market>`. Don't quote a first-basket price on a first-three
card — Jordan Walsh on 2026-10-20 was +1110 first basket and +688 first three.

**4. *(odds mode)* The stake is the unit size the Discord alert recommends —
always.** In prob mode there is no stake anywhere — not on the card, not in the
copy — and the `units_std` column is read only to rank what's worth posting.
Corrected on Bonner: *"use the recommended stake from our outputs, which for
bonner is 0.9 for the +800 odds at dk."* That number is **standardized**, and
the raw half-Kelly sitting in the tables is not it:

| Source | Column to use | Why |
|---|---|---|
| MLB `home_runs_edges_current.csv` (+ archive) | `units_std` | Already standardized; the feed posts this |
| MLB `stolen_bases_edges_current.csv` (+ archive) | `units_std` | Same column, different sizing — see below |
| MLB `total_bases_edges` / `rbi_edges` / `runs_edges` `_current.csv` (+ archive) | `units_std` | Same column; each market has its own norm |
| NFL `td_edges_current.csv` (+ archive) | `units_std` | Half-Kelly ÷ 5.0 since 2026-09-11 (`jobs/odds/src/py/nfl_units.py`); one column for 1+, 2+, FTD and TFTD |
| NHL `goals_edges_current.csv` (+ archive) | `units_std` | Half-Kelly ÷ 5.0 since launch, 2026-09-24 (`jobs/odds/src/py/nhl_units.py`) |
| NBA `first_events_edges_current.csv` (+ archive) | `units_std` | Already standardized per market (`unit_norm` beside it); the feed posts this |
| WNBA `plays_*.csv` (today) | `<code>_units` **÷ the per-market norm** | This column is RAW half-Kelly — posting it overstates the stake |
| WNBA `tracking/<market>/<date>/` (past) | `units_standardized` | What was actually alerted that day |

The WNBA norms are per market and they **change** — `first_basket_by_team_exact`
was 1.38 in June and 1.31 by August. `find_plays.py` reads them live from
`first_event_tracking_avg_units()` in
`$MODELS_ROOT/shared/basketball/R/first_event_market_config_utils.R` and prints
which source it used. Don't hardcode them, and don't re-derive a historical
stake from raw units — the norm in force then is baked into the stored
`units_standardized`, and nowhere else.

**A unit means something different in each MLB market.** From game date
2026-09-12 every MLB product stakes quarter-Kelly divided by *its own* measured
norm (`jobs/odds/src/py/mlb_units.py`: HR 0.95, SB 0.98, RBI 1.61, runs 1.94,
total bases 2.0), so "1u" means *an average play in that market*. Before
09-12 HR was half-Kelly over a norm, while SB and the three batter props posted
raw quarter-Kelly with no norm (1u = literally 1% of bankroll). Read `units_std`
off the row either way — the stored value already carries the sizing in force
that day — and nothing in a caption or card should describe one market's stake
as big or small relative to another's.

Never round or eyeball a unit size. The feed rounds to the tenth **half-up**
(`round_units_tenth`), so a stored 0.45 posts as 0.5u — `find_plays.py` does the
same. Python's `round()` gives 0.4; don't hand-format a stake with it.

**5. Don't repeat the last card's look.** Check the newest few configs in
`cards/` and pick a different `template`+`accent` than the recent ones — five
frames and three accents exist so a week of posts doesn't read as one template
on repeat. Frame choice is driven by the photo (README §"Tuning the photo"),
but among workable frames, take the one used least recently.

**The photo carries the card.** Set 2026-11-09 — *"make the images take up
more of the post space"*. Every frame's photo window grew (base band 748→880,
ticket circle 462→640, split column 592→660, poster panel 530×930→610×990,
fullbleed's scrim pulled down to the bottom half) and the type under it got
tighter. Pick the photo and the crop so the player fills that window: a tight
action frame beats a wide one with the player small in it, and a crop that
leaves dead photo above the head wastes the space this change bought. In prob
mode the number is **one rectangle** on `base`, `fullbleed`, `split` and
`ticket` — percentage, `1 IN N` and the model label together — so there is no
second tile to balance against; `poster` keeps its two flanking columns.

**`bigprice` is retired — never pick it.** The rotation is `base`,
`fullbleed`, `split`, `ticket`, `poster`. Corrected on Tatis: *"the tatis frame
was crappy... i don't like the 'GIANT NUMBER over faint image' design moving
forward."* The template grades the photo to `grayscale(.55) brightness(.52)`
behind a 300px price, so the player stops being the subject and the action shot
you just spent time sourcing is wasted. Cards already rendered with it stand;
don't build new ones.

**6. Never invent a number.** Style guide §6. Every stat in the caption traces
to a file you actually read. If a stat isn't available, cut the line.

**7. One or two emoji, or none at all.** Corrected against the old house
format: *"not use so many emoji. 1-2 max, and its ok to not use any."* The
shape being cut is the decorated one — an emoji in front of every stat line,
six or seven in a caption that already had real numbers doing the work. **One
or two for the entire caption**, chosen because they carry something the words
don't, and zero is a perfectly good answer. The same ceiling applies to the
tweet and to the hashtag comment. Style guide §2 "Emoji lexicon" has the
vocabulary if you do use one.

**8. No stats or highlights on the card itself.** The only text the image
carries: the player, the team, the jersey, the matchup, the market, and the
number block — in prob mode the probability (`11.9%` and `1 IN 8`), in odds
mode the model odds, the book's odds, the units and the book. Stats, streaks,
exit velos, "scored in 8 of her last 10" lines — all of that belongs in the
caption, never in the PNG. In config terms:

- `note` / `pick_sub` carries the matchup — `@ NOP`, `vs BOS`, optionally the
  tip time (`vs BOS · 7:30 PM ET`) — and in prob mode **nothing else**: no
  `Model: +737`, no `best of 7 books`. In odds mode it adds the model price and
  a book-count/availability tail (`vs CLE · Model: +618 · best of 7 books`).
  The `base` frame has no `note` slot — `pick_sub` is its note line, and a
  `note` set there renders nowhere.
- `tag_sub`, `chip`, `pick_text` carry market copy per README §"Market copy" —
  nothing about performance. In prob mode `tag_sub` drops the word `PROP`
  (`FIRST BASKET`, `ANYTIME TD`, `HOME RUN`, not `FIRST BASKET PROP`).
- No `kicker` or `pick_label` — the pick cards dropped the `TODAY'S PLAY` line
  and the `THE PICK — …` line above the market (2026-10-28). Leave both out of
  configs; the frames no longer render them.

**9. "By team" is always spelled out.** Corrected: *"first basket by team, aka
first team basket, is different from first basket, so you need to add the 'by
team' in those cases."* First basket is the game's first score; first basket by
team is the first score by *his team* — a different, shorter-priced bet. On a
by-team card the `tag_sub`, `pick_text`, the caption, the tweet and the `====`
header all say "by team" (`FIRST BASKET BY TEAM`, "Brooklyn's first basket",
`#FirstBasketByTeam #FirstTeamBasket`, not `#FirstBasket #FirstBasketScorer`).
Same for first three by team (`FIRST THREE BY TEAM`, "Atlanta's first three",
`#FirstThreeByTeam`), first basket by team exact, and NFL first touchdown by
team. Never let a
by-team play read as plain "first basket" anywhere.

**10. Spread the posts: fresh players, different games.** Set 2026-11-27 —
*"intentionally select players who we haven't posted about recently, and … if
there's 2 nba posts, please don't make them be in the same game"*. When you
choose the play yourself, choose it with `find_plays.py --pick N` (Step 1), not
by taking the top of the list. Its order, per league:

1. **A game nobody has posted today.** Cards already in `cards/` dated today
   count — if the morning NBA card was MEM @ MIN, the evening one is from
   another game. Two posts share a game only when every game on the slate is
   already used.
2. **A player not posted in the last 14 days** (`--recent-days`). The card
   configs are the post log: a player with a card in that window is recent,
   whatever market it was for. A recent player is picked only when no fresh
   player is left in an open game, and the older of two recent ones first.
3. **Then units**, the same ranking as before.

A player is never picked twice in one day. The pick line says when it had to
break rule 1 or 2 (`REPEATS A GAME`, `RECENT PLAYER`) — tell the user when it
does. A play the user names themselves overrides all of this; build it, and
mention it if the player is recent or the game is already posted today.

---

## Step 1 — Get the play

**Default: find it yourself.** `find_plays.py` (next to this file) reads the
live edge tables and prints the same alert-format lines the Discord feed posts,
so nobody has to paste numbers. Those lines are in odds shape — `(proj +737)`,
`+1000 fd (1.3u)` — because that is how plays are *found*. In prob mode only
the `proj` carries forward, as the card's `proj` field; `build_card.py` turns
it into the probability, and the books and units on the line are used to rank
the night's candidates and then dropped.

```bash
python3 .claude/skills/pick-post/find_plays.py
```

**Choosing what to post** — rule 10. `--pick N` picks N plays per league,
spread across games not yet posted today and players not posted recently:

```bash
python3 .claude/skills/pick-post/find_plays.py --league nba --pick 2
```

```
## NBA
already posted today: JONATHAN KUMINGA (22600069)
* Yves Missi first dunk (proj +272): +330 dk (1.7u)
    NOP @ LAC · never posted
* Giannis Antetokounmpo first rebound (proj +431): +550 dk (1.6u)
    MIA @ NYK · never posted
```

Without `--pick`, every line still carries `posted Nd ago` (`(recent)` inside
the window) or nothing for a player never posted. `--json` adds
`last_posted` / `days_since_post` / `game_key` to each play, and a `picks`
block with `--pick`. Building a batch — say, three cards for tonight — take
`--pick 3` once rather than three separate top-of-list reads, so the picks see
each other.

```
python3 .claude/skills/pick-post/find_plays.py --player "Kiah Stokes"
python3 .claude/skills/pick-post/find_plays.py --league wnba --date 2026-08-01
python3 .claude/skills/pick-post/find_plays.py --json
python3 .claude/skills/pick-post/find_plays.py --market steal
python3 .claude/skills/pick-post/find_plays.py --market tb      # also: rbi, runs
python3 .claude/skills/pick-post/find_plays.py --league nhl     # or --market goal
python3 .claude/skills/pick-post/find_plays.py --league nba     # or --market first_three
```

It covers MLB home runs, stolen bases, total bases 2+, RBI 1+ and run scored
1+, the WNBA first-event markets, NFL touchdown scorers (`--league nfl`,
or `--market td` for anytime 1+/2+, `--market ftd` for first touchdown, `--market tftd` for first touchdown
by team), and
NHL anytime goalscorer (`--league nhl` / `--market goal`). It applies the same alert floors (SB
rides an unbroken 2% from 2026-08-30; 3% on 08-29, when DraftKings was the only
book posting the prop; the three batter props 3% from 2026-09-10, 2% at their
09-08 launch), drops the exchange books the feed never posts, and picks the
right model per market (rule 3). Past dates work too — MLB from
`edges/archive/`, WNBA from `tracking/<market>/<date>/`. WNBA output also
carries the jersey number and team city straight off the roster, which are two
of the card's required fields.

**NFL** differs in three ways. With no `--date` it shows the **whole priced
slate** (Thursday through Monday), not just today; `--date` narrows to one game
day and reads `edges/archive/` for past ones. It applies the feed's floors
(anytime 2% before 2026-09-11, 2.5% after; first TD 2%; first TD by team
2.5% since its 2026-10-03 launch) **and the usage gate**:
a row needs `expected_total_opportunities` ≥ 3.5 (carries + targets + ¼ ×
returns) or the feed never alerted it, whatever its edge — the note line says
how many rows the gate dropped. D/ST rows are exempt from the gate; they have
no player, so a D/ST play is a card question to ask the user, not a default.
The alert feeds are `NFL TD UPDATES` (1+/2+), `NFL FIRST TD UPDATES`
(`FTD`) and `NFL FIRST TD BY TEAM UPDATES` (`TFTD`), each in its own channel. `opp N.N` on each line is that usage number. **MLB has no jersey number anywhere in the
curated data** — look that one up.

**NHL** reads `goals_edges_current.csv` for one ET game date (archive for past
ones) and applies the `NHL ANYTIME GOALSCORER UPDATES` feed's rules: a flat
2.5% floor and a **usage gate** — five-game TOI (`toi_roll5_min`) ≥ 8 minutes,
blank counting as 0. Every roster candidate is priced, healthy scratches
included, so a depth skater with no recent ice time reads as a longshot edge
the feed never posts; the note line says how many rows the gate dropped.
`toi5 N.N` on each line is that number. Lines carry the position and team the
way the feed prints them, `Kiefer Sherwood (LW, SJS) anytime goal 1+`. The
same table prices first goalscorer (`NHL FIRST GOALSCORER UPDATES`, its own
channel); `find_plays.py` doesn't list it yet, and this skill has no copy rules
for it — ask before building one.

**NBA** reads `first_events_edges_current.csv` (archive for past dates) and
applies the rules of `jobs/odds/src/py/nba_first_events_alerts.py`: exchanges
dropped, preseason games (game id `001…`) dropped, rows the tracker flagged
`lineup_incomplete` dropped, and an edge floor of 1.5%
(`NBA_FIRST_EVENTS_ALERT_MIN_EDGE`, with per-market overrides from
`NBA_FIRST_EVENTS_ALERT_MIN_EDGE_BY_MARKET` — the note line prints what was
applied). **Every player-level market the tracker models is listed** — fourteen, each
its own `NBA <MARKET> UPDATES` channel:

| `--market` | What settles it |
|---|---|
| `first_basket` | the game's first score |
| `first_basket_by_team` | his team's first score |
| `first_basket_exact` | the game's first score, by him, by a named method |
| `first_basket_by_team_exact` | his team's first field goal, by a named method |
| `not_first_basket` | he does *not* score the game's first basket |
| `first_three` / `first_three_by_team` | the game's / his team's first made three |
| `first_two` | the game's first two-point field goal ("first player to score a 2 pointer") |
| `first_dunk` | the game's first dunk |
| `first_free_throw` | the game's first made free throw |
| `first_assist` / `first_rebound` / `first_block` / `first_steal` | the game's first of each |

A market only shows on a night some book posts it — first block, first steal,
first free throw and not-first-basket are often absent from the table
altogether. Exact-market lines carry the method after a dash (`first basket
exact — dunk`), one line per player × method. The team- and game-level markets
in the same table (`first_team`, `first_team_exact`, `first_basket_type`,
`first_basket_type_by_team`, `win_tipoff`) have no player and are not listed —
there is no player card to make from them; ask before inventing one. Lines carry the team city off `nba_player_index`; jersey comes
from `player_brief.py`, which is careful about it (see below).

Same-price books merge on one segment at the **higher** book's stake, as the
feed does: `+500 dk/fd (1.5u)` can be FD 1.5u and DK 1.1u. A card that lists
both books gives each its own stake — check with `--json` or the brief.

It is strictly read-only. Do not instead run the alert scripts in
`../jobs/odds/src/py/` to get this: their `main()` writes the day-peak state
behind the 🚨/🚀/⬇️ emoji in the real Discord feed, unconditionally, even with
the webhook unset. Running one corrupts live alerting.

When a play looks postable, ask which one to build rather than picking for
them — several qualify most nights.

**When the user pastes a line instead**, parse it, then confirm it with
`--player` before building. The tables move during the day, so a pasted alert
and the live table can legitimately disagree; the paste is what was alerted,
the table is what's true now. If they differ, say so and ask which to post.

Pasted requests arrive in Discord-alert shape, sometimes with a game-context line:

```
TEX (Eovaldi, proj) @ HOU (Brown, proj) · 8:15 pm ET · 73°F, roof closed

* Jake Burger 1+ (proj +435): +525 ftics (0.8u), +506 dk (0.7u), +500 fd/hrb (0.6u)
```

- A known football player's name, or an `NFL TD UPDATES` / `NFL FIRST TD
  UPDATES` / `NFL FIRST TD BY TEAM UPDATES` header → NFL. There `1+` / `2+`
  are anytime-TD rungs, `FTD` is the game's first touchdown and `TFTD` his
  team's first; an `opp 7.6` tail is the usage number. The single-market feeds
  print no rung on the line, so a bare `Name (proj +222): ...` line needs its
  header — or both `--market ftd` and `--market tftd` checked — to say which. Confirm with
  `find_plays.py --league nfl --player`.
- An `NHL ANYTIME GOALSCORER UPDATES` header, or a `Name (C, PHI) 1+` line
  — a position and team in parentheses before the rung — → NHL anytime goal.
  MLB lines never carry that parenthetical. Confirm with
  `find_plays.py --league nhl --player`.
- An `NBA FIRST BASKET UPDATES` (or `FIRST BASKET BY TEAM`, `FIRST THREE`,
  `FIRST THREE BY TEAM`, `FIRST DUNK`, `FIRST REBOUND`, `FIRST ASSIST`… any
  `NBA <MARKET> UPDATES`) header, or an NBA player's name → NBA. The NBA feeds print a
  bare `Name (proj +1133 points, +1109 fg): ...` with no market on the line,
  so without the header check every NBA market with `--player`. WNBA runs
  May–October and NBA October–June; in October both can be live — confirm
  with `find_plays.py --league nba --player`.
- `1+` → **home run, stolen base, RBI or run scored**. All four MLB feeds call
  their rung `1+`, each in its own Discord channel, so a pasted `1+` line is
  ambiguous on its own. `2+` is ambiguous too: **home run 2+ or total bases
  2+**. `find_plays.py` names every non-HR market (`steal 1+`, `rbi 1+`,
  `run scored 1+`, `total bases 2+`); a bare-rung paste should be confirmed
  against every table that uses that rung (`--market hr/steal/rbi/runs` for
  `1+`, `--market hr/tb` for `2+`) before anything is built — the proj price
  usually settles it — and asked about if more than one hits. `first basket`,
  `first basket exact`, `2 point field goal ... for first fg by team market` →
  the basketball first-event markets.
- `(proj +435)` is the model price. `(proj +984 points, +974 fg)` gives both —
  see rule 3 for which survives.
- Each `+525 ftics (0.8u)` is price / book code / recommended units.
- `fd/hrb` means both books at that price.

Book codes (canonical map: `jobs/odds/src/py/mlb_home_runs_alerts.py`
`BOOK_CODES`; card configs spell them out uppercase):

| Code | `book` value | Code | `book` value |
|---|---|---|---|
| `dk` | `DRAFTKINGS` | `ftics` | `FANATICS` |
| `fd` | `FANDUEL` | `csr` | `CAESARS` |
| `mgm` | `BETMGM` | `hrb` | `HARD ROCK BET` |
| `br` | `BETRIVERS` | `nvg` | `NOVIG` |
| `tsb` | `THESCORE BET` | `ksh` | `KALSHI` |
| `b365` | `BET365` | `poly` | `POLYMARKET` |

`nvg`, `ksh` and `poly` are prediction-market exchanges (Polymarket US joined
every scrape on 2026-10-03). The alert feed never posts
them and `find_plays.py` drops them, so they shouldn't headline a card — the
price isn't broadly available. If one is the only board, that's a reason not to
post, not a card.

**One book or many.** *"just use the draftkings line"* / *"just use his top
edge at tsb"* → set `book`/`odds`/`stake` directly. Several prices with no
instruction → hand the builder a `books[]` list, let it collapse to the best
price, and add `· best of N books` to the `note`. If only one book is on the
board and that's notable, say so instead: `· DK is the only board posting it`.

## Step 2 — The player behind it

**Default: one call.** `player_brief.py` reads every table below and returns
the caption-ready block — season line, recent form, career profile, tonight's
sim, team context — so the schemas don't get rediscovered every session:

```bash
python3 .claude/skills/pick-post/player_brief.py --player "Javier Báez"
```

```
python3 .claude/skills/pick-post/player_brief.py --player "Chelsea Gray" --json
python3 .claude/skills/pick-post/player_brief.py --player "Kiah Stokes" --date 2026-08-04
```

**Read the `caveats` block before writing a word.** It catches the things that
have produced captions needing correction, and each one changes what the
caption may claim:

| Caveat | What it means for the copy |
|---|---|
| `projected_lineup` | The lineup is a projection, not posted — flag it to the user before posting |
| `career_vs_window` | The projection rides career profile; **do not write a recent-form power line** |
| `thin_power_sample` | There is no season power number to lead with — lead on contact or role |
| `layoff` | Season totals average across a gap; use the since-return split instead |
| `part_time` | Season rates describe a part-time role |
| `postseason` | WNBA playoffs are under way. Season and Team are regular season only — call them that. "Last game" / recent form come from the tagged Last 10 (`PO` rows count), and the series record is in the `postseason` block |
| `thin_volume_superlative` | A "team best" is false at that volume floor — qualify it or drop it |
| `steal_drought` | Steal card: the season SB total is real, but he hasn't run in a week — don't write it as current form |
| `low_attempt_rate` | Steal card: he's on base far more often than he goes — not a constant threat |
| `lineup_slot_change` | Batting somewhere other than his usual spot tonight — season R/RBI were built elsewhere in the order; don't write them as tonight's role |

**For a steal card, read the `## Baserunning` block, not the batted-ball one.**
`player_brief.py` carries the season steal line (SB, CS, success rate, steals
of second vs third), the attempt rate against how often he was actually on a
stealable base, his league rank on credited steals, and Savant sprint speed
with its percentile. Exit velo and barrel rate say nothing about a steal, and a
steal caption built out of them is a caption about the wrong skill (rule 1).
`tonight` carries `p_sb` / `p_sb_cal` / `exp_sb` alongside the HR numbers —
take `model_price_sb`.

**For a total bases, RBI or run-scored card, read `## Production` and
`## Lineup`.** These markets settle per game, so the numbers that fit them
are game counts: 2+ total bases in N of G games, a run in N, an RBI in N. Those
come as season, starts-only and last-15 rows, plus AVG/SLG/XBH by pitcher hand
and a per-club line when a trade split his season. `## Lineup` gives tonight's
batting slot and the opposing starter with his hand (RotoWire). The props lean
on different skills:

- **Total bases** — slugging and extra-base hits, split against tonight's
  starter's hand. Batted-ball quality supports it.
- **Run scored** — on-base skill and a top-of-order slot. The runs count comes
  from the boxscore, not from what he hit.
- **RBI** — the slot plus the hitters in front of him. A leadoff hitter's RBI
  line is thin by construction.

Runs and RBI follow the slot more than the hitter, which is why
`lineup_slot_change` exists.

**For an NFL touchdown card, read the whole brief — there is no single
block.** `player_brief.py --league nfl` returns the regular-season line off
play-by-play (carries, yards, targets, TDs, red-zone touches, inside-10/5
carries), last season's line, the last six games (snap share, carries,
targets, red-zone and goal-line work, TDs), career game-first and team-first
TD counts, the consensus depth chart and injury report, and the opponent's
rush/pass TDs allowed. Postseason games are excluded everywhere. Jersey number,
team and position come straight off the roster — no lookup needed.

What an anytime-TD caption leans on is **the role near the goal line**:
red-zone and goal-line touches, who gets the carries inside the 5, TDs scored.
Yards per carry is a between-the-20s number and mostly beside the point. A
first-TD caption adds the first-TD history and the opening-script role. A
first-TD-**by-team** caption is about his share of *his own team's* scoring,
not the game's: `team_first_TD_by_season` in `## First TDs` gives his
team-first count per season (pair it with the team's games, not his — "LA's
first TD in 6 of 17 games last season"), and his share of the team's red-zone
and goal-line work is the case for it. Don't quote `game_first_TD_career` on
this card; it's a different, harder bet. NFL caveats:

| Caveat | What it means for the copy |
|---|---|
| `thin_sample` | Two or three games in — quote counts ("scored in week 2"), never per-game averages |
| `backup_role` | Not the consensus starter — don't call him the lead back; write the role he has |
| `injury_status` | He's on the injury report — flag it to the user before posting |
| `depth_injury` | A same-position teammate is hurt — the usage tonight may be the story, but say it only if the report says it |
| `team_change` | Last season was with another club — those numbers weren't in this uniform (and rule 2 for the photo) |
| `below_usage_gate` | Under the feed's 3.5-opportunity gate — never alerted; don't post it |
| `not_priced` | No edge row — nothing to quote |

**For an NHL anytime goal card, `player_brief.py --league nhl`.** It returns
this season's and last season's regular-season lines (GP, G, A, SOG, SH%,
SOG/GP, games with a goal, TOI and PP TOI per game, goals by strength), last
season's playoffs as their own line, the last ten regular-season games with
line slot and PP unit per game, a deployment summary (line / pair / PP unit
counts), tonight's model numbers, and the opponent's goals against plus
tonight's RotoWire goalie with his save percentage. Jersey, team and position
come off `core/rosters/current.parquet` — no lookup needed.

What an anytime-goal caption leans on is **shot volume and ice time that
creates chances**: shots per game, PP1 time, a top-six slot and who he plays
with, goals last season. Goals themselves are rare enough that a short window
of them is noise — a "3 goals in 4 games" line is only true, not predictive,
and needs the volume underneath it. NHL caveats:

| Caveat | What it means for the copy |
|---|---|
| `thin_sample` | Five or fewer games this season — quote counts, never per-game rates; any rate comes from last season and says so |
| `team_change` | Last season was with another club — those numbers weren't in this uniform (and rule 2 for the photo) |
| `split_season` | Last season's line totals two clubs |
| `no_power_play` | No PP unit this season — don't write him as a power-play threat |
| `defenseman` | A D-man: the case is shot volume and PP time, and his goal total is small by construction |
| `goalie_unconfirmed` | Tonight's opposing goalie is only `expected` — don't name him as the starter |
| `below_usage_gate` | Under the feed's 8-minute TOI gate — never alerted; don't post it |
| `not_priced` | No edge row for that date — nothing to quote |

**For an NBA first-event card, `player_brief.py --league nba`.** It returns
this season's and last season's regular-season lines (with games started),
the current preseason line, the last ten real games (playoffs tagged `PO`), a
`## First events` block, tonight's RotoWire lineup, and the model price for
every market he is priced in tonight. Team, position and height come off
`nba_player_index` (the current season).

`## First events` is the block a first-event caption is built from. Per
regular season it counts the games he produced each first event — `points_team`
(his team's first points: the first-basket-by-team bet), `points_game` (the
game's: first basket), `fgm_three_game` / `fgm_three_team`, `fgm_two_game`,
`fgm_dunk_game`, `ftm_game`, `assist_game`, `reb_game`, `block_game`,
`steal_game` (each with a `_team` twin) — over games played, with the
in-starts count in parens, plus the shot types of his game-first and
team-first baskets (`game_first_points_by_shot`, `team_first_points_by_shot`). Those counts are the caption's lead: *"OKC's first points in 7 of his
46 starts last season, four of them dunks."* Pair a by-team count with his
**starts**, not the team's 82 — he can't open the scoring from the bench.

The markets lean on different roles:

- **First basket / by team** — a starter who gets the opening touches: a big
  who wins position at the rim, the first-action shooter, a high-usage
  creator. Shot types say which.
- **First three** — three-point volume and percentage (`FG3A` / `FG3_PCT`)
  plus his `fgm_three` count; a non-shooter's first-three card is a mistake.
- **First two-pointer** — a starting big or rim-attacker who gets the first
  touches inside the arc; `fgm_two_game` is the count. A non-shooter's free
  throws don't help here, and neither do threes.
- **First three by team** — the same case against a smaller field: his share
  of *his team's* threes. `fgm_three_team` is the count; never quote
  `fgm_three_game` on this card (rule 9).
- **First basket exact / by team exact** — first basket *by a method*. The
  count is the matching bucket of `game_first_points_by_shot` (exact) or
  `team_first_points_by_shot` (by team exact): `layup`, `dunk`, `three_point`,
  `free_throw`, `other_fg`; a "two point field goal" is layup + dunk +
  other_fg. Say the method in the copy — "on a dunk", "with a two" — because
  it is a narrower event than his plain first basket and the probability is
  smaller for that reason alone.
- **First dunk** — a rim-running big or a lob target; `fgm_dunk_game`, and how
  many of his team-first baskets were dunks.
- **First free throw** — who gets fouled early: free-throw attempts per game
  (`FTA`) and `ftm_game`. It needs a *make*, so the percentage matters.
- **First assist** — assists per game and who brings it up; `assist_game`.
- **First rebound** — the starting center, usually; rebounds per game and
  `reb_game`. The opening tip matters (a jump-ball winner's team shoots first,
  so the *other* team's bigs get the first defensive board) but nothing in the
  brief says who wins it — don't claim it.
- **First block / first steal** — per-game blocks and steals are small
  numbers, so lean on the counts (`block_game`, `steal_game`) and the role (rim
  protector; point-of-attack defender). `_wnba_line` carries STL per game;
  there is no BLK per game in the brief, so a block caption is built from the
  first-event counts alone.
- **Not first basket** — the first-basket card upside down: a ~90% number that
  says little. `find_plays.py` lists it because it is alerted; don't build a
  post from it unless asked, and if asked pass `prob` explicitly and phrase it
  as "someone else opens the scoring".

Counts for the rarer events are small by construction — two first rebounds in
twelve games is the whole sample in November. Quote them as counts, pair them
with last season's (called last season's), and never turn them into a rate.

NBA caveats:

| Caveat | What it means for the copy |
|---|---|
| `thin_sample` | Under five regular-season games this season — the numbers are last season's and the caption **must say so** ("last season"). On opening night this always fires |
| `team_change` | Last season was with another club — those numbers and first-event counts came on another roster (and rule 2 for the photo) |
| `projected_lineup` | RotoWire has the lineup `is-expected`, not confirmed — flag it to the user before posting |
| `not_starting` / `not_in_lineup` | Not an expected starter — a first-event bet on a bench player is a different bet; ask |
| `availability` | RotoWire has him below "Very Likely To Play" — flag it |
| `jersey_unverified` | `nba_player_info` is a May snapshot; its number only counts when its team still matches. Look it up and add it to `jerseys.json` as `"nba:<player_id>"` |
| `not_priced` | No edge row tonight — nothing to quote |

The `team.ranks` block is volume-guarded on purpose: rate-stat leaders are
computed over a minimum-attempts floor, and anyone who beats the number below
that floor is named. A 2-for-2 bench player leads the roster in free-throw
percentage otherwise, and quoting it as team-best is a false claim (rule 6).

MLB has no jersey number in any curated file. `player_brief.py` reports
`jersey: null` and says so; look it up once, then add it to `jerseys.json` and
it never costs a lookup again. **Only add a number you actually looked up** — a
wrong jersey goes straight onto a card.

### The tables underneath

`find_plays.py` and `player_brief.py` already read these. Go to them directly
for a market they don't cover, or to check their work.

```bash
set -a; source ~/.wnba_jobs.env; source ~/.nba_jobs.env; source ~/.mlb_jobs.env; source ~/.nfl_jobs.env; source ~/.nhl_jobs.env; set +a
```

**Never recompute a stake from a projection and a price.** See rule 4 for which
column each source uses. Both leagues have the same trap in different clothes:
the tables hold raw half-Kelly, the alert posts it divided by a
standardization norm, and that norm moves.

On the MLB side, `kelly_units()` in `jobs/odds/src/py/mlb_units.py` returns
*raw* quarter-Kelly at its default `scale=1.0` — each feed passes its own
`*_UNIT_SCALE` (1 / that market's norm). Calling it bare mis-sizes every market
by a different factor, and the norms and the Kelly fraction have both changed
at cutovers (HR alone went 1.39 → 1.98 → 0.95), so there is no single right
multiplier for older dates. Every row already carries the `units_std` that was
actually alerted, alongside the `unit_norm` that produced it. Use the column.

| Need | Path (under the data root) |
|---|---|
| WNBA model prices | `$WNBA_DATA_ROOT/02_curated/wnba_first_to_score/model_odds/model_odds_<market>.csv` |
| WNBA book prices | `.../wnba_first_to_score/book_odds/book_odds_<market>.csv` |
| WNBA edges + **units** | `.../wnba_first_to_score/plays/plays_<market>.csv` — `<code>_units` per book |
| WNBA player stats | `$WNBA_DATA_ROOT/02_curated/player_game_logs/current.csv.gz` |
| WNBA rosters | `$WNBA_DATA_ROOT/02_curated/rosters/current.csv` (confirms current team, rule 2) |
| MLB HR edges + **units** | `$MLB_DATA_ROOT/02_curated/edges/home_runs_edges_current.csv` — `units_std`, `projection` |
| MLB SB edges + **units** | `$MLB_DATA_ROOT/02_curated/edges/stolen_bases_edges_current.csv` — `units_std`, `projection`, `expected_stolen_bases` |
| MLB batter-prop edges + **units** | `$MLB_DATA_ROOT/02_curated/edges/{total_bases,rbi,runs}_edges_current.csv` — `units_std`, `projection`, `expected_{total_bases,rbi,runs}` |
| MLB runs / RBI / batting slot per game | `$MLB_DATA_ROOT/01_raw/boxscores/<season>.csv` — `batting_order` is slot×100, +1.. for subs |
| MLB tonight's lineup + starters | `$MLB_DATA_ROOT/01_raw/rotowire_lineups/<date>.csv` |
| MLB steal events / chances | `$MLB_DATA_ROOT/02_curated/baserunning/steal_events/<season>.parquet`, `steal_opportunities/<season>.parquet` |
| MLB sprint speed | `$MLB_DATA_ROOT/01_raw/savant_sprint_speed/<season>.csv` |
| MLB players | `$MLB_DATA_ROOT/02_curated/players/current.csv` |
| MLB HR performance | `$MLB_DATA_ROOT/02_curated/performance/home_runs/metrics.csv` |
| NFL TD edges + **units** | `$NFL_DATA_ROOT/02_curated/edges/td_edges_current.csv` — `market` (`1+`/`2+`/`FTD`), `projection`, `units_std`, `expected_total_opportunities` |
| NFL play-by-play | `$NFL_DATA_ROOT/01_raw/pbp/<season>.csv` — filter `season_type == "REG"` |
| NFL per-game usage | `$NFL_DATA_ROOT/02_curated/touchdowns/player_game_logs/player_game_segments.parquet` — `segment == "full"` for game rows; weeks > 18 are playoffs |
| NFL first TDs | `$NFL_DATA_ROOT/02_curated/touchdowns/first_touchdowns/first_touchdowns.parquet` |
| NFL depth charts / injuries | `$NFL_DATA_ROOT/02_curated/depth_charts/{consensus,injury_status}_current.parquet` — one depth row per scope (RB, KR, PR…); use the position's |
| NFL rosters (team, jersey) | `$NFL_DATA_ROOT/01_raw/rosters/<season>.csv` — latest `week` row |
| NFL schedule (kickoff, spread) | `$NFL_DATA_ROOT/01_raw/schedules/<season>.csv` |
| NHL goal edges + **units** | `$NHL_DATA_ROOT/02_curated/edges/goals_edges_current.csv` — `market` (`anytime`/`first`), `projection`, `units_std`, `toi_roll5_min`, `expected_goals` |
| NHL per-game skater logs | `$NHL_DATA_ROOT/02_curated/player_goals/player_game_logs/<season>.parquet` — `game_type` 2 = regular season, 3 = playoffs; `is_upcoming` 1 rows are unplayed |
| NHL line / PP unit per game | `$NHL_DATA_ROOT/02_curated/deployment/player_game_roles/<season>.parquet` |
| NHL goal events (strength) | `$NHL_DATA_ROOT/02_curated/core/goals/<season>.parquet` |
| NBA first-event edges + **units** | `$NBA_DATA_ROOT/02_curated/edges/first_events_edges_current.csv` — `market`, `settle_rule`, `fair_american_odds`, `units_std`, `lineup_incomplete` |
| NBA game logs | `$NBA_DATA_ROOT/02_curated/nba_gamelogs/current.csv.gz` — also carries old WNBA rows and overseas exhibition clubs; filter to `YYYY-YY` seasons and NBA teams |
| NBA first events | `$NBA_DATA_ROOT/02_curated/nba_first_events/current.csv` — `event` × `group` (`game`/`team`) per game; ids lose their leading `00` |
| NBA starters (history) | `$NBA_DATA_ROOT/02_curated/nba_starting_lineups/current.csv.gz` |
| NBA tonight's lineup | `$NBA_DATA_ROOT/02_curated/nba_lineups/rotowire.csv` — `LINEUP_DESC` `is-expected` / `is-confirmed` |
| NBA rosters (team, position) | `$NBA_DATA_ROOT/02_curated/nba_player_index/current.csv` (current season); jersey in `nba_player_info/current.csv` (stale snapshot) |
| NHL rosters (team, jersey) | `$NHL_DATA_ROOT/02_curated/core/rosters/current.parquet` |
| NHL team / goalie games | `$NHL_DATA_ROOT/02_curated/team_goals/team_game_logs/`, `core/goalie_game_stats/<season>.parquet` |
| NHL starting goalies | `$NHL_DATA_ROOT/01_raw/rotowire_starting_goalies/<date>.parquet` — `status` `expected` / `confirmed` |

NHL seasons are keyed `20262027`.

Market slugs: `first_basket`, `first_basket_by_team`,
`first_basket_by_team_exact`, `first_basket_exact`, `first_three_by_team`,
`first_team`, `first_team_exact`, `first_basket_type`.

Season stats for the caption come from these same roots. Say in your response
which file each number came from — past sessions did, and it's what makes the
caption checkable.

## Step 3 — Get the photo

`get_photo.py` does the fetching, validating, naming, sizing and caching. It
also reports the source's shape and which frames suit it.

**MLB is fully automatic** — img.mlbstatic.com serves an action shot per player
id, so there is nothing to search:

```bash
python3 .claude/skills/pick-post/get_photo.py --player "Riley Greene"
```

**Stolen bases are the MLB exception** — the CDN's action shot is almost
always a plate appearance (bat on shoulder, mid-swing, follow-through), and a
hitting photo over a steal pick reads as the wrong bet. Steal cards want the
player *on the bases*: a lead off the bag, a jump, a slide into second, a
head-first dive, a pop-up at the bag. So for a steal, treat MLB like WNBA below
— find a base-running frame on a page and pass it in:

```bash
python3 .claude/skills/pick-post/get_photo.py --player "Elly De La Cruz" --page "<article url>" --list
```

Only fall back to the CDN action shot if no base-running frame can be found,
and say so when handing the card over. A batting photo is not a reason to skip
the pick — it's a reason to keep looking first.

Total bases, RBI and run scored are plate-appearance markets, so the CDN's
batting shot is the right photo for them. Just check the uniform (rule 2).

**WNBA action shots need a URL from you.** The official CDN carries only
transparent headshot cutouts, and there is no action equivalent — so find a
page with a real photo (web search), then hand it over:

```bash
python3 .claude/skills/pick-post/get_photo.py --player "Chelsea Gray" --page "<article url>" --list
```

**NBA is the same as WNBA** — `get_photo.py --player` falls back to the
cdn.nba.com transparent cutout. For action, find a page: Sinclair stations
carry Getty/AP frames from every NBA market (okcfox.com for the Thunder,
wjla.com for D.C.-area players, and siblings), and the `--page` scrape upscales
their `media2` URLs. A Getty frame embedded as `/resources/media/<uuid>-name.jpg`
returns `application/octet-stream`; ask for the same name as
`/resources/media2/original/full/2400/center/90/<uuid>-name.jpg` and it comes
back as a 2400px JPEG. Last season's playoff photos are fine **only** if the
uniform is still his (rule 2) — the `team_change` caveat says when it isn't.

**NFL is the same as WNBA** — `get_photo.py` falls back to the roster's
static.nfl.com studio headshot, which is a last resort. Team sites
(`philadelphiaeagles.com` and siblings) and nfl.com video pages carry game
photos as `static.clubs.nfl.com` / `static.www.nfl.com` Cloudinary URLs; the
page scrape finds them at 1600px or smaller, but the CDN serves any size —
replace the transform segment with `f_jpg,q_auto,w_2400` and pass it as
`--url`. For a TD card the best frame is the player *scoring*: crossing the
goal line, diving for the pylon. A highlight page for his last TD usually has
exactly that as its thumbnail.

**NHL is automatic, like MLB** — `get_photo.py --player` takes the
assets.nhle.com action "hero" shot for the player id, the same image nhl.com
uses on the player page. It is 1296×729, so it lands as a landscape source
and suits `base` and `ticket`; on the portrait frames it upscales and goes
soft, so find a bigger photo via `--page`/`--url` if the rotation wants one of
those. The CDN redirects an unknown id to a generic silhouette instead of
404ing — the resolver checks for that, so a hit is the real player. A goal
celebration frame beats a faceoff stance if one turns up, but the hero shot is
a fine default. Still check the uniform.

`--list` ranks the candidates without downloading; then re-run with
`--url "<the one you want>"`. Images on the Sinclair station CMS (news3lv and
siblings) are **auto-upscaled** — hand it an 800px thumbnail and it fetches the
2400px frame from the same path.

There is deliberately no built-in image search. Sinclair's search is
client-rendered, Bing serves a different query's results, DuckDuckGo returns a
bot challenge, and ESPN's APIs are empty or 403 — a scraper built on any of
them returns *another player's face*, which is the one failure worse than doing
it by hand. `--check` pings every resolver so rot is found deliberately.

Still true, and still your judgment:

- **Current uniform** (rule 2) — check the roster file if the trade/signing is recent.
- The WNBA headshot cutout floats cleanly on `fullbleed` against the near-black
  card, but `cover` blows it up and leaves a hard chest edge mid-card; give it
  an explicit pixel `photo_size` that lands the cut inside the scrim.
- **Avoid**: heavy dark area along the bottom (rejected once — the scrim plus a
  dark bottom kills the price row), sponsor backdrops behind the head (use
  `ticket`, which crops them away), low-res upscales.
- The user often supplies the photo (*"image is on the desktop"*) — use theirs.

## Step 4 — Build and render

Config at `cards/<player-slug>-<market>-<YYYY-MM-DD>.json`, matching the
existing slug style (`kiah-stokes-first-basket-exact-2026-08-04`,
`jhostynxon-garcia-hr-2026-08-04` — `hr` for home runs, `sb` for steals, `tb` /
`rbi` / `runs` for the batter props, spelled-out market for basketball (`first-three-by-team`, `first-dunk`,
`first-rebound`, `first-basket-exact`, `first-basket-by-team-exact`…), `td` /
`td2` / `ftd` / `tftd` for the NFL anytime 1+, 2+, first-touchdown and
first-touchdown-by-team markets, `goal`
for NHL anytime goalscorer). `slug` matches the filename minus `.json`.

**Prob-mode config** (the default): `slug`, `template`, `accent`, `photo`,
`league`, `tag_sub` (market copy minus `PROP`), `name`, `team`, `jersey`,
`chip`, `pick_text`, `proj` (the model price off the alert line — the builder
converts it; or `prob` as `"11.9%"`), `note` (matchup only; `pick_sub` on
`base`), `photo_preset`. **No `books`, `book`, `odds` or `stake`** — leave
them out rather than carrying them silently; the linter warns if they're
there. The builder prints the probability it rendered; carry that exact figure
into the caption.

**Odds-mode config** adds `"mode": "odds"` plus the `books[]` list (or
`book`/`odds`/`stake`) and the odds-shaped `note`, as the configs built before
2026-11-07 all do. A config with no `mode` renders as prob — re-rendering an
old config without `--odds` gives you the probability version of it.

Set `"photo_preset": "auto"` on a new config and the crop starts from a sane
place for that frame and that photo's shape, instead of from the default. It
only fills in what you leave unset — an explicit `photo_pos`/`photo_size`
always wins — so it makes the *first* render usually right without taking the
decision away.

```bash
cd brand/make_social_posts && python3 build_card.py cards/<slug>.json
```

`--odds` forces odds mode for the whole batch; `--prob` forces prob mode.

Building more than one? Add `--contact-sheet` and review them together in
`out/_contact.png` instead of opening each PNG.

Then **look at the render** and tune `photo_pos` / `photo_size` /
`photo_filter` until the crop is right — head clear of the top edge, subject out
from under the scrim, type legible over the photo, and the player *filling* the
photo window rather than floating small in it (rule 5). Don't hand over a card
you haven't viewed.

If Chrome hangs on the first card and the batch never prints a line, check for
a stray headless Chrome from an earlier render (`pgrep -fl headless=new`) — two
instances share one headless profile and the second waits on the first's
lock. Kill the stray one and re-run.

Delete any trial configs/photos you made along the way.

## Step 5 — Write the copy

**Instagram caption.** Rules 0 and 1 govern. In prob mode the first line is
the probability sentence — *"Our model gives Sam Colangelo a 16.0% chance to
score tonight in Calgary, about 1 in 6."* — then three to five short
performance lines, then the matchup and time. In odds mode the first line is a
season number or the player's name, never "we found value." Either way that is
the end of it — no price line and no closing tag block (rule 1), no "Good
luck", no call to action. Let the line breaks and the numbers do the
structuring that emoji used to — rule 7 caps the whole caption at one or two,
and none is fine. No URLs in IG captions.

Phrase the probability the way the market reads: "to score the first basket",
"to score Charlotte's first basket", "to hit the game's first three", "to hit
Boston's first three" (by team), "to score the first basket on a dunk", "to
throw down the game's first dunk", "to hit the first free throw", "to hand out
the first assist", "to grab the first rebound", "to record the first block /
steal", "to find
the end zone", "to score the Broncos' first touchdown", "to score a goal",
"to go deep", "to drive in a run". One decimal, matching the card.

**Tweet** (when asked). Same facts, X register — tighter, more inside-baseball,
2–5 hashtags inline. In prob mode the hashtags come from the prob list below
and the style guide's betting slang stays out. Rule 7 applies here too.

**Hashtag comment.** A separate comment, not part of the caption — that's why
these run 20–30 tags where style guide §4.2 caps in-caption tags at 5–10.
Instagram's hard limit is 30; stay under it and say the count.

*Prob mode* mix: league (`#NBA #NBATwitter #Hoops`), the market said plainly
(`#FirstBasket #FirstBasketByTeam #FirstThree #FirstThreeByTeam #FirstDunk
#FirstAssist #FirstRebound #FirstBlock #FirstSteal #AnytimeTD #FirstTouchdown
#HomeRun #RBI #StolenBase #AnytimeGoal #Goalscorer`), player name, team and
team-community tags (style guide §2), the matchup tag (`#MINvsNOP`), and the
analytics side (`#SportsAnalytics #SportsData #DataScience #MachineLearning
#Probability #Projections #NBAStats #NHLStats #NFLStats #MLBStats`). None of
the tags in rule 0 — no `#…Bets`, `#…Picks`, `#…Props`, `#PlayerProps`,
`#SportsBetting`, `#GamblingTwitter`, no book tags, and no `#SlamDunkBets`
unless asked.

*Odds mode* mix: league + market + team/community + player name + book + brand
(`#SlamDunkBets`), as before.

**Deliver all the copy as one plain-text block** — every post in the batch,
in one fenced ```` ```text ```` block, so the whole night copies in a single
paste. Not a blockquote per caption and a separate code block per hashtag set:
that was corrected — *"one big txt output i can copy paste instead of separate
outputs for every player broken into post/tags."* Shape, one section per card,
in the order the cards were built:

```text
==== Jalen Brunson · NBA first basket · NYK vs BOS ====

<caption>

<tweet, only when asked>

<hashtag comment>

==== Cale Makar · NHL anytime goal · COL @ DAL ====
...
```

Write the same text to `brand/make_social_posts/out/posts-<YYYY-MM-DD>.txt`
(overwrite) and name the path. Sourcing notes, caveats and the card paths go
*outside* the block, after it — nothing inside it the user would have to
delete before posting. Plain text only inside: no markdown, no `>`.

---

## The fast path

Three scripts do the mechanical work; what's left is the part that needs
judgment. Spending a large model on `ls` and column-name discovery is the waste
this layout exists to remove.

| Step | Costs | Why |
|---|---|---|
| `find_plays` → `player_brief` → `get_photo` → write config → `build_card` | Cheap — it's four commands | Deterministic once the scripts exist. No model judgment at all |
| Pick among photo candidates; verify the crop on the render | Middling — needs vision | A narrow perceptual call: head clipped? subject under the scrim? type legible? |
| Captions, and the post/don't-post call | Expensive, and worth it | Where the hard rules live, and where the `caveats` block turns into prose or into a warning to the user |

**Several cards in one night** — run the script chain per play in parallel, then
write all the captions together at the end. Two cards built in sequence take
twice as long for no reason, and captions written in one pass don't
accidentally rhyme with each other.

**Re-check the number before posting.** The tables move during the day — the
model refreshes every 30 minutes, books drop off, better prices appear. A card
built at 11am can be wrong by 4pm in either mode: the probability on a prob
card is the model's, and it moves too. Re-run `find_plays.py --player` right
before the post goes out, not just when the work starts.

## Before you hand it over

- [ ] Prob mode (the default) unless the request asked for the odds card in
      words — and `lint_copy.py` passes on the copy file and the configs (rule 0)?
- [ ] Prob-mode caption opens on the probability sentence, with the exact
      figure the builder printed; no price, stake, book, edge or "play"
      anywhere in card, caption, tags or tweet (rules 0–1)?
- [ ] Prob-mode hashtags: no `#…Bets` / `#…Picks` / `#…Props` / book tags /
      `#SlamDunkBets` (rule 0)?
- [ ] Prob-mode config has no `books` / `book` / `odds` / `stake`, `tag_sub`
      has no `PROP`, `note` is the matchup only (rule 8)?
- [ ] Basketball prob card quotes the FG price, one number (rule 3)?
- [ ] Caption leads with performance, not the edge (rule 1)?
- [ ] Every stat traced to a file you read (rule 6)?
- [ ] Every `caveats` entry from `player_brief.py` either respected in the copy
      or surfaced to the user?
- [ ] Current-team photo (rule 2)?
- [ ] Steal pick → base-running photo, not a plate appearance?
- [ ] Steal caption built from the baserunning block, not batted-ball power?
- [ ] TB / RBI / runs caption built from `## Production` game counts and tonight's slot?
- [ ] NFL TD caption built from goal-line role and TDs, respecting `backup_role` / `thin_sample`?
- [ ] NFL play passed the 3.5-opportunity usage gate (it's on the `find_plays` line)?
- [ ] NHL goal caption built from shot volume, PP time and role, not a short goal streak; `thin_sample` respected?
- [ ] NBA caption built from the `## First events` counts over starts, and
      calls last season's numbers last season's (`thin_sample`)?
- [ ] NBA card and caption quote *this* market's row — by-team vs game-wide,
      and on an exact card the price and the count for the method on the card?
- [ ] NBA card gives each book its own stake, not the merged segment's?
- [ ] NHL play passed the 8-minute TOI gate, and the opposing goalie named only if confirmed?
- [ ] *(odds)* No stake compared across markets — each market's unit is its own (rule 4)?
- [ ] Right model quoted for this market (rule 3)?
- [ ] *(odds)* Stake straight from `*_units` / `units_std`, never recomputed (rule 4)?
- [ ] Number re-checked against the live table if the alert was hours old?
- [ ] Frame + accent different from the last few cards (rule 5)?
- [ ] Self-chosen play from `--pick`: new game today, player not posted in 14 days — or the user told why not (rule 10)?
- [ ] No stat/highlight text anywhere on the card — `note` is the matchup
      (plus model/books in odds mode only) (rule 8)?
- [ ] At most 1–2 emoji across the whole caption (rule 7)?
- [ ] Caption ends on performance — no price line, no closing tag block (rule 1)?
- [ ] Player name spelled right; *(odds)* card odds formatted `+1200` / `0.7u`?
- [ ] Rendered PNG actually viewed?
- [ ] All copy in ONE text block (and `out/posts-<date>.txt`), notes outside it?
- [ ] Trial files cleaned up?

Flag anything the user should know before posting — an unflattering underlying
stat the caption works around, a lone-book price that may move, a note line
doing double duty. Past sessions surfaced these and it was the right call.
