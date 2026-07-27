from __future__ import annotations

import tkinter as tk
from tkinter import messagebox

import theme as T


class BaseView(tk.Frame):
    title = ""

    def __init__(self, master, app, **kwargs):
        super().__init__(master, bg=T.BG_DEEP, **kwargs)
        self.app = app

    def on_show(self):
        """Called whenever the view becomes visible."""

    def info(self, message: str, title: str = "StarScreen"):
        messagebox.showinfo(title, message, parent=self.winfo_toplevel())

    def warn(self, message: str, title: str = "StarScreen"):
        messagebox.showwarning(title, message, parent=self.winfo_toplevel())

    def error(self, message: str, title: str = "StarScreen"):
        messagebox.showerror(title, message, parent=self.winfo_toplevel())

    def confirm(self, message: str, title: str = "Confirm") -> bool:
        return messagebox.askyesno(title, message, parent=self.winfo_toplevel())

    def require_manager(self) -> bool:
        staff = self.app.current_staff
        if staff is None or not staff.is_manager:
            self.warn("Manager access is required for this feature.")
            return False
        return True
