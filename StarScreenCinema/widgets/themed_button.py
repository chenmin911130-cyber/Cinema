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
        self._width = width

        self.btn = tk.Button(
            self,
            text=text,
            command=self._on_click,
            font=T.FONT_BODY_BOLD,
            cursor="hand2",
            padx=14,
            pady=8,
        )
        if width:
            self.btn.configure(width=width)
        self.btn.pack(fill="x")
        self.btn.bind("<Enter>", self._enter)
        self.btn.bind("<Leave>", self._leave)
        self.set_variant(variant)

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

    def set_variant(self, variant: str):
        self.variant = variant
        if variant == "primary":
            bg, fg, hover, active_bg = T.GOLD, "#1A1205", T.GOLD_HOVER, T.GOLD_DIM
            relief = "flat"
            bd = 0
            highlightthickness = 0
            highlightbackground = bg
        elif variant == "danger":
            bg, fg, hover, active_bg = T.PANEL, T.RED_SOFT, "#1A2735", T.PANEL
            relief = "solid"
            bd = 1
            highlightthickness = 1
            highlightbackground = T.BORDER
        else:
            bg, fg, hover, active_bg = T.PANEL, T.TEXT, T.PANEL_ALT, T.PANEL
            relief = "solid"
            bd = 1
            highlightthickness = 1
            highlightbackground = T.BORDER
        self._bg = bg
        self._hover = hover
        self._fg = fg
        self.btn.configure(
            bg=bg,
            fg=fg,
            activebackground=active_bg,
            activeforeground=fg,
            relief=relief,
            bd=bd,
            highlightthickness=highlightthickness,
            highlightbackground=highlightbackground,
        )

    def configure(self, cnf=None, **kwargs):
        if cnf is None:
            cnf = {}
        cnf = {**cnf, **kwargs}
        if "variant" in cnf:
            self.set_variant(cnf.pop("variant"))
        if "text" in cnf:
            self.set_text(cnf.pop("text"))
        if cnf:
            return super().configure(cnf)
        return None
