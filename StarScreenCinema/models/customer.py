from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Customer:
    id: int
    member_code: str
    first_name: str
    last_name: str
    email: str
    phone: str
    date_of_birth: str | None
    address: str | None
    tier: str
    points: float
    joined_at: str

    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}"

    @property
    def initials(self) -> str:
        return f"{self.first_name[:1]}{self.last_name[:1]}".upper()

    @classmethod
    def from_row(cls, row) -> "Customer":
        return cls(
            id=row["id"],
            member_code=row["member_code"],
            first_name=row["first_name"],
            last_name=row["last_name"],
            email=row["email"],
            phone=row["phone"],
            date_of_birth=row["date_of_birth"],
            address=row["address"],
            tier=row["tier"],
            points=float(row["points"]),
            joined_at=row["joined_at"],
        )
