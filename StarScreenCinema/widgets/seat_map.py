from __future__ import annotations

import tkinter as tk
from typing import Callable

import theme as T
from models.seat import Seat


class SeatMap(tk.Frame):
    def __init__(self, master, on_change: Callable[[list[Seat]], None] | None = None, **kwargs):
        super().__init__(master, bg=T.PANEL, **kwargs)
        self.on_change = on_change
        self.seats: list[Seat] = []
        self.selected: dict[int, Seat] = {}
        self.buttons: dict[int, tk.Label] = {}
        self.canvas = tk.Canvas(self, bg=T.PANEL, highlightthickness=0)
        self.scroll = tk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.inner = tk.Frame(self.canvas, bg=T.PANEL)
        self.inner.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")),
        )
        self.canvas.create_window((0, 0), window=self.inner, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scroll.set)
        self.canvas.pack(side="left", fill="both", expand=True)
        self.scroll.pack(side="right", fill="y")

    def load(self, seats: list[Seat], screen_label: str = "Screen"):
        for child in self.inner.winfo_children():
            child.destroy()
        self.seats = seats
        self.selected.clear()
        self.buttons.clear()

        tk.Label(
            self.inner,
            text=f"SCREEN — {screen_label}",
            fg=T.TEXT_SECONDARY,
            bg=T.PANEL,
            font=T.FONT_SMALL_BOLD,
        ).pack(pady=(8, 4))
        tk.Frame(self.inner, bg=T.BORDER, height=4).pack(fill="x", padx=40, pady=(0, 12))

        legend = tk.Frame(self.inner, bg=T.PANEL)
        legend.pack(pady=(0, 10))
        for color, label in (
            (T.BORDER_LIGHT, "Available"),
            (T.GOLD, "Selected"),
            (T.RED, "Reserved"),
            (T.WHEELCHAIR, "Wheelchair"),
        ):
            swatch = tk.Label(legend, width=2, bg=color)
            swatch.pack(side="left", padx=(8, 4))
            tk.Label(legend, text=label, fg=T.TEXT_SECONDARY, bg=T.PANEL, font=T.FONT_SMALL).pack(
                side="left", padx=(0, 8)
            )

        grid = tk.Frame(self.inner, bg=T.PANEL)
        grid.pack(padx=10, pady=8)

        by_row: dict[str, list[Seat]] = {}
        for seat in seats:
            by_row.setdefault(seat.row_label, []).append(seat)

        for row_label, row_seats in by_row.items():
            row_frame = tk.Frame(grid, bg=T.PANEL)
            row_frame.pack(pady=2)
            tk.Label(
                row_frame, text=row_label, width=2, fg=T.TEXT_MUTED, bg=T.PANEL, font=T.FONT_SMALL_BOLD
            ).pack(side="left", padx=(0, 6))
            for seat in row_seats:
                color = self._color_for(seat, selected=False)
                cell = tk.Label(
                    row_frame,
                    text=str(seat.seat_number),
                    width=4,
                    bg=color,
                    fg=T.TEXT if seat.is_available else T.TEXT_MUTED,
                    font=T.FONT_BODY_BOLD,
                    relief="flat",
                    padx=6,
                    pady=10,
                    cursor="hand2" if seat.is_available else "arrow",
                )
                cell.pack(side="left", padx=4, pady=3)
                if seat.is_available:
                    cell.bind("<Button-1>", lambda _e, s=seat: self.toggle(s))
                self.buttons[seat.id] = cell
            tk.Label(
                row_frame, text=row_label, width=2, fg=T.TEXT_MUTED, bg=T.PANEL, font=T.FONT_SMALL_BOLD
            ).pack(side="left", padx=(6, 0))

    def _color_for(self, seat: Seat, selected: bool) -> str:
        if selected:
            return T.GOLD
        if not seat.is_available:
            return T.RED
        if seat.is_wheelchair:
            return T.WHEELCHAIR
        return T.BORDER_LIGHT

    def toggle(self, seat: Seat):
        if not seat.is_available:
            return
        if seat.id in self.selected:
            del self.selected[seat.id]
            self.buttons[seat.id].configure(
                bg=self._color_for(seat, False), fg=T.TEXT
            )
        else:
            self.selected[seat.id] = seat
            self.buttons[seat.id].configure(bg=T.GOLD, fg="#1A1205")
        if self.on_change:
            self.on_change(self.get_selected())

    def get_selected(self) -> list[Seat]:
        return list(self.selected.values())

    def clear_selection(self):
        for seat in list(self.selected.values()):
            self.buttons[seat.id].configure(bg=self._color_for(seat, False), fg=T.TEXT)
        self.selected.clear()
        if self.on_change:
            self.on_change([])
