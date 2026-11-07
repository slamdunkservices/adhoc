#!/usr/bin/env python3
"""
lint_copy.py — flag gambling vocabulary in a prob-mode post bundle.

Instagram/Meta reject gambling content, so the default pick post (SKILL.md
rule 0) carries no books, odds, stakes, edges or betting slang anywhere: not
on the card, not in the caption, not in the hashtag comment, not in the tweet.
This scans the copy file and the card configs for the words that slipped
through in the past.

Usage:
    python3 lint_copy.py brand/make_social_posts/out/posts-2026-11-07.txt
    python3 lint_copy.py out/posts-2026-11-07.txt cards/ayo-dosunmu-first-basket-2026-11-07.json
    python3 lint_copy.py --odds-ok out/posts.txt     # odds-mode bundle: only report, never fail

Exit status 1 when a hard term is found (0 with --odds-ok). Soft terms —
words that are fine in a sentence about basketball but usually mean betting
here — are reported as warnings and never fail the run.

A JSON config is checked only in prob mode (no "mode", or "mode": "prob"):
the text slots that reach the PNG are scanned, and the presence of
book / books / odds / stake is a warning — the builder ignores them, but
they shouldn't be riding along in a config that is supposed to be clean.

READ-ONLY.
"""
import json
import re
import sys

# Fails the lint. Word-boundary, case-insensitive. Hashtags are matched on the
# tag's text, so #NBABets trips "bets" and #PlayerProps trips "props".
HARD = [
    r"bet", r"bets", r"betting", r"bettors?", r"wagers?", r"wagering",
    r"gambl(?:e|ing|er)", r"odds", r"sportsbooks?", r"bookies?",
    r"stakes?", r"units?", r"kelly", r"bankroll", r"roi",
    r"edges?", r"\+?ev", r"fair value", r"mispriced",
    r"props?", r"parlays?", r"picks?", r"tail(?:ed|ing)?", r"cash(?:ed|es)?",
    r"tickets?", r"locks?", r"good luck", r"gl",
    r"21\+", r"1-800-gambler",
    # books and exchanges, as words or hashtags
    r"draftkings", r"fanduel", r"betmgm", r"caesars", r"bet365", r"espn ?bet",
    r"fanatics", r"betrivers", r"hard ?rock(?: ?bet)?", r"thescore(?: ?bet)?",
    r"kalshi", r"novig", r"polymarket", r"\bdk\b", r"\bfd\b", r"\bmgm\b",
]
# Reported, never fatal.
SOFT = [
    r"value", r"plays?", r"line", r"price", r"books?", r"hits?", r"free",
    r"receipts?", r"green",
]

# American-odds price: +737, -110 — but not the "-108" in a 112-108 score, and
# not a date fragment, both of which have a digit right before the sign.
PRICE = re.compile(r"(?<![\w.])\+\d{3,4}\b|(?<![\d\w])-\d{3,4}\b")
# Unit notation: 1.3u, 0.8u, +30u
UNITS = re.compile(r"(?<![\w.])[+-]?\d+(?:\.\d+)?u\b", re.I)

CONFIG_TEXT_KEYS = ("tag_sub", "chip", "pick_text", "note", "pick_sub",
                    "stake_sub", "footer_note", "prob_sub")
CONFIG_ODDS_KEYS = ("book", "books", "odds", "stake")


def compile_terms(terms):
    return [re.compile(r"(?<![\w])(?:%s)(?![\w])" % t, re.I) for t in terms]


HARD_RX = compile_terms(HARD)
SOFT_RX = compile_terms(SOFT)


def scan_text(text):
    """-> (hard_hits, soft_hits) as lists of (line_no, term, line)."""
    hard, soft = [], []
    for n, raw in enumerate(text.splitlines(), 1):
        # a hashtag is scanned as its words: #NBABets -> "NBA Bets"
        line = re.sub(r"#(\w+)", lambda m: " " + re.sub(r"(?<=[a-z])(?=[A-Z])", " ", m.group(1)) + " ", raw)
        for rx in HARD_RX:
            m = rx.search(line)
            if m:
                hard.append((n, m.group(0), raw.strip()))
        for rx in (PRICE, UNITS):
            m = rx.search(raw)
            if m:
                hard.append((n, m.group(0), raw.strip()))
        for rx in SOFT_RX:
            m = rx.search(line)
            if m:
                soft.append((n, m.group(0), raw.strip()))
    return hard, soft


def scan_config(path):
    cfg = json.load(open(path))
    if cfg.get("mode", "prob") != "prob":
        return [], ["%s: mode is %r — not linted" % (path, cfg["mode"])]
    hard, soft = [], []
    for k in CONFIG_TEXT_KEYS:
        v = cfg.get(k)
        if not v:
            continue
        h, s = scan_text(str(v))
        hard += ["%s: %s = %r matches %r" % (path, k, v, t) for _, t, _ in h]
        soft += ["%s: %s = %r matches %r (soft)" % (path, k, v, t) for _, t, _ in s]
    stray = [k for k in CONFIG_ODDS_KEYS if k in cfg]
    if stray:
        soft.append("%s: carries %s — ignored in prob mode, but a clean config leaves them out"
                    % (path, ", ".join(stray)))
    return hard, soft


def main(argv):
    odds_ok = "--odds-ok" in argv
    paths = [a for a in argv if not a.startswith("-")]
    if not paths:
        sys.exit(__doc__.strip())

    failed = False
    for path in paths:
        if path.endswith(".json"):
            hard, soft = scan_config(path)
            for line in hard:
                print("FAIL  " + line)
            for line in soft:
                print("warn  " + line)
            failed |= bool(hard)
            if not hard and not soft:
                print("ok    %s" % path)
            continue

        text = open(path, encoding="utf-8").read()
        hard, soft = scan_text(text)
        for n, term, line in hard:
            print("FAIL  %s:%d  %-14r %s" % (path, n, term, line[:100]))
        for n, term, line in soft:
            print("warn  %s:%d  %-14r %s" % (path, n, term, line[:100]))
        failed |= bool(hard)
        if not hard and not soft:
            print("ok    %s" % path)

    if failed and not odds_ok:
        print("\nhard terms found — see SKILL.md rule 0")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
