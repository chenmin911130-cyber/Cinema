from __future__ import annotations

import tkinter as tk
from pathlib import Path
from tkinter import filedialog

import theme as T
from services.receipt_service import ReceiptService
from views.base_view import BaseView
from widgets.themed_button import ThemedButton


class ReceiptView(BaseView):
    title = "Receipt"

    def __init__(self, master, app, **kwargs):
        super().__init__(master, app, **kwargs)
        self.receipts = ReceiptService()
        self._build()

    def _build(self):
        left = tk.Frame(self, bg=T.BG_DEEP)
        left.pack(side="left", fill="both", expand=True, padx=(16, 8), pady=16)
        self.left = left

        right = tk.Frame(self, bg=T.PANEL, width=420)
        right.pack(side="right", fill="y", padx=(8, 16), pady=16)
        right.pack_propagate(False)
        self.right = right

        actions = tk.Frame(self, bg=T.BG_DEEP)
        # pack actions inside left bottom later in on_show

    def on_show(self):
        for child in self.left.winfo_children():
            child.destroy()
        for child in self.right.winfo_children():
            child.destroy()
        result = self.app.last_booking
        if result is None:
            tk.Label(self.left, text="No receipt available.", fg=T.TEXT_MUTED, bg=T.BG_DEEP).pack(pady=40)
            return

        tk.Label(self.left, text="✓", fg=T.GREEN, bg=T.BG_DEEP, font=(T.FONT_FAMILY, 40, "bold")).pack(anchor="w")
        tk.Label(self.left, text="Booking confirmed!", fg=T.TEXT, bg=T.BG_DEEP, font=T.FONT_TITLE).pack(anchor="w")
        tk.Label(
            self.left,
            text="Your seats are all set. Enjoy the movie!",
            fg=T.TEXT_SECONDARY,
            bg=T.BG_DEEP,
            font=T.FONT_BODY,
        ).pack(anchor="w", pady=(4, 16))

        details = tk.Frame(self.left, bg=T.PANEL, highlightbackground=T.BORDER, highlightthickness=1)
        details.pack(fill="x", pady=8)
        for label, value in (
            ("Movie", result.movie_title),
            ("Date", result.screening_date),
            ("Time", result.start_time),
            ("Screen", f"Screen {result.screen_number}"),
            ("Seats", ", ".join(result.seat_labels)),
            ("Customer", f"{result.customer_name} / {result.tier}"),
        ):
            row = tk.Frame(details, bg=T.PANEL)
            row.pack(fill="x", padx=14, pady=5)
            tk.Label(row, text=label, fg=T.TEXT_MUTED, bg=T.PANEL, font=T.FONT_SMALL, width=10, anchor="w").pack(side="left")
            tk.Label(row, text=value, fg=T.GOLD if label in ("Movie", "Seats", "Screen", "Customer") else T.TEXT, bg=T.PANEL, font=T.FONT_BODY_BOLD).pack(side="left")

        loyalty = tk.Frame(self.left, bg=T.PANEL_ALT, highlightbackground=T.GOLD, highlightthickness=1)
        loyalty.pack(fill="x", pady=16)
        tk.Label(
            loyalty,
            text=f"Points earned: +{int(result.price.points_earned)}\nNew balance: {int(result.points_balance)} points",
            fg=T.TEXT,
            bg=T.PANEL_ALT,
            font=T.FONT_BODY,
            justify="left",
        ).pack(anchor="w", padx=14, pady=12)

        actions = tk.Frame(self.left, bg=T.BG_DEEP)
        actions.pack(fill="x", pady=8)
        ThemedButton(actions, "Print / Save receipt", command=self._save, variant="secondary").pack(side="left", padx=(0, 8))
        ThemedButton(actions, "Email receipt", command=self._email, variant="secondary").pack(side="left", padx=(0, 8))
        ThemedButton(actions, "New booking", command=self._new_booking, variant="primary").pack(side="right")

        # Digital receipt panel
        tk.Label(self.right, text=f"Receipt {result.receipt_number}", fg=T.GOLD, bg=T.PANEL, font=T.FONT_H2).pack(
            anchor="w", padx=16, pady=(16, 8)
        )
        tk.Label(
            self.right,
            text=self.receipts.format_text(result),
            fg=T.TEXT,
            bg=T.PANEL_ALT,
            font=("Consolas", 10),
            justify="left",
            anchor="nw",
        ).pack(fill="both", expand=True, padx=16, pady=(0, 16))

    def _save(self):
        result = self.app.last_booking
        if not result:
            return
        path = self.receipts.save(result)
        alt = filedialog.asksaveasfilename(
            parent=self,
            title="Save receipt",
            defaultextension=".txt",
            initialfile=f"{result.receipt_number}.txt",
            filetypes=[("Text files", "*.txt")],
        )
        if alt:
            Path(alt).write_text(path.read_text(encoding="utf-8"), encoding="utf-8")
            self.info(f"Receipt saved to:\n{alt}")
        else:
            self.info(f"Receipt saved to:\n{path}")

    def _email(self):
        result = self.app.last_booking
        if not result:
            return
        path = self.receipts.save(result)
        self.info(
            "Email is not configured in this demo.\n"
            f"A local receipt file was prepared instead:\n{path}"
        )

    def _new_booking(self):
        self.app.reset_booking_state()
        self.app.show_view("book")
