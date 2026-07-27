from __future__ import annotations

import tkinter as tk
from tkinter import simpledialog

import theme as T
from models.customer import Customer
from services.booking_service import BookingService
from services.membership_service import MembershipService
from views.base_view import BaseView
from widgets.themed_button import ThemedButton


class CustomersView(BaseView):
    title = "Customers"

    def __init__(self, master, app, **kwargs):
        super().__init__(master, app, **kwargs)
        self.service = BookingService()
        self.membership = MembershipService()
        self.customers: list[Customer] = []
        self.selected: Customer | None = None
        self.for_booking = False
        self._build()

    def _build(self):
        left = tk.Frame(self, bg=T.BG_DEEP, width=320)
        left.pack(side="left", fill="y", padx=(16, 8), pady=16)
        left.pack_propagate(False)
        tk.Label(left, text="Customer Lookup", fg=T.TEXT, bg=T.BG_DEEP, font=T.FONT_H1).pack(anchor="w")
        tk.Label(
            left,
            text="Search and select a customer to apply membership benefits.",
            fg=T.TEXT_SECONDARY,
            bg=T.BG_DEEP,
            font=T.FONT_SMALL,
            wraplength=280,
            justify="left",
        ).pack(anchor="w", pady=(4, 10))
        self.search = tk.Entry(
            left, bg=T.INPUT_BG, fg=T.TEXT, insertbackground=T.TEXT, relief="solid", bd=1, font=T.FONT_BODY
        )
        self.search.pack(fill="x", ipady=7)
        self.search.bind("<KeyRelease>", lambda _e: self.refresh())

        self.list_frame = tk.Frame(left, bg=T.BG_DEEP)
        self.list_frame.pack(fill="both", expand=True, pady=10)
        ThemedButton(left, "Add new customer", command=self._add_customer, variant="secondary").pack(
            fill="x", pady=(4, 0)
        )

        self.center = tk.Frame(self, bg=T.PANEL)
        self.center.pack(side="left", fill="both", expand=True, padx=8, pady=16)

        self.right = tk.Frame(self, bg=T.PANEL_ALT, width=300)
        self.right.pack(side="right", fill="y", padx=(8, 16), pady=16)
        self.right.pack_propagate(False)

    def on_show(self):
        self.refresh()

    def refresh(self):
        query = self.search.get().strip()
        self.customers = self.service.search_customers(query)
        for child in self.list_frame.winfo_children():
            child.destroy()
        if self.selected and all(c.id != self.selected.id for c in self.customers):
            self.selected = self.customers[0] if self.customers else None
        elif self.selected is None and self.customers:
            self.selected = self.customers[0]
        for customer in self.customers:
            active = self.selected and self.selected.id == customer.id
            row = tk.Frame(
                self.list_frame,
                bg=T.PANEL_ALT,
                highlightbackground=T.GOLD if active else T.BORDER,
                highlightthickness=1,
                cursor="hand2",
            )
            row.pack(fill="x", pady=4)
            avatar = tk.Label(
                row, text=customer.initials, bg=T.GOLD if active else T.BORDER, fg="#1A1205",
                font=T.FONT_SMALL_BOLD, width=3, pady=10
            )
            avatar.pack(side="left", padx=8, pady=8)
            info = tk.Frame(row, bg=T.PANEL_ALT)
            info.pack(side="left", fill="x", expand=True, pady=8)
            tk.Label(info, text=customer.full_name, fg=T.TEXT, bg=T.PANEL_ALT, font=T.FONT_BODY_BOLD).pack(anchor="w")
            tk.Label(info, text=f"{customer.email}\n{customer.phone}", fg=T.TEXT_MUTED, bg=T.PANEL_ALT, font=T.FONT_SMALL, justify="left").pack(anchor="w")
            for w in (row, avatar, info):
                w.bind("<Button-1>", lambda _e, c=customer: self._select(c))
            for child in info.winfo_children():
                child.bind("<Button-1>", lambda _e, c=customer: self._select(c))
        self._render_profile()

    def _select(self, customer: Customer):
        self.selected = customer
        self.refresh()

    def _render_profile(self):
        for child in self.center.winfo_children():
            child.destroy()
        for child in self.right.winfo_children():
            child.destroy()
        customer = self.selected
        if customer is None:
            tk.Label(self.center, text="No customer selected", fg=T.TEXT_MUTED, bg=T.PANEL).pack(pady=40)
            return

        head = tk.Frame(self.center, bg=T.PANEL)
        head.pack(fill="x", padx=18, pady=18)
        tk.Label(head, text=customer.initials, bg=T.GOLD, fg="#1A1205", font=T.FONT_H1, width=4, pady=12).pack(side="left")
        meta = tk.Frame(head, bg=T.PANEL)
        meta.pack(side="left", padx=12)
        tk.Label(meta, text=customer.full_name, fg=T.TEXT, bg=T.PANEL, font=T.FONT_H1).pack(anchor="w")
        tk.Label(meta, text=f"{customer.tier}  ·  {int(customer.points)} Loyalty Points", fg=T.GOLD, bg=T.PANEL, font=T.FONT_BODY_BOLD).pack(anchor="w")

        details = tk.Frame(self.center, bg=T.PANEL)
        details.pack(fill="x", padx=18)
        for label, value in (
            ("Email", customer.email),
            ("Phone", customer.phone),
            ("Date of Birth", customer.date_of_birth or "—"),
            ("Address", customer.address or "—"),
            ("Member ID", customer.member_code),
        ):
            row = tk.Frame(details, bg=T.PANEL)
            row.pack(fill="x", pady=3)
            tk.Label(row, text=label, width=14, anchor="w", fg=T.TEXT_MUTED, bg=T.PANEL, font=T.FONT_SMALL).pack(side="left")
            tk.Label(row, text=value, anchor="w", fg=T.TEXT, bg=T.PANEL, font=T.FONT_BODY).pack(side="left")

        tk.Label(self.center, text="Booking history", fg=T.TEXT, bg=T.PANEL, font=T.FONT_H3).pack(
            anchor="w", padx=18, pady=(18, 8)
        )
        history = self.service.booking_history(customer.id)
        table = tk.Frame(self.center, bg=T.PANEL)
        table.pack(fill="both", expand=True, padx=18, pady=(0, 12))
        headers = ("Date", "Movie", "Tickets", "Amount", "Points")
        for i, h in enumerate(headers):
            tk.Label(table, text=h, fg=T.TEXT_MUTED, bg=T.PANEL, font=T.FONT_SMALL_BOLD).grid(
                row=0, column=i, sticky="w", padx=6, pady=4
            )
        for r, item in enumerate(history[:8], start=1):
            values = (
                str(item["created_at"])[:10],
                item["movie_title"],
                str(item["ticket_count"]),
                f"${item['total']:.2f}",
                str(int(item["points_earned"])),
            )
            for c, value in enumerate(values):
                tk.Label(table, text=value, fg=T.TEXT, bg=T.PANEL, font=T.FONT_SMALL).grid(
                    row=r, column=c, sticky="w", padx=6, pady=2
                )
        if not history:
            tk.Label(table, text="No bookings yet.", fg=T.TEXT_MUTED, bg=T.PANEL, font=T.FONT_SMALL).grid(
                row=1, column=0, columnspan=5, sticky="w", padx=6
            )

        ThemedButton(self.center, "Edit customer details", command=self._edit_customer, variant="secondary").pack(
            anchor="w", padx=18, pady=12
        )

        tk.Label(self.right, text="Current tier", fg=T.TEXT, bg=T.PANEL_ALT, font=T.FONT_H3).pack(
            anchor="w", padx=14, pady=(16, 8)
        )
        card = tk.Frame(self.right, bg=T.PANEL, highlightbackground=T.GOLD, highlightthickness=1)
        card.pack(fill="x", padx=14)
        tk.Label(card, text=customer.tier, fg=T.GOLD, bg=T.PANEL, font=T.FONT_H2).pack(anchor="w", padx=12, pady=(12, 4))
        tk.Label(card, text=f"{int(customer.points)} points", fg=T.TEXT, bg=T.PANEL, font=T.FONT_BODY).pack(
            anchor="w", padx=12, pady=(0, 12)
        )

        tk.Label(self.right, text="Membership tiers", fg=T.TEXT, bg=T.PANEL_ALT, font=T.FONT_H3).pack(
            anchor="w", padx=14, pady=(16, 8)
        )
        for tier in self.membership.list_tiers():
            active = tier["tier"] == customer.tier
            row = tk.Frame(
                self.right,
                bg=T.PANEL if active else T.PANEL_ALT,
                highlightbackground=T.GOLD if active or tier["tier"] == "Guest" else T.BORDER,
                highlightthickness=1,
            )
            row.pack(fill="x", padx=14, pady=3)
            tk.Label(row, text=tier["tier"], fg=T.GOLD if active else T.TEXT, bg=row["bg"], font=T.FONT_SMALL_BOLD).pack(
                anchor="w", padx=8, pady=(6, 0)
            )
            detail = (
                "0% discount · no loyalty points"
                if tier["tier"] == "Guest"
                else f"{int(tier['discount']*100)}% discount · {tier['points_rate']} pts/$1"
            )
            tk.Label(row, text=detail, fg=T.TEXT_SECONDARY, bg=row["bg"], font=T.FONT_SMALL).pack(
                anchor="w", padx=8, pady=(0, 6)
            )

        tk.Label(
            self.right,
            text="Staff cannot manually change discounts or tiers.",
            fg=T.TEXT_MUTED,
            bg=T.PANEL_ALT,
            font=T.FONT_SMALL,
            wraplength=250,
            justify="left",
        ).pack(anchor="w", padx=14, pady=12)

        actions = tk.Frame(self.right, bg=T.PANEL_ALT)
        actions.pack(fill="x", padx=14, pady=16, side="bottom")
        ThemedButton(
            actions, "Continue as Guest (no discount)", command=self._use_guest, variant="secondary"
        ).pack(fill="x", pady=(0, 8))
        ThemedButton(
            actions, "Use for this booking", command=self._use_for_booking, variant="primary"
        ).pack(fill="x")

    def _add_customer(self):
        data = self._prompt_customer()
        if not data:
            return
        try:
            customer = self.membership.enroll_member(**data)
            self.selected = customer
            self.info(f"{customer.full_name} enrolled as Regular Member.")
            self.refresh()
        except ValueError as exc:
            self.error(str(exc))

    def _edit_customer(self):
        if not self.selected:
            return
        data = self._prompt_customer(self.selected)
        if not data:
            return
        try:
            self.selected = self.membership.update_customer(self.selected.id, **data)
            self.info("Customer details updated.")
            self.refresh()
        except ValueError as exc:
            self.error(str(exc))

    def _prompt_customer(self, existing: Customer | None = None) -> dict | None:
        first = simpledialog.askstring("Customer", "First name:", initialvalue=existing.first_name if existing else "", parent=self)
        if first is None:
            return None
        last = simpledialog.askstring("Customer", "Last name:", initialvalue=existing.last_name if existing else "", parent=self)
        if last is None:
            return None
        email = simpledialog.askstring("Customer", "Email:", initialvalue=existing.email if existing else "", parent=self)
        if email is None:
            return None
        phone = simpledialog.askstring("Customer", "Phone:", initialvalue=existing.phone if existing else "", parent=self)
        if phone is None:
            return None
        dob = simpledialog.askstring(
            "Customer", "Date of birth (YYYY-MM-DD):",
            initialvalue=existing.date_of_birth if existing and existing.date_of_birth else "",
            parent=self,
        )
        address = simpledialog.askstring(
            "Customer", "Address:",
            initialvalue=existing.address if existing and existing.address else "",
            parent=self,
        )
        return {
            "first_name": first,
            "last_name": last,
            "email": email,
            "phone": phone,
            "date_of_birth": dob or "",
            "address": address or "",
        }

    def _use_for_booking(self):
        if not self.selected:
            self.warn("Select a customer first.")
            return
        self.app.booking_customer = self.selected
        if self.app.current_movie and self.app.current_screening:
            self.app.show_view("booking")
        else:
            self.info(f"{self.selected.full_name} will be used for the next booking.")
            self.app.show_view("book")

    def _use_guest(self):
        self.app.booking_customer = None
        if self.app.current_movie and self.app.current_screening:
            self.info("Continuing as Guest — no membership discount.")
            self.app.show_view("booking")
        else:
            self.info("Guest selected for the next booking — no membership discount.")
            self.app.show_view("book")
