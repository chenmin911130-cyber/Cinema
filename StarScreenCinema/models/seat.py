from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Seat:
    id: int
    screening_id: int
    row_label: str
    seat_number: int
    seat_type: str
    status: str

    @property
    def label(self) -> str:
        return f"{self.row_label}{self.seat_number}"

    @property
    def is_available(self) -> bool:
        return self.status == "available"

    @property
    def is_wheelchair(self) -> bool:
        return self.seat_type == "wheelchair"

    @classmethod
    def from_row(cls, row) -> "Seat":
        return cls(
            id=row["id"],
            screening_id=row["screening_id"],
            row_label=row["row_label"],
            seat_number=row["seat_number"],
            seat_type=row["seat_type"],
            status=row["status"],
        )
