from __future__ import annotations

import tkinter as tk
from tkinter import simpledialog

import theme as T
from services.catalogue_service import CatalogueError, CatalogueService
from views.base_view import BaseView
from widgets.poster import place_poster
from widgets.themed_button import ThemedButton


class CatalogueView(BaseView):
    title = "Movies Catalogue"

    def __init__(self, master, app, **kwargs):
        super().__init__(master, app, **kwargs)
        self.service = CatalogueService()
        self.movies: list[dict] = []
        self.selected_id: int | None = None
        self._build()

    def _build(self):
        top = tk.Frame(self, bg=T.BG_DEEP)
        top.pack(fill="x", padx=16, pady=(16, 8))
        tk.Label(top, text="Movies Catalogue", fg=T.TEXT, bg=T.BG_DEEP, font=T.FONT_TITLE).pack(side="left")
        ThemedButton(top, "+ Add new movie", command=self._add_movie, variant="primary").pack(side="right")

        controls = tk.Frame(self, bg=T.BG_DEEP)
        controls.pack(fill="x", padx=16, pady=(0, 8))
        self.search = tk.Entry(controls, bg=T.INPUT_BG, fg=T.TEXT, insertbackground=T.TEXT, relief="solid", bd=1, font=T.FONT_BODY)
        self.search.pack(side="left", fill="x", expand=True, ipady=6)
        self.search.bind("<KeyRelease>", lambda _e: self.refresh())
        self.status_var = tk.StringVar(value="All")
        menu = tk.OptionMenu(controls, self.status_var, "All", "Now Showing", "Inactive", command=lambda _v: self.refresh())
        menu.configure(bg=T.PANEL_ALT, fg=T.TEXT, highlightthickness=0)
        menu.pack(side="left", padx=8)

        body = tk.Frame(self, bg=T.BG_DEEP)
        body.pack(fill="both", expand=True, padx=16, pady=(0, 16))
        self.table = tk.Frame(body, bg=T.PANEL)
        self.table.pack(side="left", fill="both", expand=True, padx=(0, 8))
        self.detail = tk.Frame(body, bg=T.PANEL, width=380)
        self.detail.pack(side="right", fill="y")
        self.detail.pack_propagate(False)

    def on_show(self):
        if not self.require_manager():
            self.app.show_view("book")
            return
        self.refresh()

    def refresh(self):
        self.movies = self.service.list_movies(query=self.search.get().strip(), status=self.status_var.get())
        if self.selected_id is None and self.movies:
            self.selected_id = self.movies[0]["id"]
        self._render_table()
        self._render_detail()

    def _render_table(self):
        for child in self.table.winfo_children():
            child.destroy()
        headers = ("Movie", "Genre", "Rating", "Duration", "Status", "Screenings", "")
        for i, h in enumerate(headers):
            tk.Label(self.table, text=h, fg=T.TEXT_MUTED, bg=T.PANEL, font=T.FONT_SMALL_BOLD).grid(
                row=0, column=i, sticky="w", padx=8, pady=8
            )
        for r, movie in enumerate(self.movies, start=1):
            active = movie["id"] == self.selected_id
            bg = T.PANEL_ALT if active else T.PANEL
            title_cell = tk.Frame(self.table, bg=bg)
            title_cell.grid(row=r, column=0, sticky="w", padx=8, pady=5)
            thumb = tk.Frame(title_cell, bg=movie.get("poster_color", T.PANEL), width=42, height=63)
            thumb.pack(side="left")
            thumb.pack_propagate(False)
            place_poster(
                thumb,
                movie["title"],
                width=42,
                height=63,
                bg=movie.get("poster_color", T.PANEL),
            ).pack(fill="both", expand=True)
            title_lbl = tk.Label(
                title_cell, text=movie["title"], fg=T.TEXT, bg=bg, font=T.FONT_SMALL, cursor="hand2", wraplength=180, justify="left"
            )
            title_lbl.pack(side="left", padx=(8, 0))
            title_cell.bind("<Button-1>", lambda _e, mid=movie["id"]: self._select(mid))
            title_lbl.bind("<Button-1>", lambda _e, mid=movie["id"]: self._select(mid))
            values = (
                movie["genres"].replace(",", ", "),
                movie["rating"],
                f"{movie['duration_mins']}m",
                "Now Showing" if movie["status"] == "active" else "Inactive",
                str(movie["screening_count"]),
            )
            for c, value in enumerate(values, start=1):
                color = T.GREEN if c == 4 and movie["status"] == "active" else T.TEXT
                lbl = tk.Label(self.table, text=value, fg=color, bg=bg, font=T.FONT_SMALL, cursor="hand2")
                lbl.grid(row=r, column=c, sticky="w", padx=8, pady=5)
                lbl.bind("<Button-1>", lambda _e, mid=movie["id"]: self._select(mid))
            actions = tk.Frame(self.table, bg=bg)
            actions.grid(row=r, column=6, sticky="e", padx=4)
            tk.Label(actions, text="Edit", fg=T.GOLD, bg=bg, font=T.FONT_SMALL_BOLD, cursor="hand2").pack(side="left", padx=4)
            toggle = "Deactivate" if movie["status"] == "active" else "Activate"
            color = T.RED_SOFT if movie["status"] == "active" else T.GREEN
            tk.Label(actions, text=toggle, fg=color, bg=bg, font=T.FONT_SMALL_BOLD, cursor="hand2").pack(side="left", padx=4)
            actions.winfo_children()[0].bind("<Button-1>", lambda _e, m=movie: self._edit_movie(m))
            actions.winfo_children()[1].bind("<Button-1>", lambda _e, m=movie: self._toggle(m))

    def _render_detail(self):
        for child in self.detail.winfo_children():
            child.destroy()
        movie = next((m for m in self.movies if m["id"] == self.selected_id), None)
        if movie is None:
            tk.Label(self.detail, text="Select a movie", fg=T.TEXT_MUTED, bg=T.PANEL).pack(pady=40)
            return
        poster = tk.Frame(self.detail, bg=movie.get("poster_color", T.PANEL), width=180, height=270)
        poster.pack(anchor="w", padx=14, pady=(14, 8))
        poster.pack_propagate(False)
        place_poster(
            poster,
            movie["title"],
            width=180,
            height=270,
            bg=movie.get("poster_color", T.PANEL),
        ).pack(fill="both", expand=True)
        tk.Label(self.detail, text=movie["title"], fg=T.TEXT, bg=T.PANEL, font=T.FONT_H2).pack(anchor="w", padx=14, pady=(0, 4))
        tk.Label(
            self.detail,
            text=f"{movie['rating']} · {movie['genres']} · {movie['duration_mins']} mins · {movie['year']}",
            fg=T.TEXT_SECONDARY,
            bg=T.PANEL,
            font=T.FONT_SMALL,
            wraplength=340,
            justify="left",
        ).pack(anchor="w", padx=14)
        tk.Label(
            self.detail, text=movie["synopsis"], fg=T.TEXT_MUTED, bg=T.PANEL, font=T.FONT_SMALL, wraplength=340, justify="left"
        ).pack(anchor="w", padx=14, pady=8)

        head = tk.Frame(self.detail, bg=T.PANEL)
        head.pack(fill="x", padx=14, pady=(8, 4))
        tk.Label(head, text="Manage screenings", fg=T.TEXT, bg=T.PANEL, font=T.FONT_H3).pack(side="left")
        tk.Label(head, text="+ Add screening", fg=T.GOLD, bg=T.PANEL, font=T.FONT_SMALL_BOLD, cursor="hand2").pack(side="right")
        head.winfo_children()[1].bind("<Button-1>", lambda _e: self._add_screening(movie["id"]))

        screenings = self.service.screenings_for_movie(movie["id"])
        list_frame = tk.Frame(self.detail, bg=T.PANEL)
        list_frame.pack(fill="both", expand=True, padx=10, pady=4)
        for sc in screenings:
            row = tk.Frame(list_frame, bg=T.PANEL_ALT, highlightbackground=T.BORDER, highlightthickness=1)
            row.pack(fill="x", pady=3)
            tk.Label(
                row,
                text=f"{sc.screening_date} {sc.time_label}\n{sc.screen_label} · {sc.screening_type} · {sc.available_seats}/{sc.total_seats} · ${sc.base_price:.2f}",
                fg=T.TEXT,
                bg=T.PANEL_ALT,
                font=T.FONT_SMALL,
                justify="left",
            ).pack(side="left", padx=8, pady=6)
            tk.Label(row, text="Edit", fg=T.GOLD, bg=T.PANEL_ALT, font=T.FONT_SMALL_BOLD, cursor="hand2").pack(side="right", padx=4)
            tk.Label(row, text="Delete", fg=T.RED_SOFT, bg=T.PANEL_ALT, font=T.FONT_SMALL_BOLD, cursor="hand2").pack(side="right", padx=4)
            row.winfo_children()[1].bind("<Button-1>", lambda _e, s=sc: self._edit_screening(movie["id"], s))
            row.winfo_children()[2].bind("<Button-1>", lambda _e, s=sc: self._delete_screening(s.id))

    def _select(self, movie_id: int):
        self.selected_id = movie_id
        self.refresh()

    def _add_movie(self):
        data = self._prompt_movie()
        if not data:
            return
        try:
            movie = self.service.save_movie(movie_id=None, **data)
            self.selected_id = movie.id
            self.info(f"Added {movie.title}.")
            self.refresh()
        except CatalogueError as exc:
            self.error(str(exc))

    def _edit_movie(self, movie: dict):
        data = self._prompt_movie(movie)
        if not data:
            return
        try:
            self.service.save_movie(movie_id=movie["id"], **data)
            self.info("Movie updated.")
            self.refresh()
        except CatalogueError as exc:
            self.error(str(exc))

    def _prompt_movie(self, existing: dict | None = None) -> dict | None:
        title = simpledialog.askstring("Movie", "Title:", initialvalue=existing["title"] if existing else "", parent=self)
        if title is None:
            return None
        rating = simpledialog.askstring("Movie", "Rating (G/PG/PG-13/R):", initialvalue=existing["rating"] if existing else "PG-13", parent=self)
        if rating is None:
            return None
        duration = simpledialog.askinteger("Movie", "Duration (minutes):", initialvalue=existing["duration_mins"] if existing else 120, parent=self)
        if duration is None:
            return None
        genres = simpledialog.askstring("Movie", "Genres (comma-separated):", initialvalue=existing["genres"] if existing else "Drama", parent=self)
        if genres is None:
            return None
        year = simpledialog.askinteger("Movie", "Year:", initialvalue=existing["year"] if existing else 2025, parent=self)
        if year is None:
            return None
        synopsis = simpledialog.askstring("Movie", "Synopsis:", initialvalue=existing["synopsis"] if existing else "", parent=self)
        if synopsis is None:
            return None
        return {
            "title": title,
            "rating": rating,
            "duration_mins": duration,
            "genres": genres,
            "year": year,
            "synopsis": synopsis,
            "poster_color": existing["poster_color"] if existing else "#1F3A4F",
        }

    def _toggle(self, movie: dict):
        active = movie["status"] != "active"
        self.service.set_movie_status(movie["id"], active)
        self.info("Movie activated." if active else "Movie deactivated and hidden from cashier browsing.")
        self.refresh()

    def _add_screening(self, movie_id: int):
        data = self._prompt_screening()
        if not data:
            return
        try:
            self.service.save_screening(screening_id=None, movie_id=movie_id, **data)
            self.info("Screening added.")
            self.refresh()
        except CatalogueError as exc:
            self.error(str(exc))

    def _edit_screening(self, movie_id: int, screening):
        data = self._prompt_screening(screening)
        if not data:
            return
        try:
            self.service.save_screening(screening_id=screening.id, movie_id=movie_id, **data)
            self.info("Screening updated.")
            self.refresh()
        except CatalogueError as exc:
            self.error(str(exc))

    def _prompt_screening(self, existing=None) -> dict | None:
        screening_date = simpledialog.askstring(
            "Screening", "Date (YYYY-MM-DD):",
            initialvalue=existing.screening_date if existing else "",
            parent=self,
        )
        if screening_date is None:
            return None
        start_time = simpledialog.askstring(
            "Screening", "Start time (HH:MM 24h):",
            initialvalue=existing.start_time if existing else "19:30",
            parent=self,
        )
        if start_time is None:
            return None
        screen_number = simpledialog.askinteger(
            "Screening", "Screen number:",
            initialvalue=existing.screen_number if existing else 1,
            parent=self,
        )
        if screen_number is None:
            return None
        screening_type = simpledialog.askstring(
            "Screening", "Type (2D/Premium/IMAX):",
            initialvalue=existing.screening_type if existing else "2D",
            parent=self,
        )
        if screening_type is None:
            return None
        base_price = simpledialog.askfloat(
            "Screening", "Base ticket price:",
            initialvalue=existing.base_price if existing else 14.0,
            parent=self,
        )
        if base_price is None:
            return None
        return {
            "screening_date": screening_date,
            "start_time": start_time,
            "screen_number": screen_number,
            "screening_type": screening_type,
            "base_price": base_price,
        }

    def _delete_screening(self, screening_id: int):
        if not self.confirm("Delete or cancel this screening?"):
            return
        self.service.delete_screening(screening_id)
        self.refresh()
