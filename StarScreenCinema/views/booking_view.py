from __future__ import annotations

import tkinter as tk

import theme as T
from models.movie import Movie
from models.screening import Screening
from models.seat import Seat
from services.booking_service import BookingService
from views.base_view import BaseView
from widgets.poster import place_poster
from widgets.price_summary import PriceSummary
from widgets.seat_map import SeatMap
from widgets.themed_button import ThemedButton


class BookingView(BaseView):
    title = "Book Tickets"

    def __init__(self, master, app, **kwargs):
        super().__init__(master, app, **kwargs)
        self.service = BookingService()
        self.movie: Movie | None = None
        self.screening: Screening | None = None
        self.selected_seats: list[Seat] = []
        self._build()

    def _build(self):
        main = tk.Frame(self, bg=T.BG_DEEP)
        main.pack(side="left", fill="both", expand=True, padx=(16, 8), pady=16)
        self.header = tk.Frame(main, bg=T.BG_DEEP)
        self.header.pack(fill="x", pady=(0, 10))
        self.seat_map = SeatMap(main, on_change=self._on_seats_changed)
        self.seat_map.pack(fill="both", expand=True)

        side = tk.Frame(self, bg=T.PANEL, width=340)
        side.pack(side="right", fill="y", padx=(8, 16), pady=16)
        side.pack_propagate(False)
        self.side = side
        self.summary_box = tk.Frame(side, bg=T.PANEL)
        self.summary_box.pack(fill="x", padx=12, pady=12)
        self.price = PriceSummary(side)
        self.price.pack(fill="x", padx=12, pady=8)
        self.customer_label = tk.Label(
            side, text="Customer: Guest", fg=T.TEXT_SECONDARY, bg=T.PANEL, font=T.FONT_BODY, wraplength=300, justify="left"
        )
        self.customer_label.pack(anchor="w", padx=16, pady=(4, 8))
        ThemedButton(side, "Choose customer / Guest", command=self._choose_customer, variant="secondary").pack(
            fill="x", padx=16, pady=4
        )
        ThemedButton(side, "Continue to payment", command=self._continue, variant="primary").pack(
            fill="x", padx=16, pady=(8, 16), side="bottom"
        )

    def load(self, movie: Movie, screening: Screening):
        self.movie = movie
        self.screening = screening
        self.selected_seats = []
        self.refresh()

    def on_show(self):
        if self.movie and self.screening:
            self.refresh()

    def refresh(self):
        for child in self.header.winfo_children():
            child.destroy()
        for child in self.summary_box.winfo_children():
            child.destroy()
        if not self.movie or not self.screening:
            return

        poster = tk.Frame(self.header, bg=self.movie.poster_color, width=100, height=150)
        poster.pack(side="left")
        poster.pack_propagate(False)
        place_poster(poster, self.movie.title, width=100, height=150, bg=self.movie.poster_color).pack(
            fill="both", expand=True
        )
        info = tk.Frame(self.header, bg=T.BG_DEEP)
        info.pack(side="left", fill="x", expand=True, padx=12)
        tk.Label(info, text=self.movie.title, fg=T.TEXT, bg=T.BG_DEEP, font=T.FONT_H1).pack(anchor="w")
        tk.Label(
            info,
            text=f"{self.movie.rating}  ·  {self.movie.genres.replace(',', ', ')}  ·  {self.movie.duration_label}",
            fg=T.TEXT_SECONDARY,
            bg=T.BG_DEEP,
            font=T.FONT_BODY,
        ).pack(anchor="w", pady=(4, 6))
        tk.Label(
            info,
            text=self.movie.synopsis,
            fg=T.TEXT_MUTED,
            bg=T.BG_DEEP,
            font=T.FONT_SMALL,
            wraplength=700,
            justify="left",
        ).pack(anchor="w")

        seats = self.service.seats_for(self.screening.id)
        self.seat_map.load(seats, self.screening.screen_label)

        summary_head = tk.Frame(self.summary_box, bg=T.PANEL)
        summary_head.pack(fill="x", pady=(0, 8))
        thumb = tk.Frame(summary_head, bg=self.movie.poster_color, width=72, height=108)
        thumb.pack(side="left")
        thumb.pack_propagate(False)
        place_poster(thumb, self.movie.title, width=72, height=108, bg=self.movie.poster_color).pack(
            fill="both", expand=True
        )
        title_box = tk.Frame(summary_head, bg=T.PANEL)
        title_box.pack(side="left", fill="x", expand=True, padx=(10, 0))
        tk.Label(title_box, text="Booking summary", fg=T.TEXT, bg=T.PANEL, font=T.FONT_H3).pack(anchor="w")
        tk.Label(title_box, text=self.movie.title, fg=T.GOLD, bg=T.PANEL, font=T.FONT_SMALL_BOLD, wraplength=200, justify="left").pack(anchor="w", pady=(2, 0))
        for label, value in (
            ("Date", self.screening.screening_date),
            ("Time", self.screening.time_label),
            ("Screen", self.screening.screen_label),
            ("Type", self.screening.screening_type),
        ):
            row = tk.Frame(self.summary_box, bg=T.PANEL)
            row.pack(fill="x", pady=2)
            tk.Label(row, text=label, fg=T.TEXT_MUTED, bg=T.PANEL, font=T.FONT_SMALL).pack(side="left")
            tk.Label(row, text=value, fg=T.TEXT, bg=T.PANEL, font=T.FONT_SMALL_BOLD).pack(side="right")

        self._update_customer_label()
        self._update_price()

    def _update_customer_label(self):
        customer = self.app.booking_customer
        if customer:
            self.customer_label.configure(
                text=f"Customer: {customer.full_name}\n{customer.tier} · {int(customer.points)} pts"
            )
        else:
            self.customer_label.configure(text="Customer: Guest · 0% discount")

    def _on_seats_changed(self, seats: list[Seat]):
        self.selected_seats = seats
        self._update_price()

    def _update_price(self):
        if not self.screening:
            self.price.update_price(None)
            return
        labels = ", ".join(s.label for s in self.selected_seats) or "None"
        # keep seat labels visible in summary by regenerating price only
        if not self.selected_seats:
            self.price.update_price(None)
            return
        breakdown = self.service.preview_price(
            self.screening.id,
            [s.id for s in self.selected_seats],
            self.app.booking_customer,
        )
        self.price.update_price(
            breakdown, seat_count=len(self.selected_seats), unit_price=self.screening.base_price
        )
        self.price.note.configure(text=f"Selected seats: {labels}")

    def _choose_customer(self):
        self.app.show_view("customers", for_booking=True)

    def _continue(self):
        if not self.selected_seats:
            self.warn("Select at least one available seat.")
            return
        if self.app.booking_customer is None:
            if not self.confirm(
                "No customer selected.\n\nYes = Continue as Guest (0% discount)\nNo = Choose customer / Guest"
            ):
                self.app.show_view("customers", for_booking=True)
                return
        self.app.selected_seats = list(self.selected_seats)
        self.app.show_view("payment")
