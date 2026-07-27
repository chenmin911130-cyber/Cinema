from __future__ import annotations

import random
from datetime import datetime

from database import get_connection
from models.booking import BookingResult
from models.customer import Customer
from models.movie import Movie
from models.screening import Screening
from models.seat import Seat
from services.membership_service import MembershipService
from services.pricing_service import PricingService


class BookingError(Exception):
    pass


class BookingService:
    def __init__(self) -> None:
        self.pricing = PricingService()
        self.membership = MembershipService()

    def list_movies(self, query: str = "", genre: str = "All", include_inactive: bool = False) -> list[Movie]:
        conn = get_connection()
        try:
            sql = "SELECT * FROM movies WHERE 1=1"
            params: list = []
            if not include_inactive:
                sql += " AND status='active'"
            if query:
                sql += " AND title LIKE ?"
                params.append(f"%{query.strip()}%")
            if genre and genre != "All":
                sql += " AND genres LIKE ?"
                params.append(f"%{genre}%")
            sql += " ORDER BY title"
            return [Movie.from_row(r) for r in conn.execute(sql, params).fetchall()]
        finally:
            conn.close()

    def get_movie(self, movie_id: int) -> Movie | None:
        conn = get_connection()
        try:
            row = conn.execute("SELECT * FROM movies WHERE id=?", (movie_id,)).fetchone()
            return Movie.from_row(row) if row else None
        finally:
            conn.close()

    def dates_for_movie(self, movie_id: int) -> list[str]:
        conn = get_connection()
        try:
            rows = conn.execute(
                """SELECT DISTINCT screening_date FROM screenings
                   WHERE movie_id=? AND status='active'
                   ORDER BY screening_date""",
                (movie_id,),
            ).fetchall()
            return [r["screening_date"] for r in rows]
        finally:
            conn.close()

    def screenings_for(self, movie_id: int, screening_date: str) -> list[Screening]:
        conn = get_connection()
        try:
            rows = conn.execute(
                """SELECT sc.*,
                          (SELECT COUNT(*) FROM seats s WHERE s.screening_id=sc.id) AS total_seats,
                          (SELECT COUNT(*) FROM seats s WHERE s.screening_id=sc.id AND s.status='available') AS available_seats,
                          m.title AS movie_title
                   FROM screenings sc
                   JOIN movies m ON m.id = sc.movie_id
                   WHERE sc.movie_id=? AND sc.screening_date=? AND sc.status='active'
                   ORDER BY sc.start_time""",
                (movie_id, screening_date),
            ).fetchall()
            return [Screening.from_row(r) for r in rows]
        finally:
            conn.close()

    def get_screening(self, screening_id: int) -> Screening | None:
        conn = get_connection()
        try:
            row = conn.execute(
                """SELECT sc.*,
                          (SELECT COUNT(*) FROM seats s WHERE s.screening_id=sc.id) AS total_seats,
                          (SELECT COUNT(*) FROM seats s WHERE s.screening_id=sc.id AND s.status='available') AS available_seats,
                          m.title AS movie_title
                   FROM screenings sc
                   JOIN movies m ON m.id = sc.movie_id
                   WHERE sc.id=?""",
                (screening_id,),
            ).fetchone()
            return Screening.from_row(row) if row else None
        finally:
            conn.close()

    def seats_for(self, screening_id: int) -> list[Seat]:
        conn = get_connection()
        try:
            rows = conn.execute(
                """SELECT * FROM seats WHERE screening_id=?
                   ORDER BY row_label, seat_number""",
                (screening_id,),
            ).fetchall()
            return [Seat.from_row(r) for r in rows]
        finally:
            conn.close()

    def search_customers(self, query: str = "") -> list[Customer]:
        return self.membership.search_members(query)

    def booking_history(self, customer_id: int) -> list[dict]:
        conn = get_connection()
        try:
            rows = conn.execute(
                """SELECT b.*, m.title AS movie_title
                   FROM bookings b
                   JOIN screenings sc ON sc.id = b.screening_id
                   JOIN movies m ON m.id = sc.movie_id
                   WHERE b.customer_id=?
                   ORDER BY datetime(b.created_at) DESC""",
                (customer_id,),
            ).fetchall()
            return [dict(r) for r in rows]
        finally:
            conn.close()

    def preview_price(self, screening_id: int, seat_ids: list[int], customer: Customer | None):
        screening = self.get_screening(screening_id)
        if screening is None:
            raise BookingError("Screening not found.")
        tier = customer.tier if customer else "Guest"
        return self.pricing.calculate(screening.base_price, len(seat_ids), tier)

    def confirm_payment(
        self,
        *,
        screening_id: int,
        seat_ids: list[int],
        customer: Customer | None,
        staff_id: int,
        staff_name: str,
        method: str,
        tendered: float | None = None,
        voucher_code: str | None = None,
    ) -> BookingResult:
        if not seat_ids:
            raise BookingError("Select at least one seat before payment.")
        if method not in ("Cash", "Card", "Voucher"):
            raise BookingError("Choose a valid payment method.")

        conn = get_connection()
        try:
            conn.execute("BEGIN IMMEDIATE")
            screening = conn.execute(
                """SELECT sc.*, m.title AS movie_title
                   FROM screenings sc JOIN movies m ON m.id=sc.movie_id
                   WHERE sc.id=? AND sc.status='active'""",
                (screening_id,),
            ).fetchone()
            if screening is None:
                raise BookingError("Screening is not available.")

            placeholders = ",".join("?" * len(seat_ids))
            seats = conn.execute(
                f"SELECT * FROM seats WHERE id IN ({placeholders}) AND screening_id=?",
                [*seat_ids, screening_id],
            ).fetchall()
            if len(seats) != len(seat_ids):
                raise BookingError("One or more seats are invalid for this screening.")
            for seat in seats:
                if seat["status"] != "available":
                    raise BookingError(
                        f"Seat {seat['row_label']}{seat['seat_number']} is no longer available."
                    )

            tier = customer.tier if customer else "Guest"
            price = self.pricing.calculate(float(screening["base_price"]), len(seats), tier)

            change_due = None
            reference = None
            used_voucher = None

            if method == "Cash":
                if tendered is None:
                    raise BookingError("Enter the amount tendered for cash payment.")
                if tendered + 1e-9 < price.total:
                    raise BookingError("Amount tendered is less than the total due.")
                change_due = round(tendered - price.total, 2)
            elif method == "Card":
                reference = f"AUTH{random.randint(100000, 999999)}"
            elif method == "Voucher":
                code = (voucher_code or "").strip().upper()
                if not code:
                    raise BookingError("Enter a voucher code.")
                voucher = conn.execute(
                    "SELECT * FROM vouchers WHERE code=? AND active=1", (code,)
                ).fetchone()
                if voucher is None:
                    raise BookingError("Voucher code is invalid.")
                if float(voucher["balance"]) + 1e-9 < price.total:
                    raise BookingError(
                        f"Voucher balance (${voucher['balance']:.2f}) is insufficient for this booking."
                    )
                conn.execute(
                    "UPDATE vouchers SET balance = balance - ? WHERE id=?",
                    (price.total, voucher["id"]),
                )
                used_voucher = code
                reference = f"VCH-{code}"

            now = datetime.now()
            created_at = now.strftime("%Y-%m-%d %H:%M:%S")
            day_count = conn.execute(
                "SELECT COUNT(*) AS c FROM bookings WHERE date(created_at)=date(?)",
                (created_at,),
            ).fetchone()["c"]
            receipt_number = f"SC{now.strftime('%y%m%d')}-{(day_count + 1):06d}"
            labels = [f"{s['row_label']}{s['seat_number']}" for s in seats]

            cur = conn.execute(
                """INSERT INTO bookings
                   (receipt_number, customer_id, screening_id, staff_id, seat_labels, ticket_count,
                    subtotal, discount_amount, discount_rate, gst_amount, total, points_earned,
                    tier_at_purchase, created_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    receipt_number,
                    customer.id if customer else None,
                    screening_id,
                    staff_id,
                    ", ".join(labels),
                    len(seats),
                    price.subtotal,
                    price.discount_amount,
                    price.discount_rate,
                    price.gst_amount,
                    price.total,
                    price.points_earned,
                    tier,
                    created_at,
                ),
            )
            booking_id = cur.lastrowid

            for seat in seats:
                updated = conn.execute(
                    "UPDATE seats SET status='reserved' WHERE id=? AND status='available'",
                    (seat["id"],),
                )
                if updated.rowcount != 1:
                    raise BookingError("A selected seat was reserved by another transaction.")
                conn.execute(
                    "INSERT INTO booking_seats (booking_id, seat_id) VALUES (?, ?)",
                    (booking_id, seat["id"]),
                )

            conn.execute(
                """INSERT INTO payments
                   (booking_id, method, amount, tendered, change_due, reference, voucher_code, created_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    booking_id,
                    method,
                    price.total,
                    tendered,
                    change_due,
                    reference,
                    used_voucher,
                    created_at,
                ),
            )

            points_balance = 0.0
            customer_name = "Guest"
            final_tier = tier
            if customer:
                final_tier, points_balance = self.membership.apply_points_and_upgrade(
                    conn,
                    customer.id,
                    price.points_earned,
                    receipt_number,
                    screening["movie_title"],
                )
                customer_name = f"{customer.first_name} {customer.last_name}"

            conn.commit()
            return BookingResult(
                booking_id=booking_id,
                receipt_number=receipt_number,
                price=price,
                seat_labels=labels,
                payment_method=method,
                payment_reference=reference,
                points_balance=points_balance,
                customer_name=customer_name,
                tier=final_tier,
                staff_name=staff_name,
                created_at=created_at,
                movie_title=screening["movie_title"],
                screening_date=screening["screening_date"],
                start_time=screening["start_time"],
                screen_number=screening["screen_number"],
                extras={
                    "tendered": tendered,
                    "change_due": change_due,
                    "voucher_code": used_voucher,
                },
            )
        except BookingError:
            conn.rollback()
            raise
        except Exception as exc:
            conn.rollback()
            raise BookingError(str(exc)) from exc
        finally:
            conn.close()
