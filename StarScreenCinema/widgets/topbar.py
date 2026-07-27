from __future__ import annotations

import tkinter as tk
from typing import Callable

import theme as T
from models.staff import Staff


class TopBar(tk.Frame):
    def __init__(self, master, on_logout: Callable | None = None, **kwargs):
        super().__init__(master, bg=T.BG_DEEP, height=T.TOPBAR_HEIGHT, **kwargs)
        self.pack_propagate(False)
        self.on_logout = on_logout

        self.title_label = tk.Label(
            self, text="", fg=T.TEXT, bg=T.BG_DEEP, font=T.FONT_H2, anchor="w"
        )
        self.title_label.pack(side="left", padx=20)

        right = tk.Frame(self, bg=T.BG_DEEP)
        right.pack(side="right", padx=16)

        self.user_label = tk.Label(
            right, text="", fg=T.TEXT_SECONDARY, bg=T.BG_DEEP, font=T.FONT_BODY
        )
        self.user_label.pack(side="left", padx=(0, 12))

        logout = tk.Label(
            right,
            text="Sign out",
            fg=T.GOLD,
            bg=T.BG_DEEP,
            font=T.FONT_SMALL_BOLD,
            cursor="hand2",
        )
        logout.pack(side="left")
        logout.bind("<Button-1>", lambda _e: self.on_logout() if self.on_logout else None)

    def set_staff(self, staff: Staff | None):
        if staff is None:
            self.user_label.configure(text="")
        else:
            role = "Manager" if staff.is_manager else "Cashier"
            self.user_label.configure(text=f"{staff.display_name} · {role}")

    def set_title(self, title: str):
        self.title_label.configure(text=title)
