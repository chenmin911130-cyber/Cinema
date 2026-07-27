from __future__ import annotations

from dataclasses import dataclass

TIERS = ("Guest", "Regular Member", "Silver Member", "Gold Member")

TIER_RULES = {
    "Guest": {
        "discount": 0.0,
        "points_rate": 0.0,
        "upgrade_at": None,
        "upgrade_to": "Regular Member",
        "benefit": "Register to become a Regular Member",
    },
    "Regular Member": {
        "discount": 0.10,
        "points_rate": 1.0,
        "upgrade_at": 500,
        "upgrade_to": "Silver Member",
        "benefit": "Standard member benefits",
    },
    "Silver Member": {
        "discount": 0.20,
        "points_rate": 1.5,
        "upgrade_at": 1000,
        "upgrade_to": "Gold Member",
        "benefit": "Priority support",
    },
    "Gold Member": {
        "discount": 0.30,
        "points_rate": 2.0,
        "upgrade_at": None,
        "upgrade_to": None,
        "benefit": "Premium screening priority",
    },
}


@dataclass
class MembershipEvent:
    id: int
    customer_id: int
    event_type: str
    detail: str
    points_delta: float
    created_at: str

    @classmethod
    def from_row(cls, row) -> "MembershipEvent":
        return cls(
            id=row["id"],
            customer_id=row["customer_id"],
            event_type=row["event_type"],
            detail=row["detail"],
            points_delta=float(row["points_delta"]),
            created_at=row["created_at"],
        )
