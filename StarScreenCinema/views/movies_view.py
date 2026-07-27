from __future__ import annotations

import tkinter as tk
from datetime import date, datetime

import theme as T
from models.movie import Movie
from models.screening import Screening
from services.booking_service import BookingService
from views.base_view import BaseView
from widgets.poster import place_poster
from widgets.themed_button import ThemedButton

GENRES = ["All", "Action", "Drama", "Horror", "Kids", "Romance", "Thriller"]


class MoviesView(BaseView):
    title = "Movies"

    def __init__(self, master, app, **kwargs):
        super().__init__(master, app, **kwargs)
        self.service = BookingService()
        self.movies: list[Movie] = []
        self.selected_movie: Movie | None = None
        self.selected_date: str | None = None
        self.selected_screening: Screening | None = None
        self.genre = "All"
        self._build()

    def _build(self):
        left = tk.Frame(self, bg=T.BG_DEEP)
        left.pack(side="left", fill="both", expand=True, padx=(16, 8), pady=16)

        tk.Label(left, text="Movies", fg=T.TEXT, bg=T.BG_DEEP, font=T.FONT_TITLE).pack(anchor="w")
        self.search = tk.Entry(
            left,
            bg=T.INPUT_BG,
            fg=T.TEXT,
            insertbackground=T.TEXT,
            relief="solid",
            bd=1,
            highlightthickness=1,
            highlightbackground=T.BORDER,
            font=T.FONT_BODY,
        )
        self.search.pack(fill="x", ipady=7, pady=(10, 10))
        self.search.insert(0, "Search movies...")
        self.search.bind("<FocusIn>", self._clear_placeholder)
        self.search.bind("<KeyRelease>", lambda _e: self.refresh())

        filters = tk.Frame(left, bg=T.BG_DEEP)
        filters.pack(fill="x", pady=(0, 10))
        self.genre_buttons = {}
        for genre in GENRES:
            btn = tk.Label(
                filters,
                text=genre,
                fg=T.TEXT_SECONDARY,
                bg=T.PANEL,
                font=T.FONT_SMALL_BOLD,
                padx=10,
                pady=6,
                cursor="hand2",
            )
            btn.pack(side="left", padx=(0, 6))
            btn.bind("<Button-1>", lambda _e, g=genre: self._set_genre(g))
            self.genre_buttons[genre] = btn
        self._set_genre("All", refresh=False)

        canvas = tk.Canvas(left, bg=T.BG_DEEP, highlightthickness=0)
        scroll = tk.Scrollbar(left, orient="vertical", command=canvas.yview)
        self.grid = tk.Frame(canvas, bg=T.BG_DEEP)
        self.grid.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=self.grid, anchor="nw")
        canvas.configure(yscrollcommand=scroll.set)
        canvas.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

        self.detail = tk.Frame(self, bg=T.PANEL, width=380)
        self.detail.pack(side="right", fill="y", padx=(8, 16), pady=16)
        self.detail.pack_propagate(False)
        self._render_detail()

    def _clear_placeholder(self, _event=None):
        if self.search.get() == "Search movies...":
            self.search.delete(0, "end")

    def _set_genre(self, genre: str, refresh: bool = True):
        self.genre = genre
        for g, btn in self.genre_buttons.items():
            active = g == genre
            btn.configure(bg=T.GOLD if active else T.PANEL, fg="#1A1205" if active else T.TEXT_SECONDARY)
        if refresh:
            self.refresh()

    def on_show(self):
        self.refresh()

    def refresh(self):
        query = self.search.get().strip()
        if query == "Search movies...":
            query = ""
        self.movies = self.service.list_movies(query=query, genre=self.genre)
        for child in self.grid.winfo_children():
            child.destroy()
        if not self.movies:
            tk.Label(self.grid, text="No movies found.", fg=T.TEXT_MUTED, bg=T.BG_DEEP).pack(pady=20)
            return
        if self.selected_movie is None or all(m.id != self.selected_movie.id for m in self.movies):
            self.selected_movie = self.movies[0]
            self.selected_date = None
            self.selected_screening = None
        cols = 3
        for idx, movie in enumerate(self.movies):
            r, c = divmod(idx, cols)
            card = self._movie_card(self.grid, movie)
            card.grid(row=r, column=c, padx=8, pady=8, sticky="nsew")
        self._render_detail()

    def _movie_card(self, parent, movie: Movie) -> tk.Frame:
        selected = self.selected_movie and self.selected_movie.id == movie.id
        card = tk.Frame(
            parent,
            bg=T.PANEL,
            highlightbackground=T.GOLD if selected else T.BORDER,
            highlightthickness=2 if selected else 1,
            cursor="hand2",
            width=160,
            height=300,
        )
        poster = tk.Frame(card, bg=movie.poster_color, width=160, height=240)
        poster.pack(fill="x")
        poster.pack_propagate(False)
        poster_label = place_poster(poster, movie.title, width=160, height=240, bg=movie.poster_color)
        poster_label.pack(fill="both", expand=True)
        body = tk.Frame(card, bg=T.PANEL)
        body.pack(fill="both", expand=True, padx=10, pady=8)
        tk.Label(body, text=movie.title, fg=T.TEXT, bg=T.PANEL, font=T.FONT_BODY_BOLD, wraplength=140, justify="left").pack(anchor="w")
        tk.Label(
            body,
            text=f"{movie.rating}  ·  {movie.duration_label}",
            fg=T.TEXT_SECONDARY,
            bg=T.PANEL,
            font=T.FONT_SMALL,
        ).pack(anchor="w", pady=(4, 0))
        tk.Label(
            body, text=movie.genres.replace(",", ", "), fg=T.TEXT_MUTED, bg=T.PANEL, font=T.FONT_SMALL, wraplength=140, justify="left"
        ).pack(anchor="w", pady=(2, 0))
        for w in (card, poster, poster_label, body):
            w.bind("<Button-1>", lambda _e, m=movie: self._select_movie(m))
        for child in body.winfo_children():
            child.bind("<Button-1>", lambda _e, m=movie: self._select_movie(m))
        return card

    def _select_movie(self, movie: Movie):
        self.selected_movie = movie
        self.selected_date = None
        self.selected_screening = None
        self.refresh()

    def _render_detail(self):
        for child in self.detail.winfo_children():
            child.destroy()
        movie = self.selected_movie
        if movie is None:
            tk.Label(self.detail, text="Select a movie", fg=T.TEXT_MUTED, bg=T.PANEL).pack(pady=40)
            return

        poster = tk.Frame(self.detail, bg=movie.poster_color, width=200, height=300)
        poster.pack(padx=16, pady=(16, 10), anchor="w")
        poster.pack_propagate(False)
        place_poster(poster, movie.title, width=200, height=300, bg=movie.poster_color).pack(
            fill="both", expand=True
        )
        tk.Label(self.detail, text=movie.title, fg=T.TEXT, bg=T.PANEL, font=T.FONT_H2).pack(
            anchor="w", padx=16
        )
        tk.Label(
            self.detail,
            text=f"{movie.rating}  ·  {movie.duration_label}  ·  {movie.year}",
            fg=T.TEXT_SECONDARY,
            bg=T.PANEL,
            font=T.FONT_SMALL,
        ).pack(anchor="w", padx=16, pady=(4, 6))
        tk.Label(
            self.detail,
            text=movie.synopsis,
            fg=T.TEXT_SECONDARY,
            bg=T.PANEL,
            font=T.FONT_SMALL,
            wraplength=330,
            justify="left",
        ).pack(anchor="w", padx=16, pady=(0, 12))

        tk.Label(self.detail, text="Select a screening", fg=T.TEXT, bg=T.PANEL, font=T.FONT_H3).pack(
            anchor="w", padx=16, pady=(4, 8)
        )

        dates = self.service.dates_for_movie(movie.id)
        if not dates:
            tk.Label(self.detail, text="No screenings available.", fg=T.TEXT_MUTED, bg=T.PANEL).pack(
                padx=16
            )
            return
        if self.selected_date not in dates:
            self.selected_date = dates[0]

        date_row = tk.Frame(self.detail, bg=T.PANEL)
        date_row.pack(fill="x", padx=12, pady=(0, 8))
        for d in dates[:7]:
            label = self._date_label(d)
            active = d == self.selected_date
            chip = tk.Label(
                date_row,
                text=label,
                fg="#1A1205" if active else T.TEXT_SECONDARY,
                bg=T.GOLD if active else T.PANEL_ALT,
                font=T.FONT_SMALL_BOLD,
                padx=8,
                pady=6,
                cursor="hand2",
            )
            chip.pack(side="left", padx=3)
            chip.bind("<Button-1>", lambda _e, dd=d: self._select_date(dd))

        list_frame = tk.Frame(self.detail, bg=T.PANEL)
        list_frame.pack(fill="both", expand=True, padx=12, pady=4)
        screenings = self.service.screenings_for(movie.id, self.selected_date)
        if self.selected_screening is None and screenings:
            self.selected_screening = screenings[0]
        for sc in screenings:
            active = self.selected_screening and self.selected_screening.id == sc.id
            row = tk.Frame(
                list_frame,
                bg=T.PANEL_ALT,
                highlightbackground=T.GOLD if active else T.BORDER,
                highlightthickness=1,
                cursor="hand2",
            )
            row.pack(fill="x", pady=4)
            tk.Label(row, text=sc.time_label, fg=T.TEXT, bg=T.PANEL_ALT, font=T.FONT_BODY_BOLD).pack(
                side="left", padx=10, pady=8
            )
            tk.Label(row, text=sc.screen_label, fg=T.TEXT_SECONDARY, bg=T.PANEL_ALT, font=T.FONT_SMALL).pack(
                side="left"
            )
            tk.Label(row, text=sc.screening_type, fg=T.BLUE_ACCENT, bg=T.PANEL_ALT, font=T.FONT_SMALL_BOLD).pack(
                side="left", padx=10
            )
            tk.Label(
                row,
                text=f"{sc.available_seats} seats",
                fg=T.TEXT_MUTED,
                bg=T.PANEL_ALT,
                font=T.FONT_SMALL,
            ).pack(side="right", padx=10)
            row.bind("<Button-1>", lambda _e, s=sc: self._select_screening(s))
            for child in row.winfo_children():
                child.bind("<Button-1>", lambda _e, s=sc: self._select_screening(s))

        ThemedButton(
            self.detail, "Select seats", command=self._go_booking, variant="primary"
        ).pack(fill="x", padx=16, pady=16, side="bottom")

    def _date_label(self, iso: str) -> str:
        d = date.fromisoformat(iso)
        prefix = "Today" if d == date.today() else d.strftime("%a")
        return f"{prefix}\n{d.strftime('%b %d')}"

    def _select_date(self, iso: str):
        self.selected_date = iso
        self.selected_screening = None
        self._render_detail()

    def _select_screening(self, screening: Screening):
        self.selected_screening = screening
        self._render_detail()

    def _go_booking(self):
        if not self.selected_screening:
            self.warn("Please select a screening first.")
            return
        self.app.start_booking(self.selected_movie, self.selected_screening)
