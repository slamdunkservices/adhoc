# adhoc

One-off analysis and brand tooling for SDBS. Nothing here is scheduled — the
cron jobs live in `../jobs` and the models in `../models`. This repo is where
things get looked at once, or made once.

Three subprojects, each with its own README:

| Directory | What it is |
|---|---|
| `odds_analysis/` | Turns the odds scraper's CSV archive into a parquet lake, then answers questions about it: line moves, best price, prop trends, book holds |
| `brand/brand_images/` | The logo (five-sport lineup, Oct 2026), favicon, square mark, OG card, profile avatar and X header — a verbatim copy of the site repo's `images/brand/`. Read-only here; see its README to re-sync |
| `brand/make_social_posts/` | `build_card.py` renders a JSON config into a 1080×1350 PNG post card via one of the `card_*.html` templates — probability card by default, book-price card with `--odds` |
| `brand/eddm_mailer/` | `build_mailer.py` renders `mailer.json` into a print-ready two-sided 9×6.25 EDDM postcard PDF (USPS indicia + simplified address built in) plus 300-dpi proofs |
| `brand/chatgpt_ad/` | `build_ad.py` renders `ad.json` into the square image, favicon and copy sheet for a ChatGPT chat-card ad |
| `brand/whop_banner/` | `build_banner.py` renders `banner.json` into the 1200×630 PNG banner for the Whop storefront — the EDDM mailer's front, re-proportioned |
| `brand/whop_ad/` | `build_ad.py` renders each `ads/*.json` into Whop Ads creative (NBA, NFL, NHL, receipts) — 1080×1080 base, 1080×1920 vertical, 1200×628 horizontal, copy sheet with the `POST /ads` body — plus Whop's ad rules. Reuses `x_ad`'s photos and helpers |
| `brand/x_ad/` | `build_ad.py` renders each `ads/*.json` into an X promoted ad (NBA, NFL, NHL, MLB) — 1200×628 website card, 1200×1200 square, post copy — plus the X gambling-policy checklist |
| `brand/reddit_ad/` | `build.py` renders each `<slug>.html` into a 1080×1080 Reddit ad image (NBA, NFL, NHL, free month, units chart). Copy and numbers must match the site repo's FAQ and `free-trial.qmd` |
| `bet_tracking/` | R scripts over the tracked-bet spreadsheets in `NBA/` and `WNBA/` |

## Skills

| Skill | What it does |
|---|---|
| `pick-post` | Turns a pick alert (MLB, WNBA, NBA, NFL, NHL) into a finished post — card PNG, Instagram caption, hashtag comment, tweet. Default is the probability post (the model's chance of the event plus stats; no books, odds, stakes or edges — Meta rejects gambling content); the book-price version is odds mode, on request. Wraps `brand/make_social_posts/` plus the copy rules that live nowhere else |
| `recap-post` | Turns graded alert results into a summary post — overall, by sport, by market, or by player, for any window. Reads the jobs repo's settled ledgers under each `*_DATA_ROOT`; renders the `recap` card frame |

Project-scoped, in `.claude/skills/`. They travel with the repo; nothing here
is installed globally.

## Data roots

**Data lives outside this repo.** Do not commit data files, and do not hardcode
absolute paths — read them from the environment.

Every league's paths are defined in a host-local env file, `~/.<league>_jobs.env`,
sourced by the job scripts in `../jobs`. These files are not in git and are the
single source of truth for where data lives on this machine. To pick up a
league's paths in a shell:

```bash
set -a; source ~/.wnba_jobs.env; set +a
```

The env files present here:

| File | Defines |
|---|---|
| `~/.atp_jobs.env` | `ATP_DATA_ROOT` |
| `~/.f1_jobs.env` | `F1_DATA_ROOT`, `MODELS_ROOT` |
| `~/.mlb_jobs.env` | `MLB_DATA_ROOT`, `MODELS_ROOT` |
| `~/.nba_jobs.env` | `NBA_DATA_ROOT`, `MODELS_ROOT` |
| `~/.nascar_jobs.env` | `NASCAR_DATA_ROOT` |
| `~/.nfl_jobs.env` | `NFL_DATA_ROOT`, `MODELS_ROOT` |
| `~/.nhl_jobs.env` | `NHL_DATA_ROOT`, `MODELS_ROOT` |
| `~/.pga_jobs.env` | `PGA_DATA_ROOT`, `MODELS_ROOT` |
| `~/.wnba_jobs.env` | `WNBA_DATA_ROOT`, `MODELS_ROOT`, `PATH_ACCESS_KEY_ODDS_GETTER` |
| `~/.odds_jobs.env` | scraper session secrets only — no roots |

`../jobs/<league>/.env.example` documents each league's full variable set.

These files also carry secrets — GitHub tokens, Discord webhooks, service-account
paths. Never echo one wholesale, paste its contents into a file, or commit it.

Each `*_DATA_ROOT` mirrors its `gs://sdbs_<league>` bucket. `MODELS_ROOT` points
at the models repo.

### Paths this repo uses

`odds_analysis/` reads the scraper archive, which is *not* a `*_DATA_ROOT` — it
has its own variables:

- `$ODDS_RAW` — scraper output, default `~/Desktop/files/odds_getter`. Also `--raw`
- `$ODDS_LAKE` — the parquet lake, default `./data` (gitignored). Also `--lake`

`bet_tracking/` reads spreadsheets under `bet_tracking/NBA/` and
`bet_tracking/WNBA/` by repo-relative path; run the R scripts with
`bet_tracking/` as the working directory.

`brand/make_social_posts/` is self-contained — configs in `cards/`, output in
`out/`.

`brand/eddm_mailer/` is self-contained too — `mailer.json` in, `out/` out.

`brand/chatgpt_ad/` likewise — `ad.json` in, `out/` out.

`brand/whop_banner/` likewise — `banner.json` in, `out/` out.

`brand/x_ad/` likewise — `ads/*.json` in, `out/` out.

`brand/whop_ad/` likewise — `ads/*.json` in, `out/` out.

`brand/reddit_ad/` likewise — `<slug>.html` in, `out/` out.

### Brand assets

`brand/brand_images/` mirrors `../slamdunkservices.github.io/images/brand/`
(plus the two square SVGs from that repo's `images/_unused/`). **The site repo
is the source of truth** — never edit a logo here; change it there and re-copy
(recipe in `brand/brand_images/README.md`). `eddm_mailer` and `chatgpt_ad`
read from this folder; the pick cards typeset their own `SLAM DUNK [BETS]`
lockup to match the square logo and embed nothing. Brand colors and voice:
`brand/social_style_guide.md` §1.

## Conventions

- **No branches.** Work and commit directly on `main` in the main checkout — no
  feature branches, no worktrees, no PRs. If a session starts in a worktree, make
  the change in the main checkout instead and commit it there.
- No pip installs. `odds_analysis/` and `build_card.py` run on the system
  `python3` against the pandas/pyarrow already there.
- `data/` and `out/` directories are rebuildable and gitignored.
- Changing anything about odds math, keys, or CSV parsing means changing
  `odds_analysis/oddslib.py` — run `python3 oddslib.py` after; it self-tests.
