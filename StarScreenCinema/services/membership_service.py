from __future__ import annotations

from datetime import datetime

from database import get_connection
from models.customer import Customer
from models.membership import TIER_RULES, TIERS, MembershipEvent


class MembershipService:
    def list_tiers(self) -> list[dict]:
        rows = []
        for tier in TIERS:
            rule = TIER_RULES[tier]
            rows.append(
                {
                    "tier": tier,
                    "discount": rule["discount"],
                    "points_rate": rule["points_rate"],
                    "upgrade_at": rule["upgrade_at"],
                    "upgrade_to": rule["upgrade_to"],
                    "benefit": rule["benefit"],
                }
            )
        return rows

    def search_members(self, query: str = "", tier: str | None = None) -> list[Customer]:
        conn = get_connection()
        try:
            sql = "SELECT * FROM customers WHERE active=1"
            params: list = []
            if query:
                like = f"%{query.strip()}%"
                sql += " AND (first_name || ' ' || last_name LIKE ? OR email LIKE ? OR phone LIKE ? OR member_code LIKE ?)"
                params.extend([like, like, like, like])
            if tier and tier != "All":
                sql += " AND tier=?"
                params.append(tier)
            sql += " ORDER BY last_name, first_name"
            return [Customer.from_row(r) for r in conn.execute(sql, params).fetchall()]
        finally:
            conn.close()

    def get_customer(self, customer_id: int) -> Customer | None:
        conn = get_connection()
        try:
            row = conn.execute("SELECT * FROM customers WHERE id=?", (customer_id,)).fetchone()
            return Customer.from_row(row) if row else None
        finally:
            conn.close()

    def history_for(self, customer_id: int) -> list[MembershipEvent]:
        conn = get_connection()
        try:
            rows = conn.execute(
                """SELECT * FROM membership_history
                   WHERE customer_id=? ORDER BY datetime(created_at) DESC, id DESC""",
                (customer_id,),
            ).fetchall()
            return [MembershipEvent.from_row(r) for r in rows]
        finally:
            conn.close()

    def enroll_member(
        self,
        first_name: str,
        last_name: str,
        email: str,
        phone: str,
        date_of_birth: str = "",
        address: str = "",
    ) -> Customer:
        first_name = first_name.strip()
        last_name = last_name.strip()
        email = email.strip()
        phone = phone.strip()
        if not first_name or not last_name or not email or not phone:
            raise ValueError("First name, last name, email and phone are required.")

        conn = get_connection()
        try:
            seq = conn.execute("SELECT COUNT(*) AS c FROM customers").fetchone()["c"] + 1
            code = f"SSCM-{seq:07d}"
            joined = datetime.now().strftime("%Y-%m-%d")
            cur = conn.execute(
                """INSERT INTO customers
                   (member_code, first_name, last_name, email, phone, date_of_birth, address, tier, points, joined_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, 'Regular Member', 0, ?)""",
                (code, first_name, last_name, email, phone, date_of_birth or None, address or None, joined),
            )
            customer_id = cur.lastrowid
            conn.execute(
                """INSERT INTO membership_history
                   (customer_id, event_type, detail, points_delta, created_at)
                   VALUES (?, 'enrolled', ?, 0, ?)""",
                (
                    customer_id,
                    "Enrolled as Regular Member. Staff cannot manually change discounts or tiers.",
                    datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                ),
            )
            conn.commit()
            row = conn.execute("SELECT * FROM customers WHERE id=?", (customer_id,)).fetchone()
            return Customer.from_row(row)
        finally:
            conn.close()

    def update_customer(
        self,
        customer_id: int,
        first_name: str,
        last_name: str,
        email: str,
        phone: str,
        date_of_birth: str = "",
        address: str = "",
    ) -> Customer:
        if not first_name.strip() or not last_name.strip() or not email.strip() or not phone.strip():
            raise ValueError("First name, last name, email and phone are required.")
        conn = get_connection()
        try:
            conn.execute(
                """UPDATE customers
                   SET first_name=?, last_name=?, email=?, phone=?, date_of_birth=?, address=?
                   WHERE id=?""",
                (
                    first_name.strip(),
                    last_name.strip(),
                    email.strip(),
                    phone.strip(),
                    date_of_birth or None,
                    address or None,
                    customer_id,
                ),
            )
            conn.commit()
            row = conn.execute("SELECT * FROM customers WHERE id=?", (customer_id,)).fetchone()
            return Customer.from_row(row)
        finally:
            conn.close()

    def apply_points_and_upgrade(
        self,
        conn,
        customer_id: int,
        points_earned: float,
        booking_ref: str,
        movie_title: str,
    ) -> tuple[str, float]:
        """Mutates customer within an open transaction. Returns (tier, new_points)."""
        row = conn.execute("SELECT * FROM customers WHERE id=?", (customer_id,)).fetchone()
        if row is None:
            raise ValueError("Customer not found.")

        old_tier = row["tier"]
        new_points = float(row["points"]) + float(points_earned)
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # Auto-upgrade only; never downgrade. Staff cannot set tiers manually.
        if new_points >= 1000 or old_tier == "Gold Member":
            new_tier = "Gold Member"
        elif new_points >= 500 or old_tier == "Silver Member":
            new_tier = "Silver Member"
        elif old_tier == "Guest":
            new_tier = "Regular Member"
        else:
            new_tier = "Regular Member"

        conn.execute(
            "UPDATE customers SET points=?, tier=? WHERE id=?",
            (new_points, new_tier, customer_id),
        )
        conn.execute(
            """INSERT INTO membership_history
               (customer_id, event_type, detail, points_delta, created_at)
               VALUES (?, 'points', ?, ?, ?)""",
            (
                customer_id,
                f"Earned {int(points_earned)} points for {booking_ref} ({movie_title})",
                points_earned,
                now,
            ),
        )
        if new_tier != old_tier:
            conn.execute(
                """INSERT INTO membership_history
                   (customer_id, event_type, detail, points_delta, created_at)
                   VALUES (?, 'upgrade', ?, 0, ?)""",
                (customer_id, f"Upgraded from {old_tier} to {new_tier}", now),
            )
        return new_tier, new_points
