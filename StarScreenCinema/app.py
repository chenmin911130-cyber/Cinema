#!/usr/bin/env python3
"""StarScreen Cinemas — staff desktop application entry point."""

from __future__ import annotations

import sys
import tkinter as tk
from tkinter import messagebox

import theme as T
from database import initialize_database
from models.customer import Customer
from models.movie import Movie
from models.screening import Screening
from models.seat import Seat
from models.staff import Staff
from views.booking_view import BookingView
from views.catalogue_view import CatalogueView
from views.customers_view import CustomersView
from views.login_view import LoginView
from views.memberships_view import MembershipsView
from views.movies_view import MoviesView
from views.payment_view import PaymentView
from views.receipt_view import ReceiptView
from views.reports_view import ReportsView
from widgets.sidebar import Sidebar
from widgets.topbar import TopBar


class StarScreenApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("StarScreen Cinemas")
        self.geometry(T.WINDOW_SIZE)
        self.minsize(*T.MIN_SIZE)
        self.configure(bg=T.BG)

        self.current_staff: Staff | None = None
        self.booking_customer: Customer | None = None
        self.current_movie: Movie | None = None
        self.current_screening: Screening | None = None
        self.selected_seats: list[Seat] = []
        self.last_booking = None

        self.login_container = tk.Frame(self, bg=T.BG)
        self.shell = tk.Frame(self, bg=T.BG)
        self.content = tk.Frame(self.shell, bg=T.BG_DEEP)

        self.sidebar = Sidebar(self.shell, on_navigate=self._navigate)
        self.topbar = TopBar(self.shell, on_logout=self.logout)

        self.views: dict[str, tk.Frame] = {}
        self._build_login()
        self._build_shell()
        self.show_login()

        self.protocol("WM_DELETE_WINDOW", self.destroy)
        self.report_callback_exception = self._handle_exception

    def _build_login(self):
        self.login_view = LoginView(self.login_container, self)
        self.login_view.pack(fill="both", expand=True)

    def _build_shell(self):
        self.sidebar.pack(side="left", fill="y")
        right = tk.Frame(self.shell, bg=T.BG_DEEP)
        right.pack(side="left", fill="both", expand=True)
        self.topbar.pack(in_=right, fill="x")
        self.content.pack(in_=right, fill="both", expand=True)

        self.views = {
            "book": MoviesView(self.content, self),
            "booking": BookingView(self.content, self),
            "customers": CustomersView(self.content, self),
            "memberships": MembershipsView(self.content, self),
            "catalogue": CatalogueView(self.content, self),
            "reports": ReportsView(self.content, self),
            "payment": PaymentView(self.content, self),
            "receipt": ReceiptView(self.content, self),
        }

    def show_login(self):
        self.shell.pack_forget()
        self.login_container.pack(fill="both", expand=True)
        self.login_view.on_show()

    def on_login(self, staff: Staff):
        self.current_staff = staff
        self.reset_booking_state()
        self.login_container.pack_forget()
        self.shell.pack(fill="both", expand=True)
        self.sidebar.set_role(staff.role)
        self.topbar.set_staff(staff)
        self.show_view("book")

    def logout(self):
        self.current_staff = None
        self.reset_booking_state()
        self.show_login()

    def reset_booking_state(self):
        self.booking_customer = None
        self.current_movie = None
        self.current_screening = None
        self.selected_seats = []
        self.last_booking = None

    def start_booking(self, movie: Movie, screening: Screening):
        self.current_movie = movie
        self.current_screening = screening
        self.selected_seats = []
        booking_view: BookingView = self.views["booking"]  # type: ignore
        booking_view.load(movie, screening)
        self.show_view("booking")

    def _navigate(self, key: str):
        # Map sidebar keys to views / access rules
        if key == "catalogue" or key == "reports":
            if self.current_staff is None or not self.current_staff.is_manager:
                messagebox.showwarning(
                    "StarScreen",
                    "Manager access is required for this feature.",
                    parent=self,
                )
                self.sidebar.set_active("book")
                return
        mapping = {
            "book": "book",
            "customers": "customers",
            "memberships": "memberships",
            "catalogue": "catalogue",
            "reports": "reports",
        }
        self.show_view(mapping.get(key, "book"))

    def show_view(self, name: str, **kwargs):
        if name == "customers":
            view: CustomersView = self.views["customers"]  # type: ignore
            view.for_booking = bool(kwargs.get("for_booking"))
        if name in ("catalogue", "reports"):
            if self.current_staff is None or not self.current_staff.is_manager:
                messagebox.showwarning(
                    "StarScreen",
                    "Manager access is required for this feature.",
                    parent=self,
                )
                name = "book"

        for view in self.views.values():
            view.pack_forget()
        view = self.views[name]
        view.pack(fill="both", expand=True)
        title = getattr(view, "title", name.title())
        self.topbar.set_title(title)

        sidebar_key = {
            "book": "book",
            "booking": "book",
            "payment": "book",
            "receipt": "book",
            "customers": "customers",
            "memberships": "memberships",
            "catalogue": "catalogue",
            "reports": "reports",
        }.get(name, "book")
        self.sidebar.set_active(sidebar_key)

        if hasattr(view, "on_show"):
            view.on_show()

    def _handle_exception(self, exc_type, exc_value, exc_traceback):
        messagebox.showerror(
            "StarScreen",
            "Something went wrong.\nPlease try again or contact a manager.",
            parent=self,
        )


def main() -> int:
    initialize_database()
    app = StarScreenApp()
    app.mainloop()
    return 0


if __name__ == "__main__":
    sys.exit(main())
