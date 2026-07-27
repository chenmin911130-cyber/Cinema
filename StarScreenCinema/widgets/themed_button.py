from __future__ import annotations

import tkinter as tk
from typing import Callable

import theme as T


class ThemedButton(tk.Frame):
    def __init__(
        self,
        master,
        text: str,
        command: Callable | None = None,
        variant: str = "primary",
        width: int | None = None,
        **kwargs,
    ):
        super().__init__(master, bg=master.cget("bg") if hasattr(master, "cget") else T.PANEL, **kwargs)
        self.command = command
        self.variant = variant
        self._enabled = True

        if variant == "primary":
            bg, fg, hover, active_bg = T.GOLD, "#1A1205", T.GOLD_HOVER, T.GOLD_DIM
            relief = "flat"
            bd = 0
        elif variant == "danger":
            bg, fg, hover, active_bg = T.PANEL, T.RED_SOFT, "#1A2735", T.PANEL
            relief = "solid"
            bd = 1
        else:
            bg, fg, hover, active_bg = T.PANEL, T.TEXT, T.PANEL_ALT, T.PANEL
            relief = "solid"
            bd = 1

        self.btn = tk.Button(
            self,
            text=text,
            command=self._on_click,
            bg=bg,
            fg=fg,
            activebackground=active_bg,
            activeforeground=fg,
            relief=relief,
            bd=bd,
            highlightthickness=1 if variant != "primary" else 0,
            highlightbackground=T.BORDER if variant != "primary" else bg,
            font=T.FONT_BODY_BOLD,
            cursor="hand2",
            padx=14,
            pady=8,
        )
        if width:
            self.btn.configure(width=width)
        self.btn.pack(fill="x")
        self._bg = bg
        self._hover = hover
        self._fg = fg
        self.btn.bind("<Enter>", self._enter)
        self.btn.bind("<Leave>", self._leave)

    def _on_click(self):
        if self._enabled and self.command:
            self.command()

    def _enter(self, _event=None):
        if self._enabled:
            self.btn.configure(bg=self._hover)

    def _leave(self, _event=None):
        if self._enabled:
            self.btn.configure(bg=self._bg)

    def set_enabled(self, enabled: bool):
        self._enabled = enabled
        self.btn.configure(
            state="normal" if enabled else "disabled",
            cursor="hand2" if enabled else "arrow",
            bg=self._bg if enabled else T.BORDER,
            fg=self._fg if enabled else T.TEXT_MUTED,
        )

    def set_text(self, text: str):
        self.btn.configure(text=text)
