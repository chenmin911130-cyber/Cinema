from __future__ import annotations

from datetime import date, datetime, timedelta

from database import get_connection


class ReportService:
    def daily_revenue_by_tier(self, report_date: str | None = None) -> list[dict]:
        report_date = report_date or date.today().isoformat()
        conn = get_connection()
        try:
            tiers = ["Guest", "Regular Member", "Silver Member", "Gold Member"]
            rows = []
            total_revenue = 0.0
            total_tickets = 0
            for tier in tiers:
                row = conn.execute(
                    """SELECT COUNT(*) AS tickets,
                              COALESCE(SUM(total), 0) AS revenue
                       FROM bookings
                       WHERE date(created_at)=date(?) AND tier_at_purchase=?""",
                    (report_date, tier),
                ).fetchone()
                tickets = int(row["tickets"])
                revenue = float(row["revenue"])
                total_tickets += tickets
                total_revenue += revenue
                rows.append(
                    {
                        "tier": tier,
                        "tickets": tickets,
                        "revenue": revenue,
                        "pct": 0.0,
                    }
                )
            for row in rows:
                row["pct"] = (row["revenue"] / total_revenue * 100) if total_revenue else 0.0
            return {
                "date": report_date,
                "rows": rows,
                "total_tickets": total_tickets,
                "total_revenue": total_revenue,
            }
        finally:
            conn.close()

    def top_movies_this_week(self, end_date: str | None = None, limit: int = 5) -> dict:
        end = date.fromisoformat(end_date) if end_date else date.today()
        start = end - timedelta(days=6)
        conn = get_connection()
        try:
            rows = conn.execute(
                """SELECT m.id, m.title, m.genres, m.poster_color,
                          COALESCE(SUM(b.ticket_count), 0) AS tickets,
                          COALESCE(SUM(b.total), 0) AS revenue
                   FROM movies m
                   LEFT JOIN screenings sc ON sc.movie_id = m.id
                   LEFT JOIN bookings b ON b.screening_id = sc.id
                        AND date(b.created_at) BETWEEN date(?) AND date(?)
                   GROUP BY m.id
                   HAVING tickets > 0
                   ORDER BY tickets DESC, revenue DESC
                   LIMIT ?""",
                (start.isoformat(), end.isoformat(), limit),
            ).fetchall()
            return {
                "start": start.isoformat(),
                "end": end.isoformat(),
                "rows": [dict(r) for r in rows],
            }
        finally:
            conn.close()

    def seat_occupancy(self, report_date: str | None = None) -> list[dict]:
        report_date = report_date or date.today().isoformat()
        conn = get_connection()
        try:
            rows = conn.execute(
                """SELECT sc.id, m.title, sc.start_time, sc.screen_number,
                          COUNT(s.id) AS total_seats,
                          SUM(CASE WHEN s.status='reserved' THEN 1 ELSE 0 END) AS reserved_seats
                   FROM screenings sc
                   JOIN movies m ON m.id = sc.movie_id
                   JOIN seats s ON s.screening_id = sc.id
                   WHERE sc.screening_date=?
                   GROUP BY sc.id
                   ORDER BY sc.start_time""",
                (report_date,),
            ).fetchall()
            result = []
            for r in rows:
                total = int(r["total_seats"]) or 1
                reserved = int(r["reserved_seats"])
                result.append(
                    {
                        "title": r["title"],
                        "start_time": r["start_time"],
                        "screen": r["screen_number"],
                        "reserved": reserved,
                        "total": total,
                        "pct": reserved / total * 100,
                    }
                )
            return result
        finally:
            conn.close()

    def membership_distribution(self) -> list[dict]:
        conn = get_connection()
        try:
            rows = conn.execute(
                """SELECT tier, COUNT(*) AS members
                   FROM customers WHERE active=1
                   GROUP BY tier"""
            ).fetchall()
            return [dict(r) for r in rows]
        finally:
            conn.close()
