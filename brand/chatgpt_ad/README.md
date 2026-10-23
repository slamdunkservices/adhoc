# Slam Dunk Bets — ChatGPT ad

Assets for a ChatGPT **chat card** ad (the sponsored card OpenAI shows under
responses to free and Go users). Same approach as `../make_social_posts`:
copy in `ad.json`, design in `ad.html`, headless Chrome renders it.

```bash
python3 build_ad.py            # renders ad.json
```

Outputs in `out/` (gitignored):

| File | What it is |
|---|---|
| `<slug>-image-1024.png` | The square creative. Upload this one |
| `<slug>-image-512.png` | Same at thumbnail size — check legibility here, that's roughly how it shows |
| `<slug>-image-<id>-1024.png`, `-512.png` | One per entry in `image_variants` — headline options to compare; each overrides fields of `image` |
| `<slug>-favicon-128.png` | Advertiser logo / favicon, from `../brand_images/favicon-128.svg` |
| `<slug>-copy.md` | Title and copy variants with character counts |

## The format

One card: advertiser name, favicon, title, copy, one square image, one
landing URL. There is no CTA field — the whole card is clickable — so don't
bake a button into the image.

| Field | OpenAI guidance | Hard cap |
|---|---|---|
| Title | 16–24 chars | 50 |
| Copy | 32–48 chars, one line | 100 |
| Image | 1:1, 256 px minimum, ~512 shown | JPG/PNG/WEBP, under 1 MB |

The builder fails if any variant is over a hard cap and flags ⚠ in the copy
sheet when one is outside the recommended range. Ads show only to users in
the US, CA, AU, NZ, UK, JP and KR, and never to Plus/Pro/Business subscribers
or users under (or predicted under) 18. OpenAI's suggested starting CPC bid
is $3–5. Figures as of 2026-10; re-check OpenAI's ad docs before buying.

## Design notes

The image is seen at phone-thumbnail size next to a chat bubble, so it is
`slamdunk.bet` big up top in place of the logo lockup, one headline, one
pill, and the X and Instagram handles with their glyphs along the bottom; no
photo, no stats. The pitch is data and tools that teach you to find value —
not locks, not receipts — keep it that way. The only art is the logo's lineup motif — a dashed green rule
across the card under the lockup, broken by the four sport icons — drawn
inline in `ad.html` with the same paths as `../brand_images/logo-horizontal-dark.svg`. Rendering a 128 px window hangs Chrome intermittently, so the
favicon is rendered at 512 and downsampled with `sips`.
