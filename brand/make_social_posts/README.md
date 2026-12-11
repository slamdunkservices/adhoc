# Shared fonts

`fonts.css` is Barlow Condensed (latin subset, weights 500–800), base64-embedded
so a render never touches the network. The EDDM mailer, ChatGPT ad, Whop banner,
Whop ads and X ads all load it from here.

`./fetch_fonts.sh [weights]` regenerates it — only needed to add or change
weights.

The pick-card generator that used to live in this folder (`build_card.py`, the
`card_*.html` templates, `cards/`, `photos/`) and the `pick-post` / `recap-post`
skills that drove it were retired in December 2026. The code is in git history;
the source photos and rendered cards were never committed and are gone.
