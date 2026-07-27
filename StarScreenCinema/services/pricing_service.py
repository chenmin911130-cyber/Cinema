from __future__ import annotations

from models.booking import PriceBreakdown
from models.membership import TIER_RULES

GST_RATE = 0.15


class PricingService:
    def calculate(
        self,
        unit_price: float,
        seat_count: int,
        tier: str | None,
    ) -> PriceBreakdown:
        tier_name = tier or "Guest"
        rules = TIER_RULES.get(tier_name, TIER_RULES["Guest"])
        subtotal = round(unit_price * seat_count, 2)
        discount_rate = float(rules["discount"])
        discount_amount = round(subtotal * discount_rate, 2)
        after_discount = round(subtotal - discount_amount, 2)
        gst_amount = round(after_discount * GST_RATE, 2)
        total = round(after_discount + gst_amount, 2)
        points_earned = round(total * float(rules["points_rate"]))
        return PriceBreakdown(
            subtotal=subtotal,
            discount_rate=discount_rate,
            discount_amount=discount_amount,
            gst_amount=gst_amount,
            total=total,
            points_earned=float(points_earned),
            tier=tier_name,
        )
