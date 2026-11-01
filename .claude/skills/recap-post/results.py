#!/usr/bin/env python3
"""
results.py — graded results of every alerted play, across every league.

Reads the settled ledgers the jobs repo writes, unifies them into one play-level
table, and slices it four ways — the four recap posts:

    python3 results.py                          # overall, yesterday
    python3 results.py --by league              # by sport
    python3 results.py --by market              # by market (league-qualified)
    python3 results.py --by player --top 10     # by player, best net first
    python3 results.py --league mlb --by market --days 7
    python3 results.py --market "home runs" --season 2026
    python3 results.py --player "Kiah Stokes" --season 2026
    python3 results.py --since 2026-10-06 --until 2026-10-12
    python3 results.py --json                   # machine-readable, every slice
    python3 results.py --plays                  # the play rows themselves

READ-ONLY. Opens ledgers and writes nothing, anywhere.

Where the numbers come from (one source per league, all at the alert floor,
primary track only — the ``__with_exchanges`` / ``ledger_with_exchanges``
shadow tracks are never read, because exchanges are never alerted):

  MLB   $MLB_DATA_ROOT/02_curated/bet_tracking/<product>/alerted_plays/<date>.csv
        products: home_runs, stolen_bases, total_bases, rbi, runs, nrfi_yrfi
  NHL   $NHL_DATA_ROOT/02_curated/bet_tracking/nhl_goals/alerted_plays/<date>.csv
        (nhl_goals_prelive is the pre-launch shadow — never read)
  NFL   $NFL_DATA_ROOT/02_curated/performance/nfl_td/bets.csv
  WNBA  $WNBA_DATA_ROOT/02_curated/wnba_first_to_score/tracking/ledger/<date>.csv
  NBA   same shape as WNBA under $NBA_DATA_ROOT, or the jobs adapter's
        bet_tracking/nba_first_events/alerted_plays/ — whichever exists.
        No ~/.nba_jobs.env on this host yet, so NBA is skipped until there is.

Every source is the chronological top-up replay: one row per INCREMENT, so a
play the feed sized up three times is three rows. This script groups increments
back into plays (one identity per league/date/game/player/market) and sums the
stake and net across them. Record and hit counts are per play; units are summed
over increments — the same convention every tracker in the jobs repo uses.

Units are always the STANDARDIZED column — the stake the Discord alert posted:
``staked_units_std``/``net_units_std`` (MLB, NHL), ``units_std``/``net_units``
(NFL), ``units_standardized_bet``/``units_standardized_net`` (WNBA/NBA). The raw
Kelly columns sitting next to them are not what anyone was told to bet.

Voids stake nothing. MLB/NHL/WNBA already zero them; NFL keeps ``units_std`` on
a non-played row, so it is zeroed here — matching nfl_td_ledger's own summary.

Dates are game dates on the US/Eastern calendar. NFL carries a UTC kickoff and
is converted, so a Monday 8:15 pm ET kickoff counts on Monday.

Settlement lags. A date is only FINAL for MLB/NHL once its state/.done marker
exists; before that its rows are provisional, and the text output says so. The
coverage block lists each league's last settled date — a "yesterday" recap that
silently drops a league that hasn't graded yet is a wrong recap.
"""
import argparse
import csv
import glob
import json
import os
import re
import sys
import unicodedata
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal, ROUND_HALF_UP

try:
    from zoneinfo import ZoneInfo
    ET = ZoneInfo("America/New_York")
except Exception:  # pragma: no cover — every python3 here has zoneinfo
    ET = timezone(timedelta(hours=-4))

LEAGUES = ("mlb", "nfl", "nhl", "wnba", "nba")

# product dir -> human market name. The market column refines it (HR 1+/2+/3+,
# NRFI vs YRFI), see mlb_market().
MLB_PRODUCTS = {
    "home_runs": "home runs",
    "stolen_bases": "stolen bases",
    "total_bases": "total bases",
    "rbi": "rbi",
    "runs": "runs scored",
    "nrfi_yrfi": "nrfi/yrfi",
}
NHL_MARKETS = {"anytime": "anytime goal", "first": "first goal"}
NFL_MARKETS = {"1+": "anytime td", "2+": "2+ td", "FTD": "first td", "TFTD": "first td by team"}

BOOKS = {
    "draftkings": "DK", "fanduel": "FD", "betmgm": "MGM", "mgm": "MGM",
    "betrivers": "BR", "caesars": "CSR", "fanatics": "Fanatics",
    "thescore": "theScore", "thescorebet": "theScore", "espnbet": "ESPN BET",
    "hardrockbet": "Hard Rock", "hard rock": "Hard Rock", "bet365": "bet365",
}


# ----------------------------------------------------------------- helpers

def env_root(league):
    """*_DATA_ROOT from the environment, else from ~/.<league>_jobs.env.

    Those env files also carry webhooks and tokens. Only the one *_DATA_ROOT
    line is ever parsed out of them; nothing else is read into memory or echoed.
    """
    var = "%s_DATA_ROOT" % league.upper()
    if os.environ.get(var):
        return os.environ[var]
    path = os.path.expanduser("~/.%s_jobs.env" % league)
    if not os.path.exists(path):
        return None
    pat = re.compile(r"^\s*(?:export\s+)?%s\s*=\s*(.*)$" % var)
    with open(path) as fh:
        for line in fh:
            m = pat.match(line)
            if m:
                val = m.group(1).strip().strip('"').strip("'")
                return os.path.expanduser(os.path.expandvars(val)) or None
    return None


def fold(s):
    s = unicodedata.normalize("NFKD", s or "")
    return "".join(c for c in s if not unicodedata.combining(c)).lower().strip()


def market_match(flt, name):
    """--market filter: a substring of the market name, or the exact name when
    the filter starts with '=' ('=first basket' skips 'first basket by team')."""
    f = fold(flt)
    return fold(name) == f[1:].strip() if f.startswith("=") else f in fold(name)


def fnum(v, default=0.0):
    try:
        f = float(v)
        return default if f != f else f  # NaN -> default
    except (TypeError, ValueError):
        return default


def truthy(v):
    return str(v).strip().lower() in ("true", "1", "t", "yes")


def units(x, signed=False):
    """Tenth, half-up — the feed's round_units_tenth. Python round() is banker's."""
    q = Decimal(str(x)).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
    if q == 0:
        q = Decimal("0.0")
    s = "%s" % q
    return ("+" + s if signed and q > 0 else s) + "u"


def american(o):
    o = int(round(fnum(o)))
    return "+%d" % o if o > 0 else "%d" % o


def read_rows(path):
    with open(path, newline="") as fh:
        return list(csv.DictReader(fh))


def dated_files(directory, since, until):
    """<dir>/YYYY-MM-DD.csv within [since, until], by filename — cheap pruning."""
    out = []
    for p in glob.glob(os.path.join(directory, "*.csv")):
        d = os.path.basename(p)[:-4]
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", d) and since <= d <= until:
            out.append((d, p))
    return sorted(out)


def all_dates(directory):
    return sorted(os.path.basename(p)[:-4] for p in glob.glob(os.path.join(directory, "*.csv"))
                  if re.fullmatch(r"\d{4}-\d{2}-\d{2}", os.path.basename(p)[:-4]))


def book_name(b):
    return BOOKS.get(fold(b).replace(" ", ""), BOOKS.get(fold(b), b))


# ------------------------------------------------- per-source increment loaders
#
# Each yields increment dicts with the same keys:
#   league market date game player team book odds stake net won void
# `odds`/`book` are that increment's; play-level odds are the FIRST increment's
# (the 🚨 alert price), see to_plays().

def tracker_increments(root, product_dir, league, market_of, since, until, finals):
    """jobs/tools/tracking/track_bets output — MLB products, NHL goals, NBA adapter."""
    base = os.path.join(root, "02_curated", "bet_tracking", product_dir)
    done_dir = os.path.join(root, "state", "bet_tracking", product_dir)
    files = dated_files(os.path.join(base, "alerted_plays"), since, until)
    for d, path in files:
        finals.setdefault(league, {})[d] = finals.get(league, {}).get(d, True) and \
            os.path.exists(os.path.join(done_dir, d + ".done"))
        for r in read_rows(path):
            void = truthy(r.get("void"))
            stamp = r.get("edge_run_timestamp") or r.get("inference_run_timestamp") or ""
            yield {
                "league": league.upper(),
                "market": market_of(r),
                "date": r["date"],
                "game": r.get("game_pk", ""),
                "player": r.get("player", "") or r.get("team", ""),
                "team": r.get("team", ""),
                "book": book_name(r.get("best_book", "")),
                "odds": fnum(r.get("american_odds")),
                "stake": 0.0 if void else fnum(r.get("staked_units_std")),
                "net": 0.0 if void else fnum(r.get("net_units_std")),
                "won": truthy(r.get("won")),
                "void": void,
                "stamp": stamp,
            }


def mlb_market(product):
    def f(r):
        m = (r.get("market") or "").strip()
        if product == "home_runs":
            return "home runs" if m in ("", "1+") else "home runs %s" % m
        if product == "nrfi_yrfi":
            return m.lower() or "nrfi/yrfi"
        return MLB_PRODUCTS[product]
    return f


def mlb_increments(root, since, until, finals, coverage):
    for product in MLB_PRODUCTS:
        d = os.path.join(root, "02_curated", "bet_tracking", product, "alerted_plays")
        dates = all_dates(d)
        if dates:
            coverage.setdefault("MLB", []).append(dates[-1])
        yield from tracker_increments(root, product, "mlb", mlb_market(product), since, until, finals)


def nhl_increments(root, since, until, finals, coverage):
    d = os.path.join(root, "02_curated", "bet_tracking", "nhl_goals", "alerted_plays")
    dates = all_dates(d)
    if dates:
        coverage.setdefault("NHL", []).append(dates[-1])
    yield from tracker_increments(
        root, "nhl_goals", "nhl",
        lambda r: NHL_MARKETS.get(r.get("market", ""), r.get("market", "")),
        since, until, finals)


def nfl_increments(root, since, until, finals, coverage):
    path = os.path.join(root, "02_curated", "performance", "nfl_td", "bets.csv")
    if not os.path.exists(path):
        return
    last = None
    for r in read_rows(path):
        try:
            ko = datetime.fromisoformat(r["kickoff"].replace("Z", "+00:00"))
        except (KeyError, ValueError):
            continue
        d = ko.astimezone(ET).date().isoformat()
        last = max(last or d, d)
        if not (since <= d <= until):
            continue
        played = truthy(r.get("played"))
        yield {
            "league": "NFL",
            "market": NFL_MARKETS.get(r.get("market", ""), r.get("market", "")),
            "date": d,
            "game": r.get("game_id", ""),
            "player": r.get("player", ""),
            "team": r.get("team", ""),
            "book": book_name(r.get("book", "")),
            "odds": fnum(r.get("american_odds")),
            # Non-played rows keep units_std; they staked nothing (voided by the book).
            "stake": fnum(r.get("units_std")) if played else 0.0,
            "net": fnum(r.get("net_units")) if played else 0.0,
            "won": played and fnum(r.get("y")) >= 1,
            "void": not played,
            "stamp": r.get("snap_ts", ""),
        }
    if last:
        coverage.setdefault("NFL", []).append(last)


def first_event_market(r):
    """WNBA/NBA market = prop_type. The book's points-settled and FG-settled
    versions of a prop (bet_level_1 First Points / First FGM) are one bet on the
    published tracker (web/tracking_summary), so they are one play here too —
    otherwise a posted record disagrees with the dashboard's."""
    return (r.get("prop_type") or "").strip().lower()


def first_event_increments(root, league, since, until, finals, coverage):
    ledger = os.path.join(root, "02_curated", "%s_first_to_score" % league, "tracking", "ledger")
    if os.path.isdir(ledger):
        dates = all_dates(ledger)
        if dates:
            coverage.setdefault(league.upper(), []).append(dates[-1])
        for d, path in dated_files(ledger, since, until):
            finals.setdefault(league, {})[d] = True  # the R ledger only writes settled days
            for r in read_rows(path):
                res = (r.get("result") or "").strip().lower()
                void = res == "void"
                yield {
                    "league": league.upper(),
                    "market": first_event_market(r),
                    "date": r["date"],
                    "game": r.get("game_id", ""),
                    "player": r.get("play", ""),
                    "team": "",
                    "book": book_name(r.get("book", "")),
                    "odds": fnum(r.get("line_book")),
                    "stake": 0.0 if void else fnum(r.get("units_standardized_bet")),
                    "net": 0.0 if void else fnum(r.get("units_standardized_net")),
                    "won": res == "win",
                    "void": void,
                    # timestamp_id orders increments within a play; run_timestamp_utc
                    # is the run that sized it.
                    "stamp": "%s|%06d" % (r.get("run_timestamp_utc", ""),
                                          int(fnum(r.get("timestamp_id")))),
                }
        return
    # Fallback: the jobs adapter (tools/tracking/adapters/nba_first_events.py).
    product = "%s_first_events" % league
    d = os.path.join(root, "02_curated", "bet_tracking", product, "alerted_plays")
    dates = all_dates(d)
    if dates:
        coverage.setdefault(league.upper(), []).append(dates[-1])
    yield from tracker_increments(root, product, league,
                                  lambda r: (r.get("market") or "").lower(),
                                  since, until, finals)


# ------------------------------------------------------------------- plays

def to_plays(incs):
    """Increments -> plays. Odds/book of a play are its first increment's: the
    price the 🚨 alert went out at. Stake and net sum every top-up."""
    plays = {}
    for i in sorted(incs, key=lambda x: x["stamp"]):
        k = (i["league"], i["date"], i["game"], fold(i["player"]), i["market"])
        p = plays.get(k)
        if p is None:
            p = plays[k] = dict(i, increments=0, stake=0.0, net=0.0,
                                best_odds=i["odds"])
        p["increments"] += 1
        p["stake"] += i["stake"]
        p["net"] += i["net"]
        p["best_odds"] = max(p["best_odds"], i["odds"])
        p["won"] = p["won"] or i["won"]
        p["void"] = p["void"] and i["void"]
    for p in plays.values():
        p.pop("stamp", None)
        p["stake"] = round(p["stake"], 4)
        p["net"] = round(p["net"], 4)
    return sorted(plays.values(), key=lambda p: (p["date"], p["league"], p["market"], p["player"]))


def summarize(plays):
    graded = [p for p in plays if not p["void"]]
    wins = [p for p in graded if p["won"]]
    staked = sum(p["stake"] for p in graded)
    net = sum(p["net"] for p in graded)
    return {
        "plays": len(graded),
        "wins": len(wins),
        "losses": len(graded) - len(wins),
        "voids": len(plays) - len(graded),
        "hit_rate": round(len(wins) / len(graded), 4) if graded else None,
        "staked": round(staked, 3),
        "net": round(net, 3),
        "roi": round(net / staked, 4) if staked else None,
        "days": len({p["date"] for p in graded}),
        "winning_days": sum(1 for d in {p["date"] for p in graded}
                            if sum(q["net"] for q in graded if q["date"] == d) > 0),
    }


def group_key(by):
    return {
        "overall": lambda p: "ALL",
        "league": lambda p: p["league"],
        "market": lambda p: "%s %s" % (p["league"], p["market"]),
        "player": lambda p: "%s (%s)" % (p["player"], p["league"]),
        "date": lambda p: p["date"],
    }[by]


def grouped(plays, by):
    groups = {}
    for p in plays:
        groups.setdefault(group_key(by)(p), []).append(p)
    rows = [dict(summarize(v), key=k) for k, v in groups.items()]
    if by == "date":
        rows.sort(key=lambda r: r["key"])
    else:
        rows.sort(key=lambda r: r["net"], reverse=True)
    return rows


def best_hits(plays, n):
    """Winners, biggest net first — the receipts list. Odds are the alerted price."""
    w = [p for p in plays if p["won"] and not p["void"]]
    w.sort(key=lambda p: (p["net"], p["odds"]), reverse=True)
    return w[:n]


# -------------------------------------------------------------------- main

def parse_window(a):
    today = datetime.now(ET).date()
    if a.date:
        return a.date, a.date, a.date
    if a.season:
        return "%d-01-01" % a.season, "%d-12-31" % a.season, "season %d" % a.season
    if a.days:
        until = a.until or (today - timedelta(days=1)).isoformat()
        u = date.fromisoformat(until)
        return (u - timedelta(days=a.days - 1)).isoformat(), until, "last %d days" % a.days
    if a.since or a.until:
        s = a.since or "2000-01-01"
        u = a.until or today.isoformat()
        return s, u, "%s → %s" % (s, u)
    y = (today - timedelta(days=1)).isoformat()
    return y, y, y


def load(leagues, since, until):
    finals, coverage, incs, skipped = {}, {}, [], []
    for lg in leagues:
        root = env_root(lg)
        if not root or not os.path.isdir(root):
            skipped.append("%s (no %s_DATA_ROOT on this host)" % (lg.upper(), lg.upper()))
            continue
        if lg == "mlb":
            incs += list(mlb_increments(root, since, until, finals, coverage))
        elif lg == "nhl":
            incs += list(nhl_increments(root, since, until, finals, coverage))
        elif lg == "nfl":
            incs += list(nfl_increments(root, since, until, finals, coverage))
        else:
            incs += list(first_event_increments(root, lg, since, until, finals, coverage))
    provisional = sorted({"%s %s" % (lg.upper(), d) for lg, ds in finals.items()
                          for d, ok in ds.items() if not ok})
    # A league's last settled date is the OLDEST of its products' last dates —
    # if HR has graded 10-11 but steals stop at 10-10, MLB is through 10-10.
    cov = {lg: min(ds) for lg, ds in coverage.items()}
    return incs, cov, provisional, skipped


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--by", choices=("overall", "league", "market", "player", "date"),
                    action="append", help="slice(s) to print; repeatable (default: overall + league)")
    ap.add_argument("--league", choices=LEAGUES, action="append", help="default: all")
    ap.add_argument("--market", help="substring of the market name, e.g. 'home runs', 'first basket'; "
                    "prefix '=' for an exact match ('=first basket')")
    ap.add_argument("--player", help="substring, accent-insensitive")
    ap.add_argument("--date", help="one game date, YYYY-MM-DD (default: yesterday ET)")
    ap.add_argument("--since")
    ap.add_argument("--until")
    ap.add_argument("--days", type=int, help="trailing N days ending --until (default: yesterday)")
    ap.add_argument("--season", type=int, help="calendar season, e.g. 2026")
    ap.add_argument("--top", type=int, default=15, help="rows per slice (default 15)")
    ap.add_argument("--hits", type=int, default=8, help="best winners to list (default 8)")
    ap.add_argument("--min-plays", type=int, default=1, help="hide groups with fewer plays (player slice)")
    ap.add_argument("--plays", action="store_true", help="print every play row")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    since, until, label = parse_window(a)
    leagues = a.league or list(LEAGUES)
    incs, coverage, provisional, skipped = load(leagues, since, until)
    plays = to_plays(incs)
    if a.market:
        plays = [p for p in plays if market_match(a.market, p["market"])]
    if a.player:
        plays = [p for p in plays if fold(a.player) in fold(p["player"])]

    slices = a.by or ["overall", "league"]
    out = {
        "window": {"since": since, "until": until, "label": label},
        "filters": {"league": a.league, "market": a.market, "player": a.player},
        "coverage": coverage,
        "provisional": provisional,
        "skipped": skipped,
        "overall": summarize(plays),
        "slices": {},
        "hits": best_hits(plays, a.hits),
    }
    for s in slices:
        rows = grouped(plays, s)
        if s == "player":
            rows = [r for r in rows if r["plays"] >= a.min_plays]
        out["slices"][s] = rows if s == "date" else rows[: a.top]
        if s == "player":
            out["slices"]["player_worst"] = sorted(rows, key=lambda r: r["net"])[: min(5, a.top)]
    if a.plays:
        out["plays"] = plays

    if a.json:
        json.dump(out, sys.stdout, indent=1, default=str)
        print()
        return

    print("RESULTS  %s  (%s → %s)" % (label, since, until))
    flt = ", ".join("%s=%s" % (k, v) for k, v in out["filters"].items() if v)
    if flt:
        print("filters  " + flt)
    print("settled through  " + "  ".join("%s %s" % kv for kv in sorted(coverage.items())))
    late = [lg for lg, d in coverage.items() if d < until and since <= until]
    if late:
        print("  ! nothing graded after the date shown for: %s — either no games/alerts since"
              " (off day, season over) or not graded yet. Find out which before posting"
              % ", ".join(sorted(late)))
    if provisional:
        print("  ! provisional (no .done marker yet): " + ", ".join(provisional))
    for s in skipped:
        print("  - skipped " + s)
    print()

    def line(r, key_w):
        hr = "%.0f%%" % (100 * r["hit_rate"]) if r["hit_rate"] is not None else "—"
        roi = "%+.1f%%" % (100 * r["roi"]) if r["roi"] is not None else "—"
        return "%-*s  %4d-%-4d %5s  staked %8s  net %9s  ROI %7s" % (
            key_w, r["key"][:key_w], r["wins"], r["losses"], hr,
            units(r["staked"]), units(r["net"], True), roi)

    o = out["overall"]
    print(line(dict(o, key="OVERALL"), 34)
          + ("   voids %d" % o["voids"] if o["voids"] else "")
          + ("   days %d (%d up)" % (o["days"], o["winning_days"]) if o["days"] > 1 else ""))
    for s in slices:
        if s == "overall":
            continue
        print("\nby %s" % s)
        for r in out["slices"][s]:
            print("  " + line(r, 34))
        if s == "player" and out["slices"].get("player_worst"):
            print("  …worst")
            for r in out["slices"]["player_worst"]:
                print("  " + line(r, 34))
    if out["hits"]:
        print("\nbest hits (alerted price, play net)")
        for p in out["hits"]:
            print("  %s  %-4s %-22s %-24s %6s %-9s %s" % (
                p["date"], p["league"], p["player"][:22], p["market"][:24],
                american(p["odds"]), p["book"][:9], units(p["net"], True)))
    if a.plays:
        print("\nplays")
        for p in plays:
            res = "VOID" if p["void"] else ("W" if p["won"] else "L")
            print("  %s  %-4s %-22s %-24s %6s %-9s %-4s stake %6s net %7s%s" % (
                p["date"], p["league"], p["player"][:22], p["market"][:24],
                american(p["odds"]), p["book"][:9], res, units(p["stake"]),
                units(p["net"], True), "  (x%d)" % p["increments"] if p["increments"] > 1 else ""))


if __name__ == "__main__":
    main()
