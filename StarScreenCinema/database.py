"""SQLite connection helpers, schema bootstrap and seed data."""

from __future__ import annotations

import hashlib
import sqlite3
from datetime import date, datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DB_PATH = ROOT / "starscreen.db"
SCHEMA_PATH = ROOT / "schema.sql"


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def get_connection(db_path: Path | str | None = None) -> sqlite3.Connection:
    path = Path(db_path) if db_path else DB_PATH
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def initialize_database(db_path: Path | str | None = None, force_seed: bool = False) -> Path:
    path = Path(db_path) if db_path else DB_PATH
    schema = SCHEMA_PATH.read_text(encoding="utf-8")
    conn = get_connection(path)
    try:
        conn.executescript(schema)
        _ensure_poster_column(conn)
        count = conn.execute("SELECT COUNT(*) AS c FROM staff").fetchone()["c"]
        if force_seed or count == 0:
            _seed(conn)
        _sync_movie_posters(conn)
        conn.commit()
    finally:
        conn.close()
    return path


def _ensure_poster_column(conn: sqlite3.Connection) -> None:
    cols = {row["name"] for row in conn.execute("PRAGMA table_info(movies)").fetchall()}
    if "poster_image" not in cols:
        conn.execute("ALTER TABLE movies ADD COLUMN poster_image TEXT NOT NULL DEFAULT ''")


def _sync_movie_posters(conn: sqlite3.Connection) -> None:
    from poster_assets import ensure_all_posters, poster_filename

    movies = conn.execute(
        "SELECT id, title, rating, genres, year, poster_image FROM movies"
    ).fetchall()
    if not movies:
        ensure_all_posters()
        return
    ensure_all_posters(
        [(m["title"], m["rating"], m["genres"], int(m["year"])) for m in movies]
    )
    for movie in movies:
        filename = movie["poster_image"] or poster_filename(movie["title"])
        conn.execute(
            "UPDATE movies SET poster_image=? WHERE id=?",
            (filename, movie["id"]),
        )


def _seed(conn: sqlite3.Connection) -> None:
    today = date.today()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    staff = [
        ("alex", hash_password("cashier123"), "Alex Chen", "cashier"),
        ("priya", hash_password("manager123"), "Priya Shah", "manager"),
        ("jordan", hash_password("cashier123"), "Jordan Lee", "cashier"),
    ]
    conn.executemany(
        "INSERT INTO staff (username, password_hash, display_name, role) VALUES (?, ?, ?, ?)",
        staff,
    )

    customers = [
        ("SSCM-0005478", "Mia", "Patel", "mia.patel@email.com", "(555) 123-4567",
         "1992-05-12", "123 Maple Street, Auckland", "Gold Member", 1140.0, "2024-03-18"),
        ("SSCM-0004102", "James", "Diaz", "james.diaz@email.com", "(555) 234-5678",
         "1988-11-03", "88 Queen Street, Auckland", "Silver Member", 620.0, "2024-06-02"),
        ("SSCM-0003301", "Sophia", "Lee", "sophia.lee@email.com", "(555) 345-6789",
         "1995-02-20", "14 Beach Road, Auckland", "Regular Member", 180.0, "2025-01-12"),
        ("SSCM-0002908", "Robert", "White", "robert.white@email.com", "(555) 456-7890",
         "1979-09-14", "5 Harbour View, Auckland", "Guest", 0.0, "2025-07-01"),
        ("SSCM-0005110", "Aisha", "Hassan", "aisha.hassan@email.com", "(555) 567-8901",
         "1991-07-08", "220 Dominion Road, Auckland", "Silver Member", 780.0, "2024-08-21"),
        ("SSCM-0001888", "Noah", "Kim", "noah.kim@email.com", "(555) 678-9012",
         "2000-01-30", "9 Karangahape Road, Auckland", "Regular Member", 95.0, "2025-03-05"),
        ("SSCM-0006022", "Elena", "Rossi", "elena.rossi@email.com", "(555) 789-0123",
         "1986-04-17", "77 Ponsonby Road, Auckland", "Gold Member", 1320.0, "2023-11-09"),
        ("SSCM-0002210", "Liam", "Brown", "liam.brown@email.com", "(555) 890-1234",
         "1998-12-01", "31 Mount Eden Road, Auckland", "Guest", 0.0, "2025-07-20"),
    ]
    conn.executemany(
        """INSERT INTO customers
           (member_code, first_name, last_name, email, phone, date_of_birth, address, tier, points, joined_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        customers,
    )

    history = [
        (1, "enrolled", "Account created as Regular Member", 100, "2024-03-18 10:00:00"),
        (1, "upgrade", "Upgraded to Silver Member at 500 points", 0, "2024-08-02 15:20:00"),
        (1, "upgrade", "Upgraded to Gold Member at 1,000 points", 0, "2025-01-10 18:05:00"),
        (1, "points", "Earned points for booking ORD-87904 (Eclipse)", 140, "2025-04-15 19:10:00"),
        (1, "tier_check", "Tier maintained (Gold Member)", 0, "2025-04-18 09:00:00"),
        (1, "points", "Earned points for booking ORD-88712 (Kingdom of Stars)", 96, "2025-05-20 20:30:00"),
        (2, "enrolled", "Account created as Regular Member", 50, "2024-06-02 11:00:00"),
        (2, "upgrade", "Upgraded to Silver Member at 500 points", 0, "2025-02-14 16:40:00"),
        (3, "enrolled", "Account created as Regular Member", 20, "2025-01-12 12:15:00"),
        (5, "enrolled", "Account created as Regular Member", 40, "2024-08-21 13:00:00"),
        (5, "upgrade", "Upgraded to Silver Member at 500 points", 0, "2025-03-01 10:20:00"),
        (7, "enrolled", "Account created as Regular Member", 100, "2023-11-09 09:30:00"),
        (7, "upgrade", "Upgraded to Gold Member at 1,000 points", 0, "2024-09-22 17:45:00"),
    ]
    conn.executemany(
        """INSERT INTO membership_history (customer_id, event_type, detail, points_delta, created_at)
           VALUES (?, ?, ?, ?, ?)""",
        history,
    )

    movies = [
        ("The Last Horizon", "PG-13", 138, "Adventure,Drama",
         "An explorer races across a dying planet to recover a lost star map before darkness falls forever.",
         2025, "#1B3A5A"),
        ("Shadow Protocol", "R", 126, "Action,Thriller",
         "A covert agent uncovers a conspiracy that could rewrite every alliance on Earth.",
         2025, "#3A1B2E"),
        ("Heartstrings", "PG", 112, "Romance,Drama",
         "Two musicians reconnect in Auckland and discover the song they never finished.",
         2024, "#4A2A3A"),
        ("Wild Territory", "PG", 98, "Kids,Adventure",
         "A junior ranger and her clever companion protect a secret valley from developers.",
         2025, "#2E4A2A"),
        ("The Midnight Curse", "R", 104, "Horror,Thriller",
         "A coastal town wakes each night to a curse that remembers every broken promise.",
         2025, "#2A1B3A"),
        ("Timebound", "PG-13", 121, "Thriller,Drama",
         "A physicist trapped in a 24-hour loop must choose which version of herself survives.",
         2025, "#1B2E4A"),
        ("Neon City", "PG-13", 118, "Action,Thriller",
         "Street racers and cyber detectives collide under rain-soaked neon skies.",
         2024, "#3A2040"),
        ("Love in Paris", "PG", 109, "Romance",
         "A pastry chef and a travel writer fall in love one postcard at a time.",
         2024, "#4A3040"),
        ("Eclipse", "PG-13", 130, "Adventure,Drama",
         "During a rare solar eclipse, strangers on a train share one unforgettable journey.",
         2024, "#203040"),
        ("Kingdom of Stars", "PG", 102, "Kids,Adventure",
         "A young astronomer charts a path through a kingdom built entirely of constellations.",
         2025, "#24384A"),
    ]
    from poster_assets import poster_filename

    for title, rating, mins, genres, synopsis, year, color in movies:
        conn.execute(
            """INSERT INTO movies
               (title, rating, duration_mins, genres, synopsis, year, poster_color, poster_image, status, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'active', ?)""",
            (title, rating, mins, genres, synopsis, year, color, poster_filename(title), now),
        )

    # Generate screenings for today and next 6 days
    movie_rows = conn.execute("SELECT id, title FROM movies WHERE status='active'").fetchall()
    times = ["12:00", "14:45", "17:00", "19:30", "21:45"]
    types = ["2D", "2D", "Premium", "IMAX", "2D"]
    prices = {"2D": 14.0, "Premium": 18.0, "IMAX": 22.0}
    screening_ids: list[int] = []

    for day_offset in range(7):
        d = today + timedelta(days=day_offset)
        date_str = d.isoformat()
        for idx, movie in enumerate(movie_rows):
            # Walk a 5-screen x 5-time grid so each seed slot is unique per day.
            slot = (idx + day_offset) % (5 * len(times))
            screen = (slot % 5) + 1
            t_index = slot // 5
            stype = types[t_index % len(types)]
            rows, cols = (10, 14) if stype != "IMAX" else (10, 16)
            cur = conn.execute(
                """INSERT INTO screenings
                   (movie_id, screening_date, start_time, screen_number, screening_type, base_price, rows, seats_per_row, status)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'active')""",
                (movie["id"], date_str, times[t_index], screen, stype, prices[stype], rows, cols),
            )
            screening_ids.append(cur.lastrowid)

    # Create seats for every screening
    for sid in screening_ids:
        s = conn.execute(
            "SELECT rows, seats_per_row FROM screenings WHERE id=?", (sid,)
        ).fetchone()
        for r in range(s["rows"]):
            row_label = chr(ord("A") + r)
            for n in range(1, s["seats_per_row"] + 1):
                seat_type = "wheelchair" if r == s["rows"] - 1 and n in (1, 2) else "standard"
                conn.execute(
                    """INSERT INTO seats (screening_id, row_label, seat_number, seat_type, status)
                       VALUES (?, ?, ?, ?, 'available')""",
                    (sid, row_label, n, seat_type),
                )

    vouchers = [
        ("STAR50", 50.0),
        ("STAR100", 100.0),
        ("WELCOME25", 25.0),
    ]
    conn.executemany(
        "INSERT INTO vouchers (code, balance, active) VALUES (?, ?, 1)",
        vouchers,
    )

    # Seed historical bookings for reports (past week)
    alex_id = conn.execute("SELECT id FROM staff WHERE username='alex'").fetchone()["id"]
    priya_id = conn.execute("SELECT id FROM staff WHERE username='priya'").fetchone()["id"]
    custs = conn.execute("SELECT id, tier, points FROM customers").fetchall()

    receipt_seq = 1000
    for day_offset in range(1, 8):
        d = today - timedelta(days=day_offset)
        date_str = d.isoformat()
        day_screenings = conn.execute(
            """SELECT sc.id, sc.base_price, sc.movie_id
               FROM screenings sc
               WHERE sc.screening_date=? LIMIT 4""",
            ((today - timedelta(days=max(0, day_offset - 3))).isoformat(),),
        ).fetchall()
        # Use any existing screenings close to today for seat reservation simulation
        any_screenings = conn.execute(
            "SELECT id, base_price FROM screenings ORDER BY id LIMIT 20"
        ).fetchall()
        for i, cust in enumerate(custs[:6]):
            sc = any_screenings[(day_offset + i) % len(any_screenings)]
            seats = conn.execute(
                """SELECT id, row_label, seat_number FROM seats
                   WHERE screening_id=? AND status='available' LIMIT 2""",
                (sc["id"],),
            ).fetchall()
            if len(seats) < 2:
                continue
            subtotal = sc["base_price"] * 2
            rate = {"Guest": 0.0, "Regular Member": 0.10, "Silver Member": 0.20, "Gold Member": 0.30}[cust["tier"]]
            discount = round(subtotal * rate, 2)
            after = round(subtotal - discount, 2)
            gst = round(after * 0.15, 2)
            total = round(after + gst, 2)
            points_rate = {"Guest": 0.0, "Regular Member": 1.0, "Silver Member": 1.5, "Gold Member": 2.0}[cust["tier"]]
            points = round(total * points_rate)
            labels = ", ".join(f"{s['row_label']}{s['seat_number']}" for s in seats)
            receipt_seq += 1
            receipt = f"SC{d.strftime('%y%m%d')}-{receipt_seq:06d}"
            staff_id = alex_id if i % 2 == 0 else priya_id
            created = f"{date_str} {14 + (i % 6):02d}:{(i * 7) % 60:02d}:00"
            cur = conn.execute(
                """INSERT INTO bookings
                   (receipt_number, customer_id, screening_id, staff_id, seat_labels, ticket_count,
                    subtotal, discount_amount, discount_rate, gst_amount, total, points_earned,
                    tier_at_purchase, created_at)
                   VALUES (?, ?, ?, ?, ?, 2, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (receipt, cust["id"], sc["id"], staff_id, labels, subtotal, discount, rate,
                 gst, total, points, cust["tier"], created),
            )
            booking_id = cur.lastrowid
            for seat in seats:
                conn.execute("UPDATE seats SET status='reserved' WHERE id=?", (seat["id"],))
                conn.execute(
                    "INSERT INTO booking_seats (booking_id, seat_id) VALUES (?, ?)",
                    (booking_id, seat["id"]),
                )
            method = ["Card", "Cash", "Voucher"][i % 3]
            conn.execute(
                """INSERT INTO payments
                   (booking_id, method, amount, tendered, change_due, reference, voucher_code, created_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    booking_id,
                    method,
                    total,
                    total + 5 if method == "Cash" else None,
                    5.0 if method == "Cash" else None,
                    f"AUTH{(receipt_seq % 900000) + 100000}" if method == "Card" else None,
                    "STAR50" if method == "Voucher" else None,
                    created,
                ),
            )
