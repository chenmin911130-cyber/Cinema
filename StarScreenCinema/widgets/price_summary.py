from __future__ import annotations

import tkinter as tk

import theme as T
from models.booking import PriceBreakdown


class PriceSummary(tk.Frame):
    def __init__(self, master, **kwargs):
        super().__init__(master, bg=T.PANEL_ALT, **kwargs)
        self.rows: dict[str, tk.Label] = {}
        self._build()

    def _build(self):
        tk.Label(
            self, text="Price breakdown", fg=T.TEXT, bg=T.PANEL_ALT, font=T.FONT_H3
        ).pack(anchor="w", padx=14, pady=(14, 8))
        for key, label in (
            ("subtotal", "Ticket subtotal"),
            ("discount", "Membership discount"),
            ("gst", "GST (15%)"),
        ):
            row = tk.Frame(self, bg=T.PANEL_ALT)
            row.pack(fill="x", padx=14, pady=3)
            tk.Label(row, text=label, fg=T.TEXT_SECONDARY, bg=T.PANEL_ALT, font=T.FONT_BODY).pack(
                side="left"
            )
            value = tk.Label(row, text="$0.00", fg=T.TEXT, bg=T.PANEL_ALT, font=T.FONT_BODY)
            value.pack(side="right")
            self.rows[key] = value

        tk.Frame(self, bg=T.BORDER, height=1).pack(fill="x", padx=14, pady=8)
        total_row = tk.Frame(self, bg=T.PANEL_ALT)
        total_row.pack(fill="x", padx=14, pady=(0, 14))
        tk.Label(total_row, text="Total", fg=T.GOLD, bg=T.PANEL_ALT, font=T.FONT_H2).pack(
            side="left"
        )
        self.rows["total"] = tk.Label(
            total_row, text="$0.00", fg=T.GOLD, bg=T.PANEL_ALT, font=T.FONT_GOLD_TOTAL
        )
        self.rows["total"].pack(side="right")

        self.note = tk.Label(
            self,
            text="Discount is calculated automatically from membership tier.",
            fg=T.TEXT_MUTED,
            bg=T.PANEL_ALT,
            font=T.FONT_SMALL,
            wraplength=240,
            justify="left",
        )
        self.note.pack(anchor="w", padx=14, pady=(0, 14))

    def update_price(self, price: PriceBreakdown | None, seat_count: int = 0, unit_price: float = 0.0):
        if price is None:
            self.rows["subtotal"].configure(text="$0.00")
            self.rows["discount"].configure(text="$0.00", fg=T.TEXT)
            self.rows["gst"].configure(text="$0.00")
            self.rows["total"].configure(text="$0.00")
            return
        seat_text = f"{seat_count} × ${unit_price:.2f}" if seat_count else ""
        self.rows["subtotal"].configure(
            text=f"${price.subtotal:,.2f}" + (f"  ({seat_text})" if seat_text else "")
        )
        self.rows["discount"].configure(
            text=f"-${price.discount_amount:,.2f} ({int(price.discount_rate*100)}%)",
            fg=T.GREEN if price.discount_amount else T.TEXT,
        )
        self.rows["gst"].configure(text=f"${price.gst_amount:,.2f}")
        self.rows["total"].configure(text=f"${price.total:,.2f}")
