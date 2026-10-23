# Slam Dunk Bets — EDDM mailer

A two-sided **9 × 6.25 in** postcard for a USPS Every Door Direct Mail
(EDDM Retail) drop. Same idea as `../make_social_posts`: copy and layout live
in a JSON config, the design in an HTML/CSS template, and headless Chrome
renders it. The deliverable is a vector PDF, not a screenshot.

```bash
python3 build_mailer.py            # renders mailer.json
python3 build_mailer.py --open     # ...and reveals the PDF in Finder
```

Outputs in `out/` (gitignored):

| File | What it is |
|---|---|
| `<slug>.pdf` | **Send this to the printer.** Two pages, front then address side, 9.25 × 6.5 in — the 9 × 6.25 trim plus 0.125 in bleed on every edge. Fonts embedded |
| `<slug>-front.png`, `<slug>-back.png` | 300-dpi proofs (2775 × 1950) for review and for sharing with a printer that wants to see it |
| `<slug>-*-guides.png` | Same proofs with the trim line (pink) and the 0.25 in safe zone (cyan) drawn on |

The builder asserts the PDF is exactly two pages of 9.25 × 6.5 in and the
proofs are exactly 2775 × 1950, and fails loudly otherwise.

## Why this size

EDDM Retail only accepts **flats**, so the piece must exceed at least one
letter-size limit: longer than 10.5 in, *or* taller than 6.125 in, *or* thicker
than 0.25 in. At 6.25 in tall this one qualifies with a little margin; the
maximum is 15 × 12 × 0.75 in. Other common EDDM sizes if a printer pushes
back: 6.5 × 9, 6 × 11, 6.25 × 11, 8.5 × 11.

Ask for **14 pt or 16 pt cover stock** (postcards need to be rigid enough to
process as flats) and a matte or satin finish on the address side so the
indicia and simplified address stay scannable. A 9 × 6.25 card on 16 pt stock
weighs well under the 3.3 oz ceiling.

## USPS compliance checklist (EDDM Retail)

What's already in the template:

- [x] **Flat-size** piece: 9 × 6.25 in trim, rectangular, uniform.
- [x] **Indicia** in the upper right of the address side, exactly:
      `PRSRT STD / ECRWSS / U.S. POSTAGE / PAID / EDDM RETAIL`. No permit
      number is needed for EDDM Retail — this wording *is* the permit.
- [x] **Simplified address** `Local Postal Customer` on the address side, in
      plain Arial, below the indicia. (`Postal Customer` or `Residential
      Customer` are the alternatives; change `simplified_address` if your
      drop excludes businesses.)
- [x] **Address panel kept clear**: the right 3.2 in of the address side holds
      nothing but the indicia and the simplified address. Keep it that way.
- [x] **Bleed and safe zone**: 0.125 in bleed; live text ≥ 0.25 in inside trim.
- [x] **Age + responsible-gambling line** (21+, 1-800-GAMBLER), "not a
      sportsbook / we don't take wagers," and "tracked history, not a promise"
      — the ad-copy rules from `../social_style_guide.md` §5. Sports picks are
      not lottery matter under 18 U.S.C. §1302, so the piece is mailable; the
      RG line is there for the FTC/state-AG reader, not the Post Office.

What you still do at drop time:

- [ ] Pick routes at [eddm.usps.com](https://eddm.usps.com). Retail drops are
      **200–5,000 pieces per ZIP per day**, one mailer, no mailing permit.
- [ ] Bundle in stacks of **50–100**, each with an EDDM Retail **facing slip**
      (the site prints these), and take them to the Post Office that serves
      those routes with the printed order and payment (or pay online).
- [ ] Skip routes in states where the sign-up offer can't be honored — the
      `Void where prohibited` line is a backstop, not a plan.
- [ ] Order a **physical proof** or at least a printer PDF proof. Check the QR
      scans from the print, not the screen.

## Config fields (`mailer.json`)

| Field | Notes |
|---|---|
| `slug` | Output filename stem |
| `league_pill`, `kicker`, `headline_1`, `headline_2`, `body` | Front copy. Two headline lines at 54 pt — ~20 characters each before they wrap |
| `tiles` | Three `{big, label}` stat tiles. `label` may contain `<br>`. **Verify the numbers before every print run** (style guide §6): `7,000+` net units and `11` books/exchanges are the §1 figures as of July 2026 |
| `front_url`, `front_handle`, `flip_line` | The front's bottom bar |
| `offer_kicker`, `offer_headline`, `offer_sub`, `ctas` | Address-side offer and the three numbered `{n, verb, where, note}` CTAs |
| `qr_url`, `qr_caption` | The QR encodes `qr_url` (error-correction M, rendered as vector SVG). Point it at a tracked URL, e.g. `https://slamdunk.bet/?utm_source=eddm`, so the drop is measurable |
| `legal` | The footer line. Keep the age, 1-800-GAMBLER, and not-a-sportsbook sentences |
| `return_address` | Optional list of lines under the logo. EDDM Retail doesn't require one |
| `indicia`, `simplified_address` | USPS text. Don't change unless USPS rules do |

## Files

| File | What it is |
|---|---|
| `mailer.html` | The template, both sides. Print geometry is in CSS inches; `@page` sets the sheet |
| `build_mailer.py` | JSON → HTML → PDF + PNG proofs. Inlines `logo-horizontal-dark.svg` (front) and `-light.svg` (back) from `../brand_images` so the embedded Barlow Condensed applies to them, dropping each SVG's full-canvas background rect so the page color shows through |
| `qrcode.min.js` | qrcodejs 1.0.0, vendored so renders work offline. The template uses its model synchronously and draws the SVG itself |
| `../make_social_posts/fonts.css` | Barlow Condensed, base64-embedded; shared with the pick cards |
