from __future__ import annotations

from dataclasses import dataclass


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

    @classmethod
    def from_row(cls, row) -> "Movie":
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
        )
