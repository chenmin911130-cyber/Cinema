from __future__ import annotations

from datetime import datetime

from database import get_connection
from models.movie import Movie
from models.screening import Screening


class CatalogueError(Exception):
    pass


class CatalogueService:
    def list_movies(self, query: str = "", genre: str = "All", status: str = "All") -> list[dict]:
        conn = get_connection()
        try:
            sql = """SELECT m.*,
                            (SELECT COUNT(*) FROM screenings sc WHERE sc.movie_id=m.id AND sc.status='active') AS screening_count
                     FROM movies m WHERE 1=1"""
            params: list = []
            if query:
                sql += " AND m.title LIKE ?"
                params.append(f"%{query.strip()}%")
            if genre and genre != "All":
                sql += " AND m.genres LIKE ?"
                params.append(f"%{genre}%")
            if status and status != "All":
                sql += " AND m.status=?"
                params.append("active" if status == "Now Showing" else "inactive")
            sql += " ORDER BY m.title"
            return [dict(r) for r in conn.execute(sql, params).fetchall()]
        finally:
            conn.close()

    def save_movie(
        self,
        *,
        movie_id: int | None,
        title: str,
        rating: str,
        duration_mins: int,
        genres: str,
        synopsis: str,
        year: int,
        poster_color: str = "#1F3A4F",
    ) -> Movie:
        title = title.strip()
        genres = genres.strip()
        synopsis = synopsis.strip()
        if not title or not rating or not genres or not synopsis:
            raise CatalogueError("Title, rating, genres and synopsis are required.")
        if duration_mins <= 0:
            raise CatalogueError("Duration must be greater than zero.")

        from poster_assets import generate_poster, poster_filename

        poster_image = poster_filename(title)
        generate_poster(title, rating=rating, genres=genres, year=year)

        conn = get_connection()
        try:
            if movie_id:
                conn.execute(
                    """UPDATE movies
                       SET title=?, rating=?, duration_mins=?, genres=?, synopsis=?, year=?,
                           poster_color=?, poster_image=?
                       WHERE id=?""",
                    (
                        title,
                        rating,
                        duration_mins,
                        genres,
                        synopsis,
                        year,
                        poster_color,
                        poster_image,
                        movie_id,
                    ),
                )
            else:
                cur = conn.execute(
                    """INSERT INTO movies
                       (title, rating, duration_mins, genres, synopsis, year, poster_color, poster_image, status, created_at)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'active', ?)""",
                    (
                        title,
                        rating,
                        duration_mins,
                        genres,
                        synopsis,
                        year,
                        poster_color,
                        poster_image,
                        datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    ),
                )
                movie_id = cur.lastrowid
            conn.commit()
            row = conn.execute("SELECT * FROM movies WHERE id=?", (movie_id,)).fetchone()
            return Movie.from_row(row)
        finally:
            conn.close()

    def set_movie_status(self, movie_id: int, active: bool) -> None:
        conn = get_connection()
        try:
            conn.execute(
                "UPDATE movies SET status=? WHERE id=?",
                ("active" if active else "inactive", movie_id),
            )
            conn.commit()
        finally:
            conn.close()

    def screenings_for_movie(self, movie_id: int) -> list[Screening]:
        conn = get_connection()
        try:
            rows = conn.execute(
                """SELECT sc.*,
                          (SELECT COUNT(*) FROM seats s WHERE s.screening_id=sc.id) AS total_seats,
                          (SELECT COUNT(*) FROM seats s WHERE s.screening_id=sc.id AND s.status='available') AS available_seats,
                          m.title AS movie_title
                   FROM screenings sc
                   JOIN movies m ON m.id=sc.movie_id
                   WHERE sc.movie_id=?
                   ORDER BY sc.screening_date, sc.start_time""",
                (movie_id,),
            ).fetchall()
            return [Screening.from_row(r) for r in rows]
        finally:
            conn.close()

    def save_screening(
        self,
        *,
        screening_id: int | None,
        movie_id: int,
        screening_date: str,
        start_time: str,
        screen_number: int,
        screening_type: str,
        base_price: float,
        rows: int = 10,
        seats_per_row: int = 14,
        status: str = "active",
    ) -> Screening:
        if not screening_date or not start_time:
            raise CatalogueError("Date and start time are required.")
        if screen_number < 1:
            raise CatalogueError("Screen number must be at least 1.")
        if base_price <= 0:
            raise CatalogueError("Base price must be greater than zero.")

        conn = get_connection()
        try:
            if screening_id:
                conn.execute(
                    """UPDATE screenings
                       SET screening_date=?, start_time=?, screen_number=?, screening_type=?,
                           base_price=?, status=?
                       WHERE id=?""",
                    (
                        screening_date,
                        start_time,
                        screen_number,
                        screening_type,
                        base_price,
                        status,
                        screening_id,
                    ),
                )
            else:
                cur = conn.execute(
                    """INSERT INTO screenings
                       (movie_id, screening_date, start_time, screen_number, screening_type,
                        base_price, rows, seats_per_row, status)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                    (
                        movie_id,
                        screening_date,
                        start_time,
                        screen_number,
                        screening_type,
                        base_price,
                        rows,
                        seats_per_row,
                        status,
                    ),
                )
                screening_id = cur.lastrowid
                for r in range(rows):
                    row_label = chr(ord("A") + r)
                    for n in range(1, seats_per_row + 1):
                        seat_type = "wheelchair" if r == rows - 1 and n in (1, 2) else "standard"
                        conn.execute(
                            """INSERT INTO seats (screening_id, row_label, seat_number, seat_type, status)
                               VALUES (?, ?, ?, ?, 'available')""",
                            (screening_id, row_label, n, seat_type),
                        )
            conn.commit()
            row = conn.execute(
                """SELECT sc.*,
                          (SELECT COUNT(*) FROM seats s WHERE s.screening_id=sc.id) AS total_seats,
                          (SELECT COUNT(*) FROM seats s WHERE s.screening_id=sc.id AND s.status='available') AS available_seats,
                          m.title AS movie_title
                   FROM screenings sc JOIN movies m ON m.id=sc.movie_id
                   WHERE sc.id=?""",
                (screening_id,),
            ).fetchone()
            return Screening.from_row(row)
        except Exception as exc:
            conn.rollback()
            raise CatalogueError(str(exc)) from exc
        finally:
            conn.close()

    def delete_screening(self, screening_id: int) -> None:
        conn = get_connection()
        try:
            booked = conn.execute(
                "SELECT COUNT(*) AS c FROM bookings WHERE screening_id=?",
                (screening_id,),
            ).fetchone()["c"]
            if booked:
                conn.execute(
                    "UPDATE screenings SET status='cancelled' WHERE id=?",
                    (screening_id,),
                )
            else:
                conn.execute("DELETE FROM seats WHERE screening_id=?", (screening_id,))
                conn.execute("DELETE FROM screenings WHERE id=?", (screening_id,))
            conn.commit()
        finally:
            conn.close()
