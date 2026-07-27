from __future__ import annotations

import tkinter as tk

import theme as T
from services.auth_service import AuthError, AuthService
from views.base_view import BaseView
from widgets.themed_button import ThemedButton


class LoginView(BaseView):
    title = "Staff sign in"

    def __init__(self, master, app, **kwargs):
        super().__init__(master, app, **kwargs)
        self.auth = AuthService()
        self.show_password = False
        self._build()

    def _build(self):
        self.configure(bg=T.BG)
        left = tk.Frame(self, bg="#081018", width=620)
        left.pack(side="left", fill="both")
        left.pack_propagate(False)

        brand = tk.Frame(left, bg="#081018")
        brand.place(relx=0.5, rely=0.42, anchor="center")
        tk.Label(brand, text="★", fg=T.GOLD, bg="#081018", font=(T.FONT_FAMILY, 48)).pack()
        tk.Label(
            brand, text="STARSCREEN", fg=T.GOLD, bg="#081018", font=(T.FONT_FAMILY, 34, "bold")
        ).pack()
        tk.Label(
            brand, text="CINEMAS", fg=T.GOLD_DIM, bg="#081018", font=(T.FONT_FAMILY, 14, "bold")
        ).pack()
        tk.Label(
            brand,
            text="Internal staff booking system",
            fg=T.TEXT_SECONDARY,
            bg="#081018",
            font=T.FONT_BODY,
        ).pack(pady=(18, 0))

        right = tk.Frame(self, bg=T.BG_DEEP)
        right.pack(side="left", fill="both", expand=True)

        card = tk.Frame(right, bg=T.BG_DEEP)
        card.place(relx=0.5, rely=0.5, anchor="center")

        header = tk.Frame(card, bg=T.BG_DEEP)
        header.pack(anchor="w", pady=(0, 18))
        tk.Label(header, text="🔒", fg=T.GOLD, bg=T.BG_DEEP, font=(T.FONT_FAMILY, 18)).pack(
            side="left", padx=(0, 8)
        )
        titles = tk.Frame(header, bg=T.BG_DEEP)
        titles.pack(side="left")
        tk.Label(
            titles, text="Staff sign in", fg=T.TEXT, bg=T.BG_DEEP, font=T.FONT_H1
        ).pack(anchor="w")
        tk.Label(
            titles,
            text="Secure access for StarScreen Cinemas staff.",
            fg=T.TEXT_SECONDARY,
            bg=T.BG_DEEP,
            font=T.FONT_BODY,
        ).pack(anchor="w")

        tk.Label(card, text="Staff username", fg=T.TEXT, bg=T.BG_DEEP, font=T.FONT_BODY).pack(
            anchor="w"
        )
        self.username = tk.Entry(
            card,
            bg=T.INPUT_BG,
            fg=T.TEXT,
            insertbackground=T.TEXT,
            relief="solid",
            bd=1,
            highlightthickness=1,
            highlightbackground=T.BORDER,
            highlightcolor=T.GOLD,
            font=T.FONT_BODY,
            width=36,
        )
        self.username.pack(anchor="w", ipady=8, pady=(4, 14))

        tk.Label(card, text="Password", fg=T.TEXT, bg=T.BG_DEEP, font=T.FONT_BODY).pack(anchor="w")
        pw_row = tk.Frame(card, bg=T.BG_DEEP)
        pw_row.pack(anchor="w", pady=(4, 8))
        self.password = tk.Entry(
            pw_row,
            show="•",
            bg=T.INPUT_BG,
            fg=T.TEXT,
            insertbackground=T.TEXT,
            relief="solid",
            bd=1,
            highlightthickness=1,
            highlightbackground=T.BORDER,
            highlightcolor=T.GOLD,
            font=T.FONT_BODY,
            width=32,
        )
        self.password.pack(side="left", ipady=8)
        self.toggle_btn = tk.Label(
            pw_row, text="Show", fg=T.GOLD, bg=T.BG_DEEP, font=T.FONT_SMALL_BOLD, cursor="hand2"
        )
        self.toggle_btn.pack(side="left", padx=10)
        self.toggle_btn.bind("<Button-1>", self._toggle_password)

        self.remember = tk.BooleanVar(value=False)
        tk.Checkbutton(
            card,
            text="Remember me",
            variable=self.remember,
            fg=T.TEXT,
            bg=T.BG_DEEP,
            activebackground=T.BG_DEEP,
            activeforeground=T.TEXT,
            selectcolor=T.PANEL,
            font=T.FONT_BODY,
        ).pack(anchor="w", pady=(4, 14))

        self.error_label = tk.Label(card, text="", fg=T.RED_SOFT, bg=T.BG_DEEP, font=T.FONT_SMALL)
        self.error_label.pack(anchor="w", pady=(0, 8))

        ThemedButton(card, "Sign in", command=self._login, variant="primary").pack(
            fill="x", pady=(0, 18)
        )

        tip = tk.Frame(card, bg=T.PANEL, highlightbackground=T.BORDER, highlightthickness=1)
        tip.pack(fill="x")
        tk.Label(
            tip,
            text="Cashiers manage bookings. Managers also manage catalogue and reports.\n\n"
            "Demo: alex / cashier123   ·   priya / manager123",
            fg=T.TEXT_SECONDARY,
            bg=T.PANEL,
            font=T.FONT_SMALL,
            justify="left",
            wraplength=360,
        ).pack(anchor="w", padx=12, pady=12)

        self.username.bind("<Return>", lambda _e: self.password.focus_set())
        self.password.bind("<Return>", lambda _e: self._login())

    def on_show(self):
        self.error_label.configure(text="")
        self.password.delete(0, "end")
        self.username.focus_set()

    def _toggle_password(self, _event=None):
        self.show_password = not self.show_password
        self.password.configure(show="" if self.show_password else "•")
        self.toggle_btn.configure(text="Hide" if self.show_password else "Show")

    def _login(self):
        self.error_label.configure(text="")
        try:
            staff = self.auth.login(self.username.get(), self.password.get())
            self.app.on_login(staff)
        except AuthError as exc:
            self.error_label.configure(text=str(exc))
