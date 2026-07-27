# StarScreen Cinemas

SOFT605 staff desktop application for cinema bookings, memberships, payments and manager reporting.

Built with **Python + Tkinter + SQLite**, matching the UI references in `StarScreen_UI_Designs/`.

## Quick start

### Desktop app (Tkinter assignment)

```bash
cd StarScreenCinema
# Debian/Ubuntu if needed:
# sudo apt-get install python3-tk
python3 app.py
```

### Web app (Railway / browser)

```bash
cd StarScreenCinema
pip install -r requirements.txt
python3 webapp.py
```

Open `http://localhost:8080`. The SQLite database (`starscreen.db`) is created and seeded automatically on first launch.

## Demo accounts

| Username | Password     | Role     |
|----------|--------------|----------|
| `alex`   | `cashier123` | Cashier  |
| `priya`  | `manager123` | Manager  |

Demo vouchers: `STAR50`, `STAR100`, `WELCOME25`

## Features

- Staff login with cashier / manager roles
- Movie browser, screening selection and visual seat map
- Customer lookup, enrollment and booking history
- Membership tiers with automatic discounts, points and upgrades
- Cash / Card / Voucher payment with GST (15%)
- Receipt generation (save / print mock / email mock)
- Manager catalogue (movies + screenings)
- Live manager reports (daily revenue by tier, top movies this week)
- Generate PDF management reports (desktop + web)
- Guest checkout with 0% membership discount
- Real 2:3 movie posters and large seat map

## Pricing rules

1. Ticket subtotal = seat count × screening price  
2. Membership discount applied automatically (never typed by staff)  
3. GST 15% added after discount  
4. Points earned from final total using tier multiplier  
5. Auto-upgrade: Regular → Silver at 500 pts → Gold at 1,000 pts  

## Project layout

See `CURSOR_BUILD_BRIEF.md` for the full assignment brief and the modular structure under:

- `models/` domain objects
- `services/` business rules
- `views/` Tkinter screens
- `widgets/` shared UI components
