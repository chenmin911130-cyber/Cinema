#!/usr/bin/env python3
"""StarScreen Cinemas — Railway-deployable web UI over the shared services layer."""

from __future__ import annotations

import os
from functools import wraps

from flask import (
    Flask,
    Response,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

from database import initialize_database
from models.movie import Movie
from models.staff import Staff
from poster_assets import poster_filename
from services.auth_service import AuthError, AuthService
from services.booking_service import BookingError, BookingService
from services.catalogue_service import CatalogueError, CatalogueService
from services.membership_service import MembershipService
from services.pdf_report_service import PDFReportService
from services.receipt_service import ReceiptService
from services.report_service import ReportService

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "starscreen-dev-secret-change-me")


@app.template_filter("poster_file")
def poster_file_filter(movie) -> str:
    if isinstance(movie, Movie):
        return movie.poster_file
    if isinstance(movie, dict):
        return movie.get("poster_image") or poster_filename(movie.get("title") or "movie")
    return poster_filename(str(movie))

auth_service = AuthService()
booking_service = BookingService()
membership_service = MembershipService()
catalogue_service = CatalogueService()
report_service = ReportService()
pdf_report_service = PDFReportService()
receipt_service = ReceiptService()


def current_staff() -> Staff | None:
    data = session.get("staff")
    if not data:
        return None
    return Staff(**data)


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if current_staff() is None:
            return redirect(url_for("login"))
        return view(*args, **kwargs)

    return wrapped


def manager_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        staff = current_staff()
        if staff is None:
            return redirect(url_for("login"))
        if not staff.is_manager:
            flash("Manager access is required for this feature.", "error")
            return redirect(url_for("movies"))
        return view(*args, **kwargs)

    return wrapped


@app.context_processor
def inject_globals():
    return {"staff": current_staff(), "active": request.endpoint}


@app.route("/")
def home():
    if current_staff():
        return redirect(url_for("movies"))
    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        try:
            staff = auth_service.login(request.form.get("username", ""), request.form.get("password", ""))
            session["staff"] = {
                "id": staff.id,
                "username": staff.username,
                "display_name": staff.display_name,
                "role": staff.role,
            }
            session.pop("booking", None)
            return redirect(url_for("movies"))
        except AuthError as exc:
            flash(str(exc), "error")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/movies")
@login_required
def movies():
    query = request.args.get("q", "")
    genre = request.args.get("genre", "All")
    movie_id = request.args.get("movie_id", type=int)
    date = request.args.get("date")
    items = booking_service.list_movies(query=query, genre=genre)
    selected = None
    dates = []
    screenings = []
    if items:
        selected = next((m for m in items if m.id == movie_id), items[0])
        dates = booking_service.dates_for_movie(selected.id)
        if not date and dates:
            date = dates[0]
        if date:
            screenings = booking_service.screenings_for(selected.id, date)
    return render_template(
        "movies.html",
        movies=items,
        selected=selected,
        dates=dates,
        selected_date=date,
        screenings=screenings,
        query=query,
        genre=genre,
        genres=["All", "Action", "Drama", "Horror", "Kids", "Romance", "Thriller"],
    )


@app.route("/booking/<int:screening_id>", methods=["GET", "POST"])
@login_required
def booking(screening_id: int):
    screening = booking_service.get_screening(screening_id)
    if screening is None:
        flash("Screening not found.", "error")
        return redirect(url_for("movies"))
    movie = booking_service.get_movie(screening.movie_id)
    seats = booking_service.seats_for(screening_id)
    booking_state = session.get("booking", {})
    customer_id = booking_state.get("customer_id")
    customer = membership_service.get_customer(customer_id) if customer_id else None

    if request.method == "POST":
        selected_ids = [int(x) for x in request.form.getlist("seat_ids")]
        if not selected_ids:
            flash("Select at least one seat.", "error")
        else:
            session["booking"] = {
                "screening_id": screening_id,
                "seat_ids": selected_ids,
                "customer_id": customer_id,
            }
            if customer is None:
                return redirect(url_for("customers", for_booking=1))
            return redirect(url_for("payment"))

    selected_ids = set(booking_state.get("seat_ids") or [])
    price = None
    if selected_ids:
        try:
            price = booking_service.preview_price(screening_id, list(selected_ids), customer)
        except BookingError:
            price = None

    # group seats by row
    rows: dict[str, list] = {}
    for seat in seats:
        rows.setdefault(seat.row_label, []).append(seat)

    return render_template(
        "booking.html",
        movie=movie,
        screening=screening,
        rows=rows,
        selected_ids=selected_ids,
        customer=customer,
        price=price,
    )


@app.route("/customers", methods=["GET", "POST"])
@login_required
def customers():
    for_booking = request.args.get("for_booking") or request.form.get("for_booking")
    query = request.args.get("q", "")
    selected_id = request.args.get("id", type=int)

    if request.method == "POST":
        action = request.form.get("action")
        for_booking = request.form.get("for_booking") or for_booking
        if action == "enroll":
            try:
                member = membership_service.enroll_member(
                    request.form.get("first_name", ""),
                    request.form.get("last_name", ""),
                    request.form.get("email", ""),
                    request.form.get("phone", ""),
                    request.form.get("date_of_birth", ""),
                    request.form.get("address", ""),
                )
                flash(f"{member.full_name} enrolled as Regular Member.", "ok")
                selected_id = member.id
            except ValueError as exc:
                flash(str(exc), "error")
        elif action == "edit":
            try:
                selected_id = int(request.form["customer_id"])
                member = membership_service.update_customer(
                    selected_id,
                    request.form.get("first_name", ""),
                    request.form.get("last_name", ""),
                    request.form.get("email", ""),
                    request.form.get("phone", ""),
                    request.form.get("date_of_birth", ""),
                    request.form.get("address", ""),
                )
                flash(f"{member.full_name}'s details were updated.", "ok")
            except (ValueError, KeyError) as exc:
                flash(str(exc), "error")
        elif action == "use":
            customer_id = int(request.form["customer_id"])
            booking_state = session.get("booking", {})
            booking_state["customer_id"] = customer_id
            session["booking"] = booking_state
            if booking_state.get("screening_id"):
                return redirect(url_for("booking", screening_id=booking_state["screening_id"]))
            flash("Customer selected for the next booking.", "ok")
            return redirect(url_for("movies"))
        elif action == "use_guest":
            booking_state = session.get("booking", {})
            booking_state["customer_id"] = None
            session["booking"] = booking_state
            if booking_state.get("screening_id"):
                flash("Continuing as Guest — no membership discount.", "ok")
                return redirect(url_for("booking", screening_id=booking_state["screening_id"]))
            flash("Guest selected for the next booking — no membership discount.", "ok")
            return redirect(url_for("movies"))

    members = booking_service.search_customers(query)
    selected = None
    history = []
    if members:
        selected = next((m for m in members if m.id == selected_id), members[0])
        history = booking_service.booking_history(selected.id)
    guest_selected = (session.get("booking") or {}).get("customer_id") is None
    return render_template(
        "customers.html",
        members=members,
        selected=selected,
        history=history,
        query=query,
        for_booking=for_booking,
        tiers=membership_service.list_tiers(),
        guest_selected=guest_selected,
    )


@app.route("/memberships")
@login_required
def memberships():
    query = request.args.get("q", "")
    tier = request.args.get("tier", "All")
    selected_id = request.args.get("id", type=int)
    members = membership_service.search_members(query, tier)
    selected = None
    history = []
    if members:
        selected = next((m for m in members if m.id == selected_id), members[0])
        history = membership_service.history_for(selected.id)
    return render_template(
        "memberships.html",
        members=members,
        selected=selected,
        history=history,
        query=query,
        tier=tier,
        tiers=membership_service.list_tiers(),
    )


@app.route("/payment", methods=["GET", "POST"])
@login_required
def payment():
    booking_state = session.get("booking") or {}
    screening_id = booking_state.get("screening_id")
    seat_ids = booking_state.get("seat_ids") or []
    customer_id = booking_state.get("customer_id")
    if not screening_id or not seat_ids:
        flash("Start a booking before payment.", "error")
        return redirect(url_for("movies"))

    screening = booking_service.get_screening(screening_id)
    movie = booking_service.get_movie(screening.movie_id) if screening else None
    seats = [s for s in booking_service.seats_for(screening_id) if s.id in set(seat_ids)]
    customer = membership_service.get_customer(customer_id) if customer_id else None
    price = booking_service.preview_price(screening_id, seat_ids, customer)
    staff = current_staff()

    if request.method == "POST":
        method = request.form.get("method", "Card")
        tendered = request.form.get("tendered")
        voucher = request.form.get("voucher_code")
        try:
            result = booking_service.confirm_payment(
                screening_id=screening_id,
                seat_ids=seat_ids,
                customer=customer,
                staff_id=staff.id,
                staff_name=staff.display_name,
                method=method,
                tendered=float(tendered) if tendered else None,
                voucher_code=voucher,
            )
            receipt_service.save(result)
            session["last_receipt"] = {
                "receipt_number": result.receipt_number,
                "text": receipt_service.format_text(result),
                "movie_title": result.movie_title,
                "customer_name": result.customer_name,
                "tier": result.tier,
                "total": result.price.total,
                "points_earned": result.price.points_earned,
                "points_balance": result.points_balance,
                "seats": ", ".join(result.seat_labels),
            }
            session.pop("booking", None)
            return redirect(url_for("receipt"))
        except (BookingError, ValueError) as exc:
            flash(str(exc), "error")

    return render_template(
        "payment.html",
        movie=movie,
        screening=screening,
        seats=seats,
        customer=customer,
        price=price,
    )


@app.route("/receipt")
@login_required
def receipt():
    data = session.get("last_receipt")
    if not data:
        flash("No receipt available.", "error")
        return redirect(url_for("movies"))
    return render_template("receipt.html", receipt=data)


@app.route("/catalogue", methods=["GET", "POST"])
@manager_required
def catalogue():
    if request.method == "POST":
        action = request.form.get("action")
        try:
            if action == "add_movie":
                catalogue_service.save_movie(
                    movie_id=None,
                    title=request.form["title"],
                    rating=request.form["rating"],
                    duration_mins=int(request.form["duration_mins"]),
                    genres=request.form["genres"],
                    synopsis=request.form["synopsis"],
                    year=int(request.form["year"]),
                )
                flash("Movie added.", "ok")
            elif action == "toggle":
                catalogue_service.set_movie_status(
                    int(request.form["movie_id"]),
                    request.form.get("active") == "1",
                )
                flash("Movie status updated.", "ok")
            elif action == "add_screening":
                catalogue_service.save_screening(
                    screening_id=None,
                    movie_id=int(request.form["movie_id"]),
                    screening_date=request.form["screening_date"],
                    start_time=request.form["start_time"],
                    screen_number=int(request.form["screen_number"]),
                    screening_type=request.form["screening_type"],
                    base_price=float(request.form["base_price"]),
                )
                flash("Screening added.", "ok")
        except (CatalogueError, KeyError, ValueError) as exc:
            flash(str(exc), "error")

    movies = catalogue_service.list_movies(query=request.args.get("q", ""))
    selected_id = request.args.get("id", type=int)
    selected = next((m for m in movies if m["id"] == selected_id), movies[0] if movies else None)
    screenings = catalogue_service.screenings_for_movie(selected["id"]) if selected else []
    return render_template("catalogue.html", movies=movies, selected=selected, screenings=screenings)


@app.route("/reports")
@manager_required
def reports():
    report_date = request.args.get("date") or None
    daily = report_service.daily_revenue_by_tier(report_date)
    top = report_service.top_movies_this_week(report_date)
    distribution = report_service.membership_distribution()
    return render_template(
        "reports.html",
        daily=daily,
        top=top,
        distribution=distribution,
        report_date=daily["date"],
    )


@app.route("/reports/pdf")
@manager_required
def reports_pdf():
    report_date = request.args.get("date") or None
    daily = report_service.daily_revenue_by_tier(report_date)
    pdf_bytes = pdf_report_service.build(daily["date"])
    filename = f"starscreen-report-{daily['date']}.pdf"
    return Response(
        pdf_bytes,
        mimetype="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


def create_app():
    initialize_database()
    return app


if __name__ == "__main__":
    initialize_database()
    port = int(os.environ.get("PORT", "8080"))
    app.run(host="0.0.0.0", port=port, debug=os.environ.get("FLASK_DEBUG") == "1")
