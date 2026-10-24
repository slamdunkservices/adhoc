from __future__ import annotations

import json
import math
import random
from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps


ROOT = Path(__file__).resolve().parent
SOURCE_DIR = ROOT / "1000_plus"
REPORT_PATH = ROOT / "1000_plus_report.json"
OUT_DIR = ROOT / "social_promos_1000_plus"


PALETTE = {
    "ink": (7, 10, 13),
    "charcoal": (14, 17, 21),
    "panel": (22, 26, 32),
    "panel_2": (29, 34, 42),
    "white": (246, 248, 242),
    "muted": (165, 176, 181),
    "gold": (248, 199, 76),
    "green": (82, 236, 128),
    "cyan": (65, 202, 255),
    "red": (255, 87, 93),
}


@dataclass(frozen=True)
class Slip:
    amount: float
    path: Path
    sample: str


def font(size: int, weight: str = "regular") -> ImageFont.FreeTypeFont:
    candidates = {
        "bold": [
            "/System/Library/Fonts/SFNS.ttf",
            "/System/Library/Fonts/HelveticaNeue.ttc",
            "/System/Library/Fonts/Avenir Next.ttc",
        ],
        "regular": [
            "/System/Library/Fonts/SFNS.ttf",
            "/System/Library/Fonts/HelveticaNeue.ttc",
            "/System/Library/Fonts/Avenir.ttc",
        ],
        "mono": [
            "/System/Library/Fonts/SFNSMono.ttf",
            "/System/Library/Fonts/Menlo.ttc",
        ],
    }
    for candidate in candidates.get(weight, candidates["regular"]):
        try:
            return ImageFont.truetype(candidate, size=size)
        except OSError:
            continue
    return ImageFont.load_default()


FONT_DISPLAY = font(142, "bold")
FONT_H1 = font(94, "bold")
FONT_H2 = font(62, "bold")
FONT_H3 = font(42, "bold")
FONT_BODY = font(28)
FONT_SMALL = font(20)
FONT_TINY = font(16)
FONT_MONO = font(28, "mono")


def load_slips() -> list[Slip]:
    report = json.loads(REPORT_PATH.read_text())
    slips: list[Slip] = []
    for match in report["matches"]:
        path = SOURCE_DIR / match["file"]
        if path.exists():
            slips.append(
                Slip(
                    amount=float(match["maxAmount"]),
                    path=path,
                    sample=match.get("sample", ""),
                )
            )
    slips.sort(key=lambda item: item.amount, reverse=True)
    # The first OCR hit is a running balance, not a clean payout. Keep the promo honest.
    return [item for item in slips if item.amount < 50000]


def money(value: float) -> str:
    if value >= 10000:
        return f"${value:,.0f}"
    if value == int(value):
        return f"${int(value):,}"
    return f"${value:,.2f}"


def linear_gradient(size: tuple[int, int], top: tuple[int, int, int], bottom: tuple[int, int, int]) -> Image.Image:
    w, h = size
    img = Image.new("RGB", size, top)
    px = img.load()
    for y in range(h):
        t = y / max(1, h - 1)
        color = tuple(int(top[i] * (1 - t) + bottom[i] * t) for i in range(3))
        for x in range(w):
            px[x, y] = color
    return img


def add_texture(img: Image.Image, seed: int) -> None:
    rng = random.Random(seed)
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    w, h = img.size
    for _ in range(int(w * h / 16000)):
        x = rng.randrange(w)
        y = rng.randrange(h)
        r = rng.randrange(1, 3)
        shade = rng.randrange(20, 60)
        alpha = rng.randrange(10, 24)
        draw.ellipse((x, y, x + r, y + r), fill=(shade, shade, shade, alpha))
    for x in range(-h, w, 78):
        draw.line((x, 0, x + h, h), fill=(255, 255, 255, 10), width=2)
    img.alpha_composite(overlay)


def base_canvas(size: tuple[int, int], seed: int = 4) -> Image.Image:
    img = linear_gradient(size, (7, 10, 13), (16, 22, 27)).convert("RGBA")
    add_texture(img, seed)
    return img


def rounded_mask(size: tuple[int, int], radius: int) -> Image.Image:
    mask = Image.new("L", size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, size[0], size[1]), radius=radius, fill=255)
    return mask


def crop_cover(im: Image.Image, size: tuple[int, int], anchor: float = 0.5) -> Image.Image:
    im = ImageOps.exif_transpose(im.convert("RGB"))
    src_ratio = im.width / im.height
    dst_ratio = size[0] / size[1]
    if src_ratio > dst_ratio:
        new_h = im.height
        new_w = int(new_h * dst_ratio)
        left = int((im.width - new_w) * anchor)
        box = (left, 0, left + new_w, im.height)
    else:
        new_w = im.width
        new_h = int(new_w / dst_ratio)
        top = int((im.height - new_h) * min(max(anchor, 0), 1))
        box = (0, top, im.width, top + new_h)
    return im.crop(box).resize(size, Image.Resampling.LANCZOS)


def crop_contain(im: Image.Image, size: tuple[int, int]) -> Image.Image:
    im = ImageOps.exif_transpose(im.convert("RGB"))
    im.thumbnail(size, Image.Resampling.LANCZOS)
    return im


def fit_text(draw: ImageDraw.ImageDraw, text: str, max_width: int, start_size: int, min_size: int, weight: str = "bold") -> ImageFont.FreeTypeFont:
    for size in range(start_size, min_size - 1, -2):
        candidate = font(size, weight)
        if draw.textbbox((0, 0), text, font=candidate)[2] <= max_width:
            return candidate
    return font(min_size, weight)


def draw_text(
    draw: ImageDraw.ImageDraw,
    xy: tuple[int, int],
    text: str,
    fnt: ImageFont.ImageFont,
    fill: tuple[int, int, int] | tuple[int, int, int, int],
    anchor: str = "la",
) -> None:
    draw.text(xy, text, font=fnt, fill=fill, anchor=anchor)


def card_shadow(canvas: Image.Image, box: tuple[int, int, int, int], radius: int = 28, alpha: int = 160) -> None:
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    shadow = Image.new("RGBA", (w + 80, h + 80), (0, 0, 0, 0))
    d = ImageDraw.Draw(shadow)
    d.rounded_rectangle((40, 40, w + 40, h + 40), radius=radius, fill=(0, 0, 0, alpha))
    shadow = shadow.filter(ImageFilter.GaussianBlur(22))
    canvas.alpha_composite(shadow, (x0 - 40, y0 - 24))


def paste_slip_card(
    canvas: Image.Image,
    slip: Slip,
    box: tuple[int, int, int, int],
    radius: int = 28,
    label: str | None = None,
    cover: bool = False,
    anchor: float = 0.42,
) -> None:
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    src = Image.open(slip.path)
    if cover:
        content = crop_cover(src, (w, h), anchor=anchor)
    else:
        content = Image.new("RGB", (w, h), PALETTE["panel"])
        inner = crop_contain(src, (w - 22, h - 22))
        content.paste(inner, ((w - inner.width) // 2, (h - inner.height) // 2))
    content = content.convert("RGBA")
    card_shadow(canvas, box, radius=radius)
    mask = rounded_mask((w, h), radius)
    canvas.paste(content, (x0, y0), mask)
    stroke = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(stroke)
    d.rounded_rectangle(box, radius=radius, outline=(255, 255, 255, 52), width=2)
    d.rounded_rectangle((x0 + 3, y0 + 3, x1 - 3, y1 - 3), radius=radius - 3, outline=(248, 199, 76, 42), width=1)
    if label:
        label_w = int(draw_measure(d, label, FONT_SMALL)[0] + 34)
        badge = (x0 + 18, y0 + 18, x0 + 18 + label_w, y0 + 54)
        d.rounded_rectangle(badge, radius=16, fill=(7, 10, 13, 218), outline=(248, 199, 76, 120), width=1)
        d.text((badge[0] + 17, badge[1] + 6), label, font=FONT_SMALL, fill=PALETTE["gold"])
    canvas.alpha_composite(stroke)


def draw_measure(draw: ImageDraw.ImageDraw, text: str, fnt: ImageFont.ImageFont) -> tuple[int, int]:
    box = draw.textbbox((0, 0), text, font=fnt)
    return box[2] - box[0], box[3] - box[1]


def draw_badge(draw: ImageDraw.ImageDraw, xy: tuple[int, int], text: str, color: tuple[int, int, int]) -> None:
    x, y = xy
    tw, th = draw_measure(draw, text, FONT_SMALL)
    draw.rounded_rectangle((x, y, x + tw + 34, y + th + 18), radius=17, fill=(255, 255, 255, 24), outline=color + (130,), width=1)
    draw.text((x + 17, y + 8), text, font=FONT_SMALL, fill=color)


def draw_footer(draw: ImageDraw.ImageDraw, size: tuple[int, int]) -> None:
    w, h = size
    footer = "21+ | Bet responsibly | Promo graphic built from archived $1K+ screenshots"
    fnt = fit_text(draw, footer, w - 84, 20, 14, "regular")
    tw, th = draw_measure(draw, footer, fnt)
    draw.text(((w - tw) // 2, h - th - 24), footer, font=fnt, fill=(180, 190, 184, 210))


def draw_logo_lockup(draw: ImageDraw.ImageDraw, x: int, y: int) -> None:
    draw.rounded_rectangle((x, y, x + 56, y + 56), radius=16, fill=PALETTE["gold"])
    draw.text((x + 28, y + 28), "1K", font=font(21, "bold"), fill=PALETTE["ink"], anchor="mm")
    draw.text((x + 72, y + 8), "1000+ CLUB", font=font(24, "bold"), fill=PALETTE["white"])
    draw.text((x + 72, y + 36), "ticket highlights", font=font(17), fill=PALETTE["muted"])


def concept_club(size: tuple[int, int], slips: list[Slip], fmt: str) -> Image.Image:
    w, h = size
    img = base_canvas(size, seed=9)
    draw = ImageDraw.Draw(img)
    draw_logo_lockup(draw, 46, 42)
    badge_text = "$1K+ archive"
    if fmt != "landscape":
        draw_badge(draw, (w - 210, 52), badge_text, PALETTE["cyan"])

    if fmt == "landscape":
        draw.rounded_rectangle((w - 214, 18, w - 54, 58), radius=18, fill=(222, 247, 255, 230), outline=(65, 202, 255, 180), width=1)
        draw.text((w - 194, 29), badge_text, font=FONT_SMALL, fill=(48, 140, 172))
        headline_box = (46, 145, 510)
        hfont = fit_text(draw, "THE 1000+ CLUB", headline_box[2], 74, 54, "bold")
        draw.text((headline_box[0], headline_box[1]), "THE", font=font(36, "bold"), fill=PALETTE["green"])
        draw.text((headline_box[0], headline_box[1] + 38), "1000+", font=font(118, "bold"), fill=PALETTE["gold"])
        draw.text((headline_box[0], headline_box[1] + 150), "CLUB", font=hfont, fill=PALETTE["white"])
        draw.text((48, 402), "Ticket highlights from the $1K+ archive.", font=font(27), fill=PALETTE["muted"])
        cards = [
            (570, 76, 1140, 252),
            (530, 282, 870, 466),
            (895, 300, 1160, 504),
            (600, 510, 1110, 620),
        ]
        for i, box in enumerate(cards):
            paste_slip_card(img, slips[i + 2], box, label=money(slips[i + 2].amount), cover=False)
    elif fmt == "portrait":
        draw.text((70, 170), "THE", font=font(42, "bold"), fill=PALETTE["green"])
        draw.text((70, 212), "1000+", font=font(154, "bold"), fill=PALETTE["gold"])
        draw.text((70, 355), "CLUB", font=font(102, "bold"), fill=PALETTE["white"])
        draw.text((73, 466), "Real ticket highlights from the $1K+ archive.", font=font(31), fill=PALETTE["muted"])
        cards = [
            (86, 560, 994, 795),
            (86, 830, 515, 1075),
            (550, 830, 994, 1075),
            (118, 1108, 962, 1248),
        ]
        for i, box in enumerate(cards):
            paste_slip_card(img, slips[i + 2], box, label=money(slips[i + 2].amount), cover=False)
    else:
        draw.text((64, 166), "THE", font=font(42, "bold"), fill=PALETTE["green"])
        draw.text((64, 208), "1000+", font=font(156, "bold"), fill=PALETTE["gold"])
        draw.text((64, 350), "CLUB", font=font(110, "bold"), fill=PALETTE["white"])
        draw.text((68, 474), "Real ticket highlights from the $1K+ archive.", font=font(30), fill=PALETTE["muted"])
        cards = [
            (90, 585, 990, 760),
            (90, 805, 490, 1000),
            (528, 805, 990, 1000),
        ]
        for i, box in enumerate(cards):
            paste_slip_card(img, slips[i + 2], box, label=money(slips[i + 2].amount), cover=False)

    draw_footer(draw, size)
    return img


def concept_wall(size: tuple[int, int], slips: list[Slip], fmt: str) -> Image.Image:
    w, h = size
    img = base_canvas(size, seed=15)
    draw = ImageDraw.Draw(img)
    draw_logo_lockup(draw, 44, 38)
    headline = "RECEIPTS ON RECEIPTS"
    if fmt == "landscape":
        draw.text((52, 120), headline, font=fit_text(draw, headline, 680, 70, 50, "bold"), fill=PALETTE["white"])
        draw.text((54, 196), "A wall of $1K+ ticket screenshots, packaged for the feed.", font=font(26), fill=PALETTE["muted"])
        positions = [
            (56, 252, 345, 426),
            (375, 258, 670, 426),
            (700, 252, 1135, 426),
            (80, 458, 435, 606),
            (465, 458, 780, 606),
            (810, 458, 1135, 606),
        ]
        source_offset = 6
    elif fmt == "portrait":
        draw.text((62, 146), "RECEIPTS", font=font(95, "bold"), fill=PALETTE["white"])
        draw.text((62, 240), "ON RECEIPTS", font=font(88, "bold"), fill=PALETTE["gold"])
        draw.text((66, 344), "A wall of archived $1K+ ticket screenshots.", font=font(31), fill=PALETTE["muted"])
        positions = [
            (70, 430, 1010, 650),
            (70, 690, 510, 890),
            (548, 690, 1010, 890),
            (70, 928, 1010, 1128),
            (70, 1165, 510, 1310),
            (548, 1165, 1010, 1310),
        ]
        source_offset = 8
    else:
        draw.text((56, 142), "RECEIPTS", font=font(96, "bold"), fill=PALETTE["white"])
        draw.text((56, 232), "ON RECEIPTS", font=font(88, "bold"), fill=PALETTE["gold"])
        draw.text((60, 334), "A wall of archived $1K+ ticket screenshots.", font=font(29), fill=PALETTE["muted"])
        positions = [
            (72, 430, 1008, 610),
            (72, 648, 508, 842),
            (548, 648, 1008, 842),
            (72, 880, 1008, 1020),
        ]
        source_offset = 8

    for i, box in enumerate(positions):
        slip = slips[source_offset + i]
        paste_slip_card(img, slip, box, label=money(slip.amount), cover=False, radius=24)
    draw_footer(draw, size)
    return img


def concept_spotlight(size: tuple[int, int], slips: list[Slip], fmt: str) -> Image.Image:
    w, h = size
    img = base_canvas(size, seed=21)
    draw = ImageDraw.Draw(img)
    featured = slips[4]
    secondary = [slips[5], slips[6], slips[7]]

    if fmt == "landscape":
        draw_logo_lockup(draw, 46, 42)
        draw.text((56, 132), "BIG TICKET", font=font(76, "bold"), fill=PALETTE["white"])
        draw.text((56, 205), "BOARD", font=font(82, "bold"), fill=PALETTE["gold"])
        draw.text((60, 306), "Clean promo frame for the biggest receipt.", font=font(25), fill=PALETTE["muted"])
        draw.rounded_rectangle((58, 375, 420, 468), radius=18, fill=(255, 255, 255, 22), outline=(248, 199, 76, 80), width=1)
        draw.text((82, 394), money(featured.amount), font=font(44, "bold"), fill=PALETTE["green"])
        draw.text((84, 438), "featured payout", font=font(22), fill=PALETTE["muted"])
        paste_slip_card(img, featured, (520, 62, 1132, 372), label="FEATURED", cover=False, radius=28)
        x = 530
        for slip in secondary:
            paste_slip_card(img, slip, (x, 416, x + 185, 610), label=money(slip.amount), cover=True, radius=24)
            x += 205
    elif fmt == "portrait":
        draw_logo_lockup(draw, 62, 46)
        draw.text((70, 160), "BIG TICKET", font=font(104, "bold"), fill=PALETTE["white"])
        draw.text((70, 266), "BOARD", font=font(112, "bold"), fill=PALETTE["gold"])
        draw.text((74, 397), "A clean promo frame for the strongest receipt in the batch.", font=font(30), fill=PALETTE["muted"])
        draw.rounded_rectangle((74, 465, 475, 572), radius=20, fill=(255, 255, 255, 22), outline=(82, 236, 128, 90), width=1)
        draw.text((100, 486), money(featured.amount), font=font(50, "bold"), fill=PALETTE["green"])
        draw.text((103, 536), "featured payout", font=font(23), fill=PALETTE["muted"])
        paste_slip_card(img, featured, (70, 625, 1010, 930), label="FEATURED", cover=False, radius=30)
        x = 82
        for slip in secondary:
            paste_slip_card(img, slip, (x, 980, x + 282, 1238), label=money(slip.amount), cover=True, radius=24)
            x += 318
    else:
        draw_logo_lockup(draw, 58, 42)
        draw.text((64, 150), "BIG TICKET", font=font(96, "bold"), fill=PALETTE["white"])
        draw.text((64, 244), "BOARD", font=font(104, "bold"), fill=PALETTE["gold"])
        draw.rounded_rectangle((66, 382, 465, 490), radius=20, fill=(255, 255, 255, 22), outline=(82, 236, 128, 90), width=1)
        draw.text((94, 403), money(featured.amount), font=font(50, "bold"), fill=PALETTE["green"])
        draw.text((98, 453), "featured payout", font=font(23), fill=PALETTE["muted"])
        paste_slip_card(img, featured, (82, 548, 998, 775), label="FEATURED", cover=False, radius=30)
        x = 88
        for slip in secondary:
            paste_slip_card(img, slip, (x, 820, x + 278, 1000), label=money(slip.amount), cover=True, radius=24)
            x += 316

    draw_footer(draw, size)
    return img


def save_all() -> None:
    OUT_DIR.mkdir(exist_ok=True)
    slips = load_slips()
    formats = {
        "square": (1080, 1080),
        "landscape": (1200, 675),
        "portrait": (1080, 1350),
    }
    concepts = {
        "1000-club": concept_club,
        "receipt-wall": concept_wall,
        "big-ticket-board": concept_spotlight,
    }
    manifest: dict[str, object] = {
        "source_folder": str(SOURCE_DIR),
        "source_count": len(slips),
        "outputs": [],
    }
    for concept_name, builder in concepts.items():
        for fmt, size in formats.items():
            image = builder(size, slips, fmt)
            out_path = OUT_DIR / f"{concept_name}-{fmt}.png"
            image.save(out_path, optimize=True)
            manifest["outputs"].append(
                {
                    "file": str(out_path),
                    "size": size,
                    "concept": concept_name,
                    "format": fmt,
                }
            )
    (OUT_DIR / "manifest.json").write_text(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    save_all()
