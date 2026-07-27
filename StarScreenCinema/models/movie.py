from __future__ import annotations

from dataclasses import dataclass

from poster_assets import poster_filename


@dataclass
class Movie:
    id: int
    title: str
    rating: str
    duration_mins: int
    genres: str
    synopsis: str
    year: int
    poster_color: str
    status: str
    poster_image: str = ""

    @property
    def genre_list(self) -> list[str]:
        return [g.strip() for g in self.genres.split(",") if g.strip()]

    @property
    def duration_label(self) -> str:
        hours, mins = divmod(self.duration_mins, 60)
        if hours and mins:
            return f"{hours}h {mins:02d}m"
        if hours:
            return f"{hours}h"
        return f"{mins}m"

    @property
    def poster_file(self) -> str:
        return self.poster_image or poster_filename(self.title)

    @classmethod
    def from_row(cls, row) -> "Movie":
        keys = row.keys()
        return cls(
            id=row["id"],
            title=row["title"],
            rating=row["rating"],
            duration_mins=row["duration_mins"],
            genres=row["genres"],
            synopsis=row["synopsis"],
            year=row["year"],
            poster_color=row["poster_color"],
            status=row["status"],
            poster_image=row["poster_image"] if "poster_image" in keys else "",
        )
