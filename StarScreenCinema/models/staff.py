from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Staff:
    id: int
    username: str
    display_name: str
    role: str

    @property
    def is_manager(self) -> bool:
        return self.role == "manager"

    @classmethod
    def from_row(cls, row) -> "Staff":
        return cls(
            id=row["id"],
            username=row["username"],
            display_name=row["display_name"],
            role=row["role"],
        )
