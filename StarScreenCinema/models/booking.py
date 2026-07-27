from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class PriceBreakdown:
    subtotal: float
    discount_rate: float
    discount_amount: float
    gst_amount: float
    total: float
    points_earned: float
    tier: str

    @property
    def after_discount(self) -> float:
        return round(self.subtotal - self.discount_amount, 2)


@dataclass
class BookingResult:
    booking_id: int
    receipt_number: str
    price: PriceBreakdown
    seat_labels: list[str]
    payment_method: str
    payment_reference: str | None
    points_balance: float
    customer_name: str
    tier: str
    staff_name: str
    created_at: str
    movie_title: str
    screening_date: str
    start_time: str
    screen_number: int
    extras: dict = field(default_factory=dict)
