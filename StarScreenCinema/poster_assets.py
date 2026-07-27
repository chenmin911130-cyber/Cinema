"""Resolve real movie poster images (2:3 framed) for StarScreen."""

from __future__ import annotations

import re
from pathlib import Path
from urllib.request import Request, urlopen

from PIL import Image

ROOT = Path(__file__).resolve().parent
POSTER_DIR = ROOT / "static" / "posters"

# Real films with Wikipedia fair-use poster sources (educational use).
REAL_MOVIES = [
    {
        "title": "Dune: Part Two",
        "rating": "PG-13",
        "duration_mins": 166,
        "genres": "Adventure,Drama,Thriller",
        "synopsis": "Paul Atreides unites with the Fremen to seek revenge against those who destroyed his family, while facing a prophecy that could decide the fate of the known universe.",
        "year": 2024,
        "poster_color": "#C45C26",
        "poster_url": "https://upload.wikimedia.org/wikipedia/en/5/52/Dune_Part_Two_poster.jpeg",
    },
    {
        "title": "Oppenheimer",
        "rating": "R",
        "duration_mins": 180,
        "genres": "Drama,Thriller",
        "synopsis": "The story of American scientist J. Robert Oppenheimer and his role in the development of the atomic bomb.",
        "year": 2023,
        "poster_color": "#1A1A1A",
        "poster_url": "https://upload.wikimedia.org/wikipedia/en/4/4a/Oppenheimer_%28film%29.jpg",
    },
    {
        "title": "Spider-Man: Across the Spider-Verse",
        "rating": "PG",
        "duration_mins": 140,
        "genres": "Action,Kids,Adventure",
        "synopsis": "Miles Morales catapults across the Multiverse, where he encounters a team of Spider-People charged with protecting its very existence.",
        "year": 2023,
        "poster_color": "#2A1040",
        "poster_url": "https://upload.wikimedia.org/wikipedia/en/b/b4/Spider-Man-_Across_the_Spider-Verse_poster.jpg",
    },
    {
        "title": "Barbie",
        "rating": "PG-13",
        "duration_mins": 114,
        "genres": "Comedy,Romance",
        "synopsis": "Barbie and Ken are having the time of their lives in the colorful and seemingly perfect world of Barbie Land — until they get a chance to go to the real world.",
        "year": 2023,
        "poster_color": "#E85A8C",
        "poster_url": "https://upload.wikimedia.org/wikipedia/en/0/0b/Barbie_2023_poster.jpg",
    },
    {
        "title": "The Batman",
        "rating": "PG-13",
        "duration_mins": 176,
        "genres": "Action,Thriller",
        "synopsis": "When a sadistic serial killer begins murdering key political figures in Gotham, Batman is forced to investigate the city's hidden corruption.",
        "year": 2022,
        "poster_color": "#101820",
        "poster_url": "https://upload.wikimedia.org/wikipedia/en/f/ff/The_Batman_%28film%29_poster.jpg",
    },
    {
        "title": "Top Gun: Maverick",
        "rating": "PG-13",
        "duration_mins": 130,
        "genres": "Action,Drama",
        "synopsis": "After thirty years, Maverick is still pushing the envelope as a top naval aviator, training a new generation for a dangerous mission.",
        "year": 2022,
        "poster_color": "#1B3A5A",
        "poster_url": "https://upload.wikimedia.org/wikipedia/en/1/13/Top_Gun_Maverick_Poster.jpg",
    },
    {
        "title": "Everything Everywhere All at Once",
        "rating": "R",
        "duration_mins": 139,
        "genres": "Action,Comedy,Drama",
        "synopsis": "An aging Chinese immigrant is swept up in an insane adventure, where she alone can save the multiverse by exploring other lives she could have lived.",
        "year": 2022,
        "poster_color": "#F0C14A",
        "poster_url": "https://upload.wikimedia.org/wikipedia/en/1/1e/Everything_Everywhere_All_at_Once.jpg",
    },
    {
        "title": "Avatar: The Way of Water",
        "rating": "PG-13",
        "duration_mins": 192,
        "genres": "Adventure,Action,Drama",
        "synopsis": "Jake Sully lives with his newfound family formed on Pandora. When a familiar threat returns, Jake must work with Neytiri and the army of the Na'vi.",
        "year": 2022,
        "poster_color": "#0B4A6A",
        "poster_url": "https://upload.wikimedia.org/wikipedia/en/5/54/Avatar_The_Way_of_Water_poster.jpg",
    },
    {
        "title": "Guardians of the Galaxy Vol. 3",
        "rating": "PG-13",
        "duration_mins": 150,
        "genres": "Action,Adventure,Comedy",
        "synopsis": "Still reeling from the loss of Gamora, Peter Quill rallies his team to defend the universe and protect one of their own.",
        "year": 2023,
        "poster_color": "#3A1B2E",
        "poster_url": "https://upload.wikimedia.org/wikipedia/en/7/74/Guardians_of_the_Galaxy_Vol._3_poster.jpg",
    },
    {
        "title": "Wicked",
        "rating": "PG",
        "duration_mins": 160,
        "genres": "Drama,Romance,Kids",
        "synopsis": "The untold story of the witches of Oz, focusing on the unlikely friendship between Elphaba and Glinda at Shiz University.",
        "year": 2024,
        "poster_color": "#2E4A2A",
        "poster_url": "https://upload.wikimedia.org/wikipedia/en/3/3c/Wicked_%282024_film%29_poster.png",
    },
]


def slugify(title: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")


def poster_filename(title: str) -> str:
    return f"{slugify(title)}.jpg"


def poster_path(title: str) -> Path:
    return POSTER_DIR / poster_filename(title)


def _center_crop_to_poster(img: Image.Image, size: tuple[int, int] = (400, 600)) -> Image.Image:
    """Crop to 2:3 and resize so posters fill the frame without distortion."""
    img = img.convert("RGB")
    target_w, target_h = size
    target_ratio = target_w / target_h
    w, h = img.size
    if w / h > target_ratio:
        new_w = int(h * target_ratio)
        left = (w - new_w) // 2
        img = img.crop((left, 0, left + new_w, h))
    else:
        new_h = int(w / target_ratio)
        top = (h - new_h) // 2
        img = img.crop((0, top, w, top + new_h))
    return img.resize(size, Image.Resampling.LANCZOS)


def _download(url: str, dest: Path) -> bool:
    try:
        req = Request(url, headers={"User-Agent": "StarScreenCinema/1.0 (educational assignment)"})
        with urlopen(req, timeout=30) as resp:
            dest.write_bytes(resp.read())
        return dest.exists() and dest.stat().st_size > 1000
    except Exception:
        return False


def generate_poster(title: str, rating: str = "", genres: str = "", year: int | None = None) -> str:
    """Compatibility helper used by catalogue saves; creates a 2:3 poster file."""
    return ensure_poster_file(title)


def ensure_poster_file(title: str, poster_url: str | None = None) -> str:
    POSTER_DIR.mkdir(parents=True, exist_ok=True)
    path = poster_path(title)
    if path.exists() and path.stat().st_size > 1000:
        return path.name

    # Prefer packaged URL mapping.
    if poster_url is None:
        for movie in REAL_MOVIES:
            if movie["title"] == title:
                poster_url = movie["poster_url"]
                break

    tmp = path.with_suffix(".src")
    if poster_url and _download(poster_url, tmp):
        try:
            img = Image.open(tmp)
            _center_crop_to_poster(img).save(path, "JPEG", quality=88, optimize=True)
            tmp.unlink(missing_ok=True)
            return path.name
        except Exception:
            tmp.unlink(missing_ok=True)

    # Fallback solid poster if download fails.
    img = Image.new("RGB", (400, 600), "#0E2132")
    img.save(path, "JPEG", quality=85)
    return path.name


def ensure_all_posters(movies: list[tuple[str, str, str, int]] | None = None) -> dict[str, str]:
    mapping: dict[str, str] = {}
    url_by_title = {m["title"]: m["poster_url"] for m in REAL_MOVIES}
    titles = [m[0] for m in movies] if movies else [m["title"] for m in REAL_MOVIES]
    for title in titles:
        mapping[title] = ensure_poster_file(title, url_by_title.get(title))
    return mapping


if __name__ == "__main__":
    created = ensure_all_posters()
    print(f"Ensured {len(created)} posters in {POSTER_DIR}")
    for title, name in created.items():
        print(f"  {title} -> {name}")
