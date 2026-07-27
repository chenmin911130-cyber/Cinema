from __future__ import annotations

import tkinter as tk

import theme as T
from services.booking_service import BookingError, BookingService
from views.base_view import BaseView
from widgets.poster import place_poster
from widgets.price_summary import PriceSummary
from widgets.themed_button import ThemedButton


class PaymentView(BaseView):
    title = "Payment"

    def __init__(self, master, app, **kwargs):
        super().__init__(master, app, **kwargs)
        self.service = BookingService()
        self.method = "Card"
        self._build()

    def _build(self):
        main = tk.Frame(self, bg=T.BG_DEEP)
        main.pack(side="left", fill="both", expand=True, padx=(16, 8), pady=16)
        tk.Label(main, text="Payment", fg=T.TEXT, bg=T.BG_DEEP, font=T.FONT_TITLE).pack(anchor="w")
        tk.Label(
            main,
            text="Review the booking, choose a payment method, then confirm once.",
            fg=T.TEXT_SECONDARY,
            bg=T.BG_DEEP,
            font=T.FONT_BODY,
        ).pack(anchor="w", pady=(4, 16))

        methods = tk.Frame(main, bg=T.BG_DEEP)
        methods.pack(fill="x", pady=(0, 12))
        self.method_cards = {}
        for key, label, desc in (
            ("Card", "Card", "Simulated terminal approval"),
            ("Cash", "Cash", "Enter amount tendered"),
            ("Voucher", "Voucher", "Validate voucher code"),
        ):
            card = tk.Frame(methods, bg=T.PANEL, highlightbackground=T.BORDER, highlightthickness=1, cursor="hand2", width=180, height=90)
            card.pack(side="left", padx=(0, 10))
            card.pack_propagate(False)
            tk.Label(card, text=label, fg=T.TEXT, bg=T.PANEL, font=T.FONT_H3).pack(anchor="w", padx=12, pady=(16, 4))
            tk.Label(card, text=desc, fg=T.TEXT_MUTED, bg=T.PANEL, font=T.FONT_SMALL).pack(anchor="w", padx=12)
            card.bind("<Button-1>", lambda _e, m=key: self._set_method(m))
            for child in card.winfo_children():
                child.bind("<Button-1>", lambda _e, m=key: self._set_method(m))
            self.method_cards[key] = card

        self.form = tk.Frame(main, bg=T.PANEL, highlightbackground=T.BORDER, highlightthickness=1)
        self.form.pack(fill="both", expand=True, pady=8)

        actions = tk.Frame(main, bg=T.BG_DEEP)
        actions.pack(fill="x", pady=12)
        ThemedButton(actions, "Back to seats", command=lambda: self.app.show_view("booking"), variant="secondary").pack(
            side="left"
        )
        ThemedButton(actions, "Confirm payment", command=self._confirm, variant="primary").pack(side="right")

        side = tk.Frame(self, bg=T.PANEL, width=340)
        side.pack(side="right", fill="y", padx=(8, 16), pady=16)
        side.pack_propagate(False)
        self.side = side
        self.price = PriceSummary(side)
        self.price.pack(fill="x", padx=12, pady=12)

    def on_show(self):
        self._set_method(self.method)
        self._render_side()

    def _set_method(self, method: str):
        self.method = method
        for key, card in self.method_cards.items():
            active = key == method
            card.configure(highlightbackground=T.GOLD if active else T.BORDER, highlightthickness=2 if active else 1)
        for child in self.form.winfo_children():
            child.destroy()
        if method == "Cash":
            tk.Label(self.form, text="Cash payment", fg=T.TEXT, bg=T.PANEL, font=T.FONT_H2).pack(
                anchor="w", padx=16, pady=(16, 8)
            )
            tk.Label(self.form, text="Amount tendered ($)", fg=T.TEXT_SECONDARY, bg=T.PANEL, font=T.FONT_BODY).pack(
                anchor="w", padx=16
            )
            self.tendered = tk.Entry(self.form, bg=T.INPUT_BG, fg=T.TEXT, insertbackground=T.TEXT, relief="solid", bd=1, font=T.FONT_BODY)
            self.tendered.pack(anchor="w", padx=16, ipady=7, pady=6)
            self.tendered.bind("<KeyRelease>", self._update_change)
            self.change_label = tk.Label(self.form, text="Change due: $0.00", fg=T.GREEN, bg=T.PANEL, font=T.FONT_H3)
            self.change_label.pack(anchor="w", padx=16, pady=8)
        elif method == "Card":
            tk.Label(self.form, text="Card payment", fg=T.TEXT, bg=T.PANEL, font=T.FONT_H2).pack(
                anchor="w", padx=16, pady=(16, 8)
            )
            tk.Label(
                self.form,
                text="No real card data is collected.\nConfirming will simulate an approved card transaction\nand generate a masked reference.",
                fg=T.TEXT_SECONDARY,
                bg=T.PANEL,
                font=T.FONT_BODY,
                justify="left",
            ).pack(anchor="w", padx=16, pady=8)
            badge = tk.Label(self.form, text="Ready to authorise", fg="#0E2132", bg=T.GREEN, font=T.FONT_SMALL_BOLD, padx=10, pady=6)
            badge.pack(anchor="w", padx=16, pady=8)
            self.tendered = None
            self.voucher = None
        else:
            tk.Label(self.form, text="Voucher payment", fg=T.TEXT, bg=T.PANEL, font=T.FONT_H2).pack(
                anchor="w", padx=16, pady=(16, 8)
            )
            tk.Label(self.form, text="Voucher code", fg=T.TEXT_SECONDARY, bg=T.PANEL, font=T.FONT_BODY).pack(
                anchor="w", padx=16
            )
            self.voucher = tk.Entry(self.form, bg=T.INPUT_BG, fg=T.TEXT, insertbackground=T.TEXT, relief="solid", bd=1, font=T.FONT_BODY)
            self.voucher.pack(anchor="w", padx=16, ipady=7, pady=6)
            tk.Label(
                self.form,
                text="Demo codes: STAR50, STAR100, WELCOME25",
                fg=T.TEXT_MUTED,
                bg=T.PANEL,
                font=T.FONT_SMALL,
            ).pack(anchor="w", padx=16, pady=8)
            self.tendered = None

    def _update_change(self, _event=None):
        try:
            tendered = float(self.tendered.get())
        except (TypeError, ValueError):
            self.change_label.configure(text="Change due: $0.00")
            return
        price = self._current_price()
        if price is None:
            return
        change = max(0.0, round(tendered - price.total, 2))
        self.change_label.configure(text=f"Change due: ${change:,.2f}")

    def _current_price(self):
        if not self.app.current_screening or not self.app.selected_seats:
            return None
        return self.service.preview_price(
            self.app.current_screening.id,
            [s.id for s in self.app.selected_seats],
            self.app.booking_customer,
        )

    def _render_side(self):
        for child in list(self.side.winfo_children()):
            if child is not self.price:
                child.destroy()
        movie = self.app.current_movie
        screening = self.app.current_screening
        seats = self.app.selected_seats
        customer = self.app.booking_customer
        if not movie or not screening or not seats:
            return
        box = tk.Frame(self.side, bg=T.PANEL)
        box.pack(fill="x", padx=12, pady=(12, 0), before=self.price)
        head = tk.Frame(box, bg=T.PANEL)
        head.pack(fill="x")
        thumb = tk.Frame(head, bg=movie.poster_color, width=72, height=108)
        thumb.pack(side="left")
        thumb.pack_propagate(False)
        place_poster(thumb, movie.title, width=72, height=108, bg=movie.poster_color).pack(fill="both", expand=True)
        meta = tk.Frame(head, bg=T.PANEL)
        meta.pack(side="left", fill="x", expand=True, padx=(10, 0))
        tk.Label(meta, text=movie.title, fg=T.TEXT, bg=T.PANEL, font=T.FONT_H3, wraplength=200, justify="left").pack(anchor="w")
        tk.Label(
            meta,
            text=f"{screening.screening_date} · {screening.time_label}\n{screening.screen_label}\nSeats: {', '.join(s.label for s in seats)}",
            fg=T.TEXT_SECONDARY,
            bg=T.PANEL,
            font=T.FONT_SMALL,
            justify="left",
        ).pack(anchor="w", pady=6)
        if customer:
            tk.Label(
                box,
                text=f"{customer.full_name} · {customer.tier}",
                fg=T.GOLD,
                bg=T.PANEL,
                font=T.FONT_BODY_BOLD,
            ).pack(anchor="w", pady=(8, 0))
        else:
            tk.Label(box, text="Guest · 0% discount", fg=T.TEXT_SECONDARY, bg=T.PANEL, font=T.FONT_BODY).pack(
                anchor="w", pady=(8, 0)
            )
        price = self._current_price()
        self.price.update_price(price, seat_count=len(seats), unit_price=screening.base_price)

    def _confirm(self):
        if not self.app.current_screening or not self.app.selected_seats:
            self.error("Booking details are incomplete.")
            return
        tendered = None
        voucher = None
        if self.method == "Cash":
            try:
                tendered = float(self.tendered.get())
            except (TypeError, ValueError):
                self.error("Enter a valid tendered amount.")
                return
        elif self.method == "Voucher":
            voucher = self.voucher.get().strip()
        try:
            result = self.service.confirm_payment(
                screening_id=self.app.current_screening.id,
                seat_ids=[s.id for s in self.app.selected_seats],
                customer=self.app.booking_customer,
                staff_id=self.app.current_staff.id,
                staff_name=self.app.current_staff.display_name,
                method=self.method,
                tendered=tendered,
                voucher_code=voucher,
            )
            self.app.last_booking = result
            self.app.show_view("receipt")
        except BookingError as exc:
            self.error(str(exc))
