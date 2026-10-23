---
name: recap-post
description: Turn Slam Dunk Bets' graded alert results into a summary social post — a branded 1080×1350 results card PNG plus Instagram caption, hashtag comment, and tweet. Covers every alerted market across MLB, NFL, NHL and WNBA, sliced overall across sports, by sport, by market, or by player, for a day, a week, any date range, or the season. Use whenever the user asks for a recap, results post, receipts post, "how did we do", yesterday's/last night's/this week's/season results, a units or ROI summary, a record by sport/market/player, best hits, or a bet-tracking update for social.
---

# Recap post

The companion to `pick-post`: that skill posts a play before it goes off, this
one posts how the plays went. Graded ledgers in, a postable bundle out.

**Default deliverables** — card + Instagram caption + hashtag comment. Add a
tweet only when the request names one. Produce what was asked.

Paths below are relative to the repo root. Two scripts sit next to this file:

| Script | What it answers |
|---|---|
| `results.py` | Every graded alerted play in a window, summarized overall / by league / by market / by player / by date, plus the biggest hits. Read-only |
| `recap_card.py` | The same numbers as a `recap` card config in `brand/make_social_posts/cards/`, and with `--render` the PNG in `out/` |

Both take the same window and filter flags: `--date`, `--days N`, `--since`/
`--until`, `--season`, `--league` (repeatable), `--market` (substring),
`--player` (substring, accents optional). No window = yesterday, US/Eastern.

Brand voice and truth rules: `brand/social_style_guide.md` §2 (voice), §3.D
(daily recap) and §3.E (milestone/season), §4.1–4.2 (X and IG), §6 (truth
rules). The card frame is documented in `brand/make_social_posts/README.md`
§"Recap cards". The lockup on it is typeset, same as the pick cards; logo files
for anything that isn't a card are in `brand/brand_images/`.

---

## Where the numbers come from

All from the jobs repo's settled ledgers under each league's `*_DATA_ROOT`
(read from `~/.<league>_jobs.env` — only the `*_DATA_ROOT` line is parsed,
nothing else in those files is touched). One source per league, all replayed
at the alert floor, primary book set only:

| League | Ledger | Markets |
|---|---|---|
| MLB | `02_curated/bet_tracking/<product>/alerted_plays/<date>.csv` | home runs (1+, 2+, 3+), stolen bases, total bases, rbi, runs scored, nrfi, yrfi |
| NHL | `02_curated/bet_tracking/nhl_goals/alerted_plays/<date>.csv` | anytime goal, first goal |
| NFL | `02_curated/performance/nfl_td/bets.csv` | anytime td, 2+ td, first td, first td by team |
| WNBA | `02_curated/wnba_first_to_score/tracking/ledger/<date>.csv` | every first-event prop the feed alerts |

Never read: the `__with_exchanges` / `ledger_with_exchanges` shadow tracks
(exchanges are never alerted), `nhl_goals_prelive` (pre-launch shadow), the
`ev_ledger/` folders (every +EV quote, not just alerted ones). NBA has no
`~/.nba_jobs.env` on this host; `results.py` picks it up automatically once it
does. PGA alerts but has no settled ledger here, so it isn't in any recap.

**These reconcile exactly with the official trackers** — MLB/NHL
`roi_daily.csv`, NFL `bets_summary.csv`, WNBA `web/tracking_summary/rec_books.json`
— to the hundredth of a unit and to the play count. If you ever see them
disagree, stop and find out why before posting anything.

---

## Hard rules

**1. Every number traces to `results.py`.** Record, units, ROI, hit prices,
season totals — run the script, copy what it prints. Don't add up ledger rows
by hand, don't reuse a number from an earlier session, and don't take one
from the style guide's §1 checkpoints (those are months stale). If the script
can't produce a number, the post doesn't have it. Style guide §6.

**2. Check coverage before you write a word.** Ledgers settle a day or more
behind: MLB/NHL grade overnight, NFL waits for snap counts (Monday night
grades Tuesday), WNBA's R ledger runs on its own clock. `results.py` prints
`settled through` per league and a `!` line for every league that hasn't
graded through the window's end, and for MLB/NHL dates still missing their
`.done` marker. When a league is short:

- default: tell the user which league is pending and offer to wait or to post
  without it;
- if posting anyway, the copy says so plainly ("NFL's Monday-nighter grades
  tomorrow") — never present a partial window as the whole thing.

The `!` line can't tell "not graded yet" from "no games" — a league whose
season ended, or had an off day, looks the same. Settle it before writing:
`find_plays.py --league <x> --date <d>` (pick-post) shows whether anything was
alerted that day; nothing alerted means nothing to grade, and the league just
drops out of that window.

A week ending today is never complete. "This week" means through yesterday.

**3. Losing windows get posted the same way.** Style guide §3.D: honest,
briefly annoyed, resilient, season total for context, no spin. The card's hero
number is the scope's true net, whatever its sign — the frame turns pink on
a down number by itself. Never swap the scope, the window, or the slice to find
a green number; if the user asks for a "positive spin", give them the honest
framing and point at the real bright spots instead.

**4. No cherry-picked tables.** The hero, record, ROI and staked figures always
cover the *full* scope. The breakdown rows can be a subset only when they say
so: `recap_card.py` labels a truncated market table `TOP 8 OF N MARKETS BY
VOLUME` (chosen by units staked, not by result), and the player and hits tables
are labelled `TOP PLAYERS` / `BIGGEST HITS`. Keep those labels. Don't hand-edit
rows out of a config.

**5. Records are per play; units sum every top-up.** The feed re-sizes a play
as its edge grows, and the ledgers store each top-up as its own row.
`results.py` folds them back into one play: W–L counts each play once, units
staked and net sum every increment. That's the convention every tracker in the
jobs repo uses. Voids are excluded from the record and stake nothing — report
them separately if at all ("3 voids"). WNBA's points-settled and FG-settled
versions of the same prop are one bet, as on the dashboard.

**6. A hit's price is the price we alerted.** Style guide §6.3. The `best hits`
list quotes each play's *first* increment — the 🚨 alert price and book — not
the best price it later reached. Quote it as printed. Its net is the whole
play's net across every top-up.

**7. Units are the standardized ones.** The posted stake is the standardized
column (`staked_units_std` / `units_std` / `units_standardized_bet`); the raw
Kelly columns beside them overstate or understate it by 2× or more, depending
on market. `results.py` reads only the standardized ones. Round to the tenth
**half-up** (the feed's `round_units_tenth`) — `results.py`'s `units()` does;
Python's `round()` does not. ROI to one decimal, signed.

**8. Don't compare markets by stake size.** A unit is "an average play in that
market" (each market has its own norm), so 40u staked on total bases and 40u
on home runs are not the same exposure. Summing units across markets and
sports is the house convention (`roi_daily.csv`'s `ALL` rows do it), but copy
should never say one market was bet "bigger" than another.

**9. Player recaps need a sample.** By-player slices default to 2+ plays
(`--min-plays`). A single-player recap is a win celebration (style guide §3.C)
or a season receipt — not a claim about the model's read on that player. Lead
with the hits, thank the player by name, and stop.

**10. One or two emoji, or none.** Same ceiling as `pick-post` rule 7. The
one exception the style guide allows: a recap list that repeats one bullet
glyph (🤑 or ✅) down its lines reads as formatting.

**11. No profit promises.** Past tense, "tracked", "graded". Never "we'll get
it back", "easy money", "lock", or any forward-looking return claim. Style
guide §5.

---

## Step 1 — Pick the scope

| Ask | Flags | `--rows` |
|---|---|---|
| "How'd we do last night" / daily recap | (none) or `--date D` | `league` |
| Weekly across sports | `--days 7` | `league`, or `market` |
| One sport | `--league nfl --days 7` | `market` |
| One market | `--league mlb --market "home runs" --season 2026` | `hits` |
| One player | `--player "Kiah Stokes" --season 2026` | `hits` |
| Best players | `--days 7` | `player` |
| Season to date | `--season 2026` | `league` or `market` |
| Day-by-day week | `--days 7` | `date` |

Market substrings match the names `results.py` prints: `home runs`, `stolen
bases`, `total bases`, `rbi`, `runs scored`, `nrfi`, `yrfi`, `anytime goal`,
`first goal`, `anytime td`, `2+ td`, `first td`, `first td by team`, `first
basket`, `first basket by team exact`, `first three by team`, `first team`, ….
`--market "first basket"` matches every first-basket variant — narrow it if the
user meant one.

## Step 2 — Get the numbers

```bash
python3 .claude/skills/recap-post/results.py --days 7 --by league --by market --by player
```

Read the header first (rule 2). Then pull the context line for the copy — the
season total for the same scope:

```bash
python3 .claude/skills/recap-post/results.py --season 2026 --league nfl
```

`--plays` lists every graded play (win/loss/void, alerted price, stake, net,
top-up count) when you need to check one. `--json` has everything.

## Step 3 — Build the card

```bash
python3 .claude/skills/recap-post/recap_card.py --days 7 --rows market --render
```

Writes `brand/make_social_posts/cards/recap-<scope>-<rows>-<window>.json` and
renders `out/<slug>.png`. Look at the PNG before handing it over. `--dry-run`
prints the config without writing. `--title` / `--kicker` override the
headline and the small line above it — generic copy only, same as `pick-post`
rule 8: no stats, no hype words. `--accent green|cyan`; pink isn't offered,
because on this frame pink means a losing number.

The card carries only results: the scope, the window, net units, record, ROI,
units staked, and the breakdown rows. No player stats, no commentary.

## Step 4 — Write the copy

Style guide §3.D shape: **the number first → 2–4 receipts → season-to-date
line → CTA.**

**Instagram caption.** The first line stands alone before the fold and leads
with the net and the record. Then the receipts — the best hits with their
alerted prices, the market or sport that carried it (or sank it). Then the
season line for the same scope. Then "link in bio". No URLs. Spell out "first
basket prop" / "anytime touchdown" once for the IG audience. Thank a player by
name for the biggest hit when it fits (§2 pillar 5).

**Hashtag comment.** 5–10, from style guide §2 "Hashtags": a league/market
tag per sport in the post (`#MLBPicks #HomeRuns #NRFI #WNBAPicks #FirstBasket
#PlayerProps`), community tags (`#SportsBetting #EVBets #greentickets`), and on
a single-player win post the player's team-community tag. The guide has no NFL
or NHL picks tags — use `#PlayerProps` plus plain `#NFL` / `#NHL`.

**Tweet** (when asked). Same shape, shorter: the number, one or two receipts,
2–5 hashtags inline or trailing. The card is the media.

On a down window, use the §3.D losing-night register: own it in the first line
with the real number, season total for context, "onward".

## Before you hand it over

- [ ] Header showed every league in scope graded through the window's end — or
      the copy names what's pending (rule 2)
- [ ] Every number in the caption appears in `results.py` output from *this*
      session; season line from a `--season` run of the same scope
- [ ] Hero/record/ROI cover the full scope; any partial table says so (rule 4)
- [ ] Hit prices are the alerted (first) prices as printed (rule 6)
- [ ] Down windows framed honestly, no spin (rule 3)
- [ ] 0–2 emoji; hashtags 5–10 IG / 2–5 X; no profit promises
- [ ] PNG opened and looked at — names not truncated, rows legible
