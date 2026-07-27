from __future__ import annotations

from pathlib import Path

from models.booking import BookingResult

RECEIPT_DIR = Path(__file__).resolve().parent.parent / "receipts"


class ReceiptService:
    def format_text(self, result: BookingResult) -> str:
        lines = [
            "STARSCREEN CINEMAS",
            "================================",
            f"Receipt: {result.receipt_number}",
            f"Date:    {result.created_at}",
            f"Staff:   {result.staff_name}",
            "--------------------------------",
            f"Movie:   {result.movie_title}",
            f"Date:    {result.screening_date}",
            f"Time:    {result.start_time}",
            f"Screen:  {result.screen_number}",
            f"Seats:   {', '.join(result.seat_labels)}",
            f"Customer:{result.customer_name} ({result.tier})",
            "--------------------------------",
            f"Subtotal:           ${result.price.subtotal:,.2f}",
            f"Discount ({int(result.price.discount_rate*100)}%):   -${result.price.discount_amount:,.2f}",
            f"GST (15%):          ${result.price.gst_amount:,.2f}",
            f"TOTAL:              ${result.price.total:,.2f}",
            "--------------------------------",
            f"Payment: {result.payment_method}",
        ]
        if result.payment_reference:
            lines.append(f"Reference: {result.payment_reference}")
        if result.extras.get("tendered") is not None:
            lines.append(f"Tendered: ${result.extras['tendered']:,.2f}")
            lines.append(f"Change:   ${result.extras['change_due']:,.2f}")
        lines.extend(
            [
                f"Points earned: {int(result.price.points_earned)}",
                f"Points balance:{int(result.points_balance)}",
                "================================",
                "Thank you for choosing StarScreen.",
            ]
        )
        return "\n".join(lines)

    def save(self, result: BookingResult) -> Path:
        RECEIPT_DIR.mkdir(parents=True, exist_ok=True)
        path = RECEIPT_DIR / f"{result.receipt_number}.txt"
        path.write_text(self.format_text(result), encoding="utf-8")
        return path
