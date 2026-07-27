from __future__ import annotations

import tkinter as tk
from datetime import datetime
from typing import Callable

import theme as T


NAV_ITEMS = [
    ("book", "Book Tickets"),
    ("customers", "Customers"),
    ("memberships", "Memberships"),
    ("catalogue", "Movies"),
    ("reports", "Reports"),
]


class Sidebar(tk.Frame):
    def __init__(self, master, on_navigate: Callable[[str], None], **kwargs):
        super().__init__(master, bg=T.SIDEBAR, width=T.SIDEBAR_WIDTH, **kwargs)
        self.pack_propagate(False)
        self.on_navigate = on_navigate
        self.active_key = "book"
        self.buttons: dict[str, tk.Frame] = {}
        self._build()

    def _build(self):
        brand = tk.Frame(self, bg=T.SIDEBAR)
        brand.pack(fill="x", padx=18, pady=(22, 28))
        tk.Label(brand, text="★", fg=T.GOLD, bg=T.SIDEBAR, font=(T.FONT_FAMILY, 22)).pack(anchor="w")
        tk.Label(
            brand, text="STARSCREEN", fg=T.GOLD, bg=T.SIDEBAR, font=(T.FONT_FAMILY, 13, "bold")
        ).pack(anchor="w")
        tk.Label(
            brand, text="CINEMAS", fg=T.GOLD_DIM, bg=T.SIDEBAR, font=T.FONT_SMALL_BOLD
        ).pack(anchor="w")

        self.nav_frame = tk.Frame(self, bg=T.SIDEBAR)
        self.nav_frame.pack(fill="both", expand=True, padx=8)

        for key, label in NAV_ITEMS:
            self._add_nav(key, label)

        bottom = tk.Frame(self, bg=T.SIDEBAR)
        bottom.pack(fill="x", side="bottom", padx=16, pady=16)
        self.access_label = tk.Label(
            bottom, text="", fg=T.TEXT_SECONDARY, bg=T.SIDEBAR, font=T.FONT_SMALL, justify="left", wraplength=170
        )
        self.access_label.pack(anchor="w", pady=(0, 10))
        self.clock_label = tk.Label(
            bottom, text="", fg=T.TEXT_MUTED, bg=T.SIDEBAR, font=T.FONT_SMALL, justify="left"
        )
        self.clock_label.pack(anchor="w")
        self._tick_clock()

    def _add_nav(self, key: str, label: str):
        row = tk.Frame(self.nav_frame, bg=T.SIDEBAR, cursor="hand2")
        row.pack(fill="x", pady=2)
        bar = tk.Frame(row, bg=T.SIDEBAR, width=3)
        bar.pack(side="left", fill="y")
        btn = tk.Label(
            row,
            text=f"  {label}",
            anchor="w",
            fg=T.TEXT_SECONDARY,
            bg=T.SIDEBAR,
            font=T.FONT_BODY,
            padx=10,
            pady=10,
        )
        btn.pack(side="left", fill="x", expand=True)
        for widget in (row, btn, bar):
            widget.bind("<Button-1>", lambda _e, k=key: self._click(k))
        self.buttons[key] = row
        row.bar = bar
        row.label = btn

    def _click(self, key: str):
        self.set_active(key)
        self.on_navigate(key)

    def set_active(self, key: str):
        self.active_key = key
        for k, row in self.buttons.items():
            active = k == key
            row.configure(bg=T.PANEL_ALT if active else T.SIDEBAR)
            row.label.configure(
                bg=T.PANEL_ALT if active else T.SIDEBAR,
                fg=T.GOLD if active else T.TEXT_SECONDARY,
                font=T.FONT_BODY_BOLD if active else T.FONT_BODY,
            )
            row.bar.configure(bg=T.GOLD if active else T.SIDEBAR)

    def set_role(self, role: str):
        if role == "manager":
            self.access_label.configure(
                text="Manager Access\nYou can manage movies, screenings and reports."
            )
        else:
            self.access_label.configure(
                text="Cashier Access\nBookings, customers and memberships."
            )

    def _tick_clock(self):
        now = datetime.now()
        self.clock_label.configure(text=now.strftime("%I:%M %p\n%B %d, %Y").lstrip("0"))
        self.after(15000, self._tick_clock)
