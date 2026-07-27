from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Screening:
    id: int
    movie_id: int
    screening_date: str
    start_time: str
    screen_number: int
    screening_type: str
    base_price: float
    rows: int
    seats_per_row: int
    status: str
    available_seats: int = 0
    total_seats: int = 0
    movie_title: str = ""

    @property
    def time_label(self) -> str:
        hour, minute = map(int, self.start_time.split(":"))
        suffix = "AM" if hour < 12 else "PM"
        display_hour = hour % 12 or 12
        return f"{display_hour}:{minute:02d} {suffix}"

    @property
    def screen_label(self) -> str:
        return f"Screen {self.screen_number}"

    @classmethod
    def from_row(cls, row) -> "Screening":
        keys = row.keys()
        return cls(
            id=row["id"],
            movie_id=row["movie_id"],
            screening_date=row["screening_date"],
            start_time=row["start_time"],
            screen_number=row["screen_number"],
            screening_type=row["screening_type"],
            base_price=float(row["base_price"]),
            rows=row["rows"],
            seats_per_row=row["seats_per_row"],
            status=row["status"],
            available_seats=int(row["available_seats"]) if "available_seats" in keys else 0,
            total_seats=int(row["total_seats"]) if "total_seats" in keys else 0,
            movie_title=row["movie_title"] if "movie_title" in keys else "",
        )
