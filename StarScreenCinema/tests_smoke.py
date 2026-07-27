#!/usr/bin/env python3
"""Headless smoke tests for pricing, membership and booking rules."""

from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path

import database
from models.customer import Customer
from services.booking_service import BookingService
from services.membership_service import MembershipService
from services.pricing_service import PricingService
from services.report_service import ReportService


class StarScreenTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.db_path = Path(cls.tmp.name) / "test.db"
        database.DB_PATH = cls.db_path
        database.initialize_database(cls.db_path, force_seed=True)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_pricing_gold_matches_brief_example(self):
        price = PricingService().calculate(14.0, 2, "Gold Member")
        self.assertEqual(price.subtotal, 28.0)
        self.assertEqual(price.discount_amount, 8.4)
        self.assertEqual(price.gst_amount, 2.94)
        self.assertEqual(price.total, 22.54)
        self.assertEqual(price.points_earned, 45.0)

    def test_guest_no_discount(self):
        price = PricingService().calculate(14.0, 2, "Guest")
        self.assertEqual(price.discount_amount, 0.0)
        self.assertEqual(price.gst_amount, 4.2)
        self.assertEqual(price.total, 32.2)
        self.assertEqual(price.points_earned, 0.0)

    def test_enroll_starts_as_regular(self):
        member = MembershipService().enroll_member("Test", "User", "test@example.com", "555-0000")
        self.assertEqual(member.tier, "Regular Member")
        self.assertEqual(member.points, 0)

    def test_booking_reserves_seats_and_reports(self):
        booking = BookingService()
        movies = booking.list_movies()
        self.assertTrue(movies)
        screenings = []
        dates = []
        chosen = None
        for movie in movies:
            dates = booking.dates_for_movie(movie.id)
            if dates:
                screenings = booking.screenings_for(movie.id, dates[0])
                if screenings:
                    chosen = movie
                    break
        self.assertIsNotNone(chosen)
        self.assertTrue(dates)
        self.assertTrue(screenings)
        seats = [s for s in booking.seats_for(screenings[0].id) if s.is_available][:2]
        self.assertEqual(len(seats), 2)
        customer = MembershipService().search_members("Mia")[0]
        staff_row = database.get_connection().execute("SELECT * FROM staff WHERE username='alex'").fetchone()
        result = booking.confirm_payment(
            screening_id=screenings[0].id,
            seat_ids=[s.id for s in seats],
            customer=Customer.from_row(
                database.get_connection().execute("SELECT * FROM customers WHERE id=?", (customer.id,)).fetchone()
            ),
            staff_id=staff_row["id"],
            staff_name=staff_row["display_name"],
            method="Card",
        )
        self.assertTrue(result.receipt_number.startswith("SC"))
        refreshed = booking.seats_for(screenings[0].id)
        reserved = {s.id for s in refreshed if s.status == "reserved"}
        self.assertTrue(set(result.seat_labels))
        self.assertTrue(all(s.id in reserved for s in seats))

        report = ReportService().daily_revenue_by_tier()
        self.assertIn("rows", report)
        top = ReportService().top_movies_this_week()
        self.assertIn("rows", top)


if __name__ == "__main__":
    unittest.main()
