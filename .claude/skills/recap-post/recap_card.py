#!/usr/bin/env python3
"""
recap_card.py — a results slice -> a `recap` card config (and optionally the PNG).

Same window/filter flags as results.py; `--rows` picks what the breakdown
table lists. Every number on the card comes out of results.py's loaders in this
same process, so the card and `results.py` cannot disagree.

    python3 recap_card.py --date 2026-10-11 --rows league            # overall day
    python3 recap_card.py --days 7 --rows market                     # overall week
    python3 recap_card.py --league nfl --days 7 --rows market        # one sport
    python3 recap_card.py --league mlb --market "home runs" --season 2026 --rows hits
    python3 recap_card.py --player "Kiah Stokes" --season 2026 --rows hits
    python3 recap_card.py --days 7 --rows player                     # top players
    ... --render                                                     # also build the PNG
    ... --dry-run                                                    # print, write nothing

Writes brand/make_social_posts/cards/recap-<scope>-<rows>-<window>.json — committed,
like the pick configs. --render then runs build_card.py; the PNG lands in out/.

Row sets (at most 8 — what the frame holds):
  league  every league in the window, best net first
  market  league-qualified markets; if more than 8, the 8 with the most units
          STAKED (not the 8 best — a recap that only lists winners is spin),
          then ordered by net, and the table label says "TOP 8 OF N BY VOLUME"
  player  best players by net, --min-plays (default 2); label says "TOP PLAYERS"
  hits    the biggest winners: player, market, alerted price + book, play net
  date    one row per day (for a week recap); a range over 8 days is refused
"""
import argparse
import json
import os
import subprocess
import sys
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import results as R  # noqa: E402

REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
CARDS = os.path.join(REPO, "brand", "make_social_posts")
MAX_ROWS = 8


def period_label(since, until, label):
    if label.startswith("season"):
        return "%s SEASON TO DATE" % label.split()[1]
    s, u = date.fromisoformat(since), date.fromisoformat(until)
    if s == u:
        return s.strftime("%a %b %-d, %Y").upper()
    if s.month == u.month:
        return ("%s – %d, %d" % (s.strftime("%b %-d"), u.day, u.year)).upper()
    return ("%s – %s" % (s.strftime("%b %-d"), u.strftime("%b %-d, %Y"))).upper()


def pct(x, signed=True):
    return "—" if x is None else ("%+.1f%%" if signed else "%.1f%%") % (100 * x)


def scope(a):
    """(league pill, title, slug part) for the filters given."""
    lg = [x.upper() for x in (a.league or [])]
    pill = "/".join(lg) if lg else "ALL SPORTS"
    if a.player:
        return pill, a.player.upper(), R.fold(a.player).replace(" ", "-")
    if a.market:
        mk = a.market.lstrip("=").strip()
        return pill, mk.upper(), "-".join(filter(None, ["-".join(lg).lower(), R.fold(mk).replace(" ", "-")]))
    if lg:
        return pill, "%s RESULTS" % pill, "-".join(lg).lower()
    return pill, "ALL SPORTS", "all"


def build_rows(kind, plays, a):
    if kind == "hits":
        hits = R.best_hits(plays, MAX_ROWS)
        rows = [{"label": p["player"].upper(),
                 "sub": "%s%s" % ("" if a.league and len(a.league) == 1 else p["league"] + " · ",
                                  p["market"].upper()),
                 "mid": "%s %s" % (R.american(p["odds"]), p["book"].upper()),
                 "net": R.units(p["net"], True)} for p in hits]
        return rows, "BIGGEST HITS · ALERTED PRICE"
    groups = R.grouped(plays, kind)
    note = {"league": "BY SPORT", "market": "BY MARKET", "date": "BY DAY",
            "player": "TOP PLAYERS"}[kind]
    if kind == "player":
        groups = [g for g in groups if g["plays"] >= a.min_plays][:MAX_ROWS]
        note += " · %d+ PLAYS" % a.min_plays if a.min_plays > 1 else ""
    elif kind == "date":
        if len(groups) > MAX_ROWS:
            sys.exit("%d days won't fit — use --rows league/market for a window over %d days"
                     % (len(groups), MAX_ROWS))
    elif len(groups) > MAX_ROWS:
        n = len(groups)
        groups = sorted(groups, key=lambda g: g["staked"], reverse=True)[:MAX_ROWS]
        groups.sort(key=lambda g: g["net"], reverse=True)
        note = "TOP %d OF %d MARKETS BY VOLUME" % (MAX_ROWS, n)
    rows = []
    for g in groups:
        key = g["key"]
        if kind == "date":
            label, sub = date.fromisoformat(key).strftime("%a %b %-d").upper(), ""
        elif kind == "market":
            lg, _, mk = key.partition(" ")
            single = a.league and len(a.league) == 1
            label, sub = mk.upper(), ("" if single else lg)
        elif kind == "player":
            name, _, lg = key.rpartition(" (")
            label, sub = name.upper(), lg.rstrip(")")
        else:
            label, sub = key, ""
        rows.append({"label": label, "sub": sub, "mid": "%d-%d" % (g["wins"], g["losses"]),
                     "net": R.units(g["net"], True)})
    return rows, note


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--rows", choices=("league", "market", "player", "hits", "date"), required=True)
    ap.add_argument("--league", choices=R.LEAGUES, action="append")
    ap.add_argument("--market")
    ap.add_argument("--player")
    ap.add_argument("--date")
    ap.add_argument("--since")
    ap.add_argument("--until")
    ap.add_argument("--days", type=int)
    ap.add_argument("--season", type=int)
    ap.add_argument("--min-plays", type=int, default=2)
    ap.add_argument("--title", help="override the headline (uppercase)")
    ap.add_argument("--kicker", help="override the small line above the title")
    # No pink: on this frame pink means a losing number, so a pink accent would
    # read as a down week however the week went.
    ap.add_argument("--accent", choices=("green", "cyan"), default="green")
    ap.add_argument("--slug", help="override the output slug")
    ap.add_argument("--render", action="store_true", help="also run build_card.py")
    ap.add_argument("--dry-run", action="store_true", help="print the config, write nothing")
    a = ap.parse_args()

    since, until, label = R.parse_window(a)
    leagues = a.league or list(R.LEAGUES)
    incs, coverage, provisional, skipped = R.load(leagues, since, until)
    plays = R.to_plays(incs)
    if a.market:
        plays = [p for p in plays if R.market_match(a.market, p["market"])]
    if a.player:
        plays = [p for p in plays if R.fold(a.player) in R.fold(p["player"])]
    s = R.summarize(plays)
    if not s["plays"]:
        sys.exit("no graded plays for that window/filter — nothing to recap")

    late = sorted(lg for lg, d in coverage.items() if d < until)
    if late and not a.season:
        print("WARNING: nothing graded through %s for %s — no games since, or not graded yet?"
              % (until, ", ".join(late)), file=sys.stderr)
    if provisional:
        print("WARNING: provisional (no .done marker): %s" % ", ".join(provisional), file=sys.stderr)

    pill, title, scope_slug = scope(a)
    rows, table_label = build_rows(a.rows, plays, a)
    win = a.date or (label.replace(" ", "") if label.startswith("season") else "%s_%s" % (since, until))
    slug = a.slug or "recap-%s-%s-%s" % (scope_slug, a.rows, win)

    cfg = {
        "slug": slug,
        "template": "recap",
        "accent": a.accent,
        "league": pill,
        "tag_sub": "RESULTS",
        "kicker": a.kicker or ("THE RECEIPTS" if s["net"] >= 0 else "EVERY PLAY, GRADED"),
        "title": a.title or title,
        "period": period_label(since, until, label),
        "net": R.units(s["net"], True),
        "record": "%d-%d" % (s["wins"], s["losses"]),
        "roi": pct(s["roi"]),
        "staked": R.units(s["staked"]),
        "table_label": table_label,
        "rows": rows,
    }
    text = json.dumps(cfg, indent=2, ensure_ascii=False)
    if a.dry_run:
        print(text)
        return
    path = os.path.join(CARDS, "cards", slug + ".json")
    with open(path, "w") as fh:
        fh.write(text + "\n")
    print(os.path.relpath(path, REPO))
    if a.render:
        subprocess.run([sys.executable, "build_card.py", os.path.join("cards", slug + ".json")],
                       cwd=CARDS, check=True)


if __name__ == "__main__":
    main()
