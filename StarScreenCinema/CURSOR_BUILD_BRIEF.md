# StarScreen Cinemas - Cursor Implementation Brief

## 1. Objective

Build a fully working **Python desktop application using Tkinter** for the SOFT605 StarScreen Cinemas assignment. It is an internal staff system, not a public customer website.

Use the UI reference images in `StarScreen_UI_Designs/` as the visual source of truth. Match the dark navy, gold, high-density cinema back-office style rather than creating a generic light dashboard.

Do not reuse or modify the unrelated Green Valley login projects in this workspace. Create a new project folder named `StarScreenCinema/`.

## 2. Visual references

Use these images in this order while implementing:

| Screen | Reference file | Required route/view |
| --- | --- | --- |
| Booking and seat selection | `StarScreen_UI_Designs/01_booking_seat_selection_reference.png` | `BookingView` |
| Staff login | `StarScreen_UI_Designs/02_staff_login.png` | `LoginView` |
| Movie browser and screening selection | `StarScreen_UI_Designs/03_movie_browser.png` | `MoviesView` |
| Customer search and membership details | `StarScreen_UI_Designs/04_customer_membership.png` | `CustomersView` |
| Payment | `StarScreen_UI_Designs/05_payment_checkout.png` | `PaymentView` |
| Receipt | `StarScreen_UI_Designs/06_booking_receipt.png` | `ReceiptView` |
| Manager catalogue and screening editor | `StarScreen_UI_Designs/07_manager_catalogue.png` | `CatalogueView` |
| Manager reports | `StarScreen_UI_Designs/08_manager_reports.png` | `ReportsView` |
| Dedicated memberships page | `StarScreen_UI_Designs/09_memberships.png` | `MembershipsView` |

### Visual system

- App canvas: 1440 x 1024 at the design target; allow sensible resizing.
- Background: near-black/deep navy (`#061421` to `#0B1D2C`).
- Panel background: `#0E2132`; selected/sidebar surface: `#10283A`.
- Primary gold: `#E8B94C`; gold hover: `#F4C95D`; gold text on dark backgrounds.
- Main text: `#F5F7FA`; secondary text: `#AAB5C2`; divider/border: `#344454`.
- Positive/status green: `#7DBE45`; error/reserved red: `#9C2534`; selected seat gold.
- Use a clean sans-serif font such as Segoe UI. Use bold, large headings and 14-16 px-equivalent body text.
- Keep the fixed left sidebar, top staff bar, thin dividers, square-to-slightly-rounded controls, outline secondary buttons, and gold primary buttons.
- Use a consistent icon library if available (for example `tkinter.font` symbols only if reliable; otherwise use small text labels). Do not use emoji.
- Do not use browser UI, mobile frames, huge rounded cards, gradients that reduce contrast, or a light theme.

## 3. Functional roles

### Cashier

- Log in and see the logged-in staff name on every application screen.
- Browse/filter movies and select a screening.
- Select available seats from a visual seat map.
- Search/register/edit customers and view booking history.
- View the Memberships page, but do not manually change tiers or discounts.
- Complete cash, card, or voucher payment; cash must calculate change.
- Generate, print, and save/email a receipt.

### Manager

Managers can do every Cashier action, plus:

- Add/edit/deactivate movies.
- Add/edit screening details.
- View management reports.

If a Cashier attempts a manager-only action, keep the control hidden or disabled and show a clear message: `Manager access is required for this feature.`

## 4. Mandatory business rules

Implement these rules in services, not in view code.

| Tier | Discount | Points earned | Upgrade rule |
| --- | ---: | ---: | --- |
| Guest | 0% | 0 | Register to become a Regular Member |
| Regular Member | 10% | 1 point per $1 spent | Upgrade to Silver at 500 points |
| Silver Member | 20% | 1.5 points per $1 spent | Upgrade to Gold at 1,000 points |
| Gold Member | 30% | 2 points per $1 spent | Highest tier; premium screening priority |

- New registered customers begin as Regular Members.
- The staff user must never type in a discount amount. Tier discount is calculated automatically.
- Pricing flow: ticket subtotal after seat/screening price -> membership discount -> add GST at 15% -> final charge.
- Show subtotal, discount amount, GST, and final total before confirming payment.
- On successful booking: save booking and seats, mark seats unavailable immediately, add points, auto-upgrade tier where applicable, persist membership history, then generate receipt.
- A booking must not be confirmed with already occupied seats.
- Support Cash, Card and Voucher. Cash requires a tendered amount and change-due calculation.

## 5. Required application screens

### A. LoginView

- Inputs: username and password; password visibility toggle; optional Remember me checkbox.
- Clear validation messages; no raw exceptions.
- Successful login opens the appropriate role-aware dashboard/movie workflow.

### B. MoviesView

- Search field and genre filters: All, Action, Drama, Horror, Kids, Romance, Thriller.
- Movie listing with poster placeholder/image, title, rating, duration, genre.
- Selected movie detail plus date and screening choices (time, screen, type, remaining seats).
- `Select seats` opens `BookingView` with the selected screening.

### C. BookingView

- Visual grid seat map with row/seat labels.
- States: available, selected, reserved/occupied, wheelchair-accessible.
- Do not allow selected seats to exceed availability or occupied seats to be selected.
- Sidebar summary: movie, screening, customer, selected seats, automatic discount, total.
- `Continue to payment` opens customer selection first if no customer is selected, otherwise opens PaymentView.

### D. CustomersView

- Search by customer name, phone, or email.
- Add/edit customer form with validated required details.
- Selected profile, current tier, points, booking history, and `Use for this booking` action.
- This is customer management; do not treat it as a replacement for the dedicated Memberships page.

### E. MembershipsView

- Member directory with name, tier, points, joined date, search/filter and member detail.
- Dedicated tier/rules panel must show **only** Guest, Regular Member, Silver Member, Gold Member and the exact rules above.
- Display membership history events.
- `Enroll new member` registers a customer as Regular Member.
- Message: `Staff cannot manually change discounts or tiers.`

### F. PaymentView

- Booking summary and immutable price breakdown.
- Cash/Card/Voucher selectors.
- For cash: amount tendered input and automatic change due.
- For card: simulated approval state and a masked reference; do not collect real card data.
- For voucher: code validation and remaining balance logic.
- `Confirm payment` performs the transaction once only and then opens ReceiptView.

### G. ReceiptView

- Show receipt number, cinema, movie/screening, seats, customer/tier, all pricing lines, payment method, points earned, updated point balance and staff name.
- Provide `Print receipt`, `Email receipt` (may save/render to a local text/PDF mock if email is not configured), and `New booking`.

### H. CatalogueView (Manager only)

- Search/filter movies; show status and screening count.
- Add new movie, edit movie, deactivate/reactivate movie.
- Add/edit screening: date, start time, screen, type, capacity/status.
- Deactivation removes the title from cashier browsing but retains historical bookings.

### I. ReportsView (Manager only)

- Build from live database queries, never hard-coded labels.
- Include at least:
  1. Daily Revenue Summary, broken down by membership tier.
  2. Top Movies This Week, ranked by tickets sold.
- Also prepare simple query helpers for Seat Occupancy and Membership Distribution if time permits.
- Provide date selector, refresh state, print/export control and clear manager-only label.

## 6. Recommended modular structure

Use separate Python modules. Do not make a single-file project.

```text
StarScreenCinema/
  app.py
  database.py
  schema.sql
  models/
    staff.py
    customer.py
    movie.py
    screening.py
    seat.py
    booking.py
    membership.py
  services/
    auth_service.py
    booking_service.py
    pricing_service.py
    membership_service.py
    report_service.py
    receipt_service.py
  views/
    base_view.py
    login_view.py
    movies_view.py
    booking_view.py
    customers_view.py
    memberships_view.py
    payment_view.py
    receipt_view.py
    catalogue_view.py
    reports_view.py
  widgets/
    sidebar.py
    topbar.py
    themed_button.py
    seat_map.py
    price_summary.py
  assets/
    posters/
```

Use SQLite for the assignment implementation unless the group has already selected another database. Keep connection/query handling centralized in `database.py`.

## 7. Database minimum

Create normalized tables for:

- `staff` (username, password hash/demo password, display name, role)
- `customers`
- `membership_history`
- `movies`
- `screenings`
- `seats`
- `bookings`
- `booking_seats`
- `payments`

Seed realistic data for all four membership tiers, multiple genres, screens, completed bookings and reportable transactions. Protect seat inventory with a unique constraint or transaction strategy so a seat cannot be double-booked for one screening.

## 8. Implementation sequence for Cursor

1. Set up the new modular Tkinter project and SQLite schema/seed script.
2. Build reusable theme constants, sidebar, top bar, buttons, status pills and dialogs.
3. Implement login plus role-aware navigation.
4. Implement movie browsing, screening choice and seat selection.
5. Implement customer/member selection and automatic pricing preview.
6. Implement payment, atomic booking confirmation and receipt generation.
7. Implement manager catalogue functions and live reports.
8. Compare every view to its matching PNG and correct visible spacing, palette, hierarchy and selected states.

## 9. Quality bar / definition of done

- Application starts from `python app.py` without errors.
- All interaction is in the Tkinter GUI; no command-line input workflow.
- Logged-in name and role appear on all authenticated screens.
- Cashier and Manager access rules are enforced.
- Complete booking flow works end-to-end and persists data.
- Seat map updates instantly after confirmation.
- Membership discount, GST, points, upgrade and receipt calculations are correct.
- Two manager reports read actual database data.
- Every error is a friendly GUI message; never expose a traceback to the user.
- Keep code readable, typed where useful, commented only where reasoning is non-obvious, and organized by responsibility.

## 10. Cursor prompt to paste

```text
Read CURSOR_BUILD_BRIEF.md and implement the StarScreenCinema project exactly as specified. Start by creating the new modular Python Tkinter + SQLite app in StarScreenCinema/; do not modify any Green Valley files. Use the images in StarScreen_UI_Designs/ as the visual source of truth. Work in the implementation sequence, run the app after each major milestone, and preserve the assignment's membership, pricing, role access, receipt and reporting rules. Before declaring completion, verify the booking flow, manager restrictions, seat-state persistence and both live reports.
```
