"""Generate and resolve cinematic poster images for movies."""

from __future__ import annotations

import re
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
POSTER_DIR = ROOT / "static" / "posters"

# title -> (top_color, bottom_color, accent, motif)
POSTER_STYLES = {
    "The Last Horizon": ("#0B1D3A", "#C45C26", "#E8B94C", "horizon"),
    "Shadow Protocol": ("#1A0B18", "#5A1F3A", "#C24A57", "grid"),
    "Heartstrings": ("#3A1028", "#8B3A5A", "#F2B6C6", "heart"),
    "Wild Territory": ("#12301A", "#3F7A3A", "#B7E38A", "trees"),
    "The Midnight Curse": ("#140B24", "#3A1B58", "#A88BFF", "moon"),
    "Timebound": ("#0E2138", "#245C8A", "#7EC8FF", "clock"),
    "Neon City": ("#12081F", "#6B1F7A", "#FF4FD8", "neon"),
    "Love in Paris": ("#3A1828", "#A04A5A", "#F0C4A8", "city"),
    "Eclipse": ("#0A0A12", "#2A2A40", "#E8B94C", "eclipse"),
    "Kingdom of Stars": ("#0B1830", "#234A7A", "#F5E6A8", "stars"),
}


def slugify(title: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    return f"{slug}.png"


def poster_filename(title: str) -> str:
    return slugify(title)


def poster_path(title: str) -> Path:
    return POSTER_DIR / poster_filename(title)


def _font(size: int) -> ImageFont.ImageFont:
    for name in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf",
    ):
        path = Path(name)
        if path.exists():
            return ImageFont.truetype(str(path), size=size)
    return ImageFont.load_default()


def _hex_to_rgb(value: str) -> tuple[int, int, int]:
    value = value.lstrip("#")
    return tuple(int(value[i : i + 2], 16) for i in (0, 2, 4))  # type: ignore[return-value]


def _gradient(draw: ImageDraw.ImageDraw, size: tuple[int, int], top: str, bottom: str) -> None:
    width, height = size
    r1, g1, b1 = _hex_to_rgb(top)
    r2, g2, b2 = _hex_to_rgb(bottom)
    for y in range(height):
        t = y / max(height - 1, 1)
        color = (
            int(r1 + (r2 - r1) * t),
            int(g1 + (g2 - g1) * t),
            int(b1 + (b2 - b1) * t),
        )
        draw.line([(0, y), (width, y)], fill=color)


def _draw_motif(draw: ImageDraw.ImageDraw, size: tuple[int, int], accent: str, motif: str) -> None:
    width, height = size
    color = _hex_to_rgb(accent)
    if motif == "horizon":
        draw.ellipse([40, height // 2, width - 40, height + 80], outline=color, width=4)
        draw.rectangle([0, height // 2 + 40, width, height // 2 + 48], fill=color)
    elif motif == "grid":
        for x in range(30, width, 36):
            draw.line([(x, 80), (x, height - 120)], fill=color, width=1)
        for y in range(100, height - 100, 36):
            draw.line([(20, y), (width - 20, y)], fill=color, width=1)
    elif motif == "heart":
        cx, cy = width // 2, height // 2 - 20
        draw.ellipse([cx - 55, cy - 40, cx - 5, cy + 10], outline=color, width=4)
        draw.ellipse([cx + 5, cy - 40, cx + 55, cy + 10], outline=color, width=4)
        draw.polygon([(cx - 58, cy), (cx + 58, cy), (cx, cy + 70)], outline=color)
    elif motif == "trees":
        for x, h in ((70, 120), (130, 160), (200, 140), (270, 170)):
            draw.polygon([(x, height // 2 + 40), (x - 28, height // 2 + h), (x + 28, height // 2 + h)], fill=color)
    elif motif == "moon":
        draw.ellipse([width // 2 - 50, 140, width // 2 + 50, 240], outline=color, width=5)
        draw.ellipse([width // 2 - 20, 150, width // 2 + 70, 240], fill=_hex_to_rgb("#140B24"))
    elif motif == "clock":
        cx, cy, r = width // 2, height // 2 - 10, 70
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=color, width=4)
        draw.line([(cx, cy), (cx, cy - 45)], fill=color, width=4)
        draw.line([(cx, cy), (cx + 35, cy + 10)], fill=color, width=4)
    elif motif == "neon":
        for i, y in enumerate(range(150, 360, 28)):
            draw.rectangle([40 + i * 4, y, width - 40 - i * 4, y + 10], outline=color, width=2)
    elif motif == "city":
        base = height // 2 + 30
        for x, h in ((50, 90), (90, 140), (130, 110), (170, 160), (220, 100), (260, 130)):
            draw.rectangle([x, base - h, x + 28, base], fill=color)
    elif motif == "eclipse":
        draw.ellipse([width // 2 - 60, 150, width // 2 + 60, 270], fill=color)
        draw.ellipse([width // 2 - 35, 150, width // 2 + 85, 270], fill=_hex_to_rgb("#0A0A12"))
    else:  # stars
        points = [(60, 140), (120, 180), (200, 130), (260, 200), (90, 240), (180, 260), (240, 160)]
        for x, y in points:
            draw.polygon(
                [(x, y - 10), (x + 3, y - 3), (x + 10, y - 3), (x + 4, y + 2),
                 (x + 6, y + 10), (x, y + 5), (x - 6, y + 10), (x - 4, y + 2),
                 (x - 10, y - 3), (x - 3, y - 3)],
                fill=color,
            )


def generate_poster(title: str, rating: str = "PG-13", genres: str = "", year: int = 2025) -> Path:
    POSTER_DIR.mkdir(parents=True, exist_ok=True)
    path = poster_path(title)
    style = POSTER_STYLES.get(title, ("#0E2132", "#1F3A4F", "#E8B94C", "stars"))
    top, bottom, accent, motif = style

    width, height = 400, 600
    image = Image.new("RGB", (width, height), top)
    draw = ImageDraw.Draw(image)
    _gradient(draw, (width, height), top, bottom)
    _draw_motif(draw, (width, height), accent, motif)

    # Frame
    draw.rectangle([12, 12, width - 13, height - 13], outline=_hex_to_rgb(accent), width=3)
    draw.rectangle([0, height - 150, width, height], fill=(6, 20, 33))

    title_font = _font(34)
    meta_font = _font(18)
    brand_font = _font(14)

    # Wrap title
    words = title.split()
    lines: list[str] = []
    current = ""
    for word in words:
        trial = f"{current} {word}".strip()
        if draw.textlength(trial, font=title_font) <= width - 40:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)

    y = height - 130
    for line in lines[:3]:
        draw.text((24, y), line, fill=_hex_to_rgb("#F5F7FA"), font=title_font)
        y += 36

    meta = f"{rating}  ·  {year}"
    if genres:
        meta = f"{meta}  ·  {genres.split(',')[0]}"
    draw.text((24, height - 36), meta, fill=_hex_to_rgb(accent), font=meta_font)
    draw.text((24, 22), "STARSCREEN", fill=_hex_to_rgb(accent), font=brand_font)

    image.save(path, format="PNG", optimize=True)
    return path


def ensure_all_posters(movies: list[tuple[str, str, str, int]] | None = None) -> dict[str, str]:
    """Ensure poster files exist. movies: list of (title, rating, genres, year)."""
    POSTER_DIR.mkdir(parents=True, exist_ok=True)
    mapping: dict[str, str] = {}
    defaults = [
        (title, "PG-13", "", 2025) for title in POSTER_STYLES
    ]
    for title, rating, genres, year in movies or defaults:
        path = generate_poster(title, rating=rating, genres=genres, year=year)
        mapping[title] = path.name
    return mapping


if __name__ == "__main__":
    created = ensure_all_posters()
    print(f"Generated {len(created)} posters in {POSTER_DIR}")
    for title, name in created.items():
        print(f"  {title} -> {name}")
