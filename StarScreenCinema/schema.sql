PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS staff (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    display_name TEXT NOT NULL,
    role TEXT NOT NULL CHECK (role IN ('cashier', 'manager')),
    active INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS customers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    member_code TEXT NOT NULL UNIQUE,
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL,
    email TEXT NOT NULL,
    phone TEXT NOT NULL,
    date_of_birth TEXT,
    address TEXT,
    tier TEXT NOT NULL DEFAULT 'Regular Member'
        CHECK (tier IN ('Guest', 'Regular Member', 'Silver Member', 'Gold Member')),
    points REAL NOT NULL DEFAULT 0,
    joined_at TEXT NOT NULL,
    active INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS membership_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER NOT NULL REFERENCES customers(id),
    event_type TEXT NOT NULL,
    detail TEXT NOT NULL,
    points_delta REAL NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS movies (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    rating TEXT NOT NULL,
    duration_mins INTEGER NOT NULL,
    genres TEXT NOT NULL,
    synopsis TEXT NOT NULL,
    year INTEGER NOT NULL,
    poster_color TEXT NOT NULL DEFAULT '#1F3A4F',
    poster_image TEXT NOT NULL DEFAULT '',
    status TEXT NOT NULL DEFAULT 'active'
        CHECK (status IN ('active', 'inactive')),
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS screenings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    movie_id INTEGER NOT NULL REFERENCES movies(id),
    screening_date TEXT NOT NULL,
    start_time TEXT NOT NULL,
    screen_number INTEGER NOT NULL,
    screening_type TEXT NOT NULL,
    base_price REAL NOT NULL,
    rows INTEGER NOT NULL DEFAULT 10,
    seats_per_row INTEGER NOT NULL DEFAULT 14,
    status TEXT NOT NULL DEFAULT 'active'
        CHECK (status IN ('active', 'cancelled')),
    UNIQUE (screening_date, start_time, screen_number)
);

CREATE TABLE IF NOT EXISTS seats (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    screening_id INTEGER NOT NULL REFERENCES screenings(id) ON DELETE CASCADE,
    row_label TEXT NOT NULL,
    seat_number INTEGER NOT NULL,
    seat_type TEXT NOT NULL DEFAULT 'standard'
        CHECK (seat_type IN ('standard', 'wheelchair')),
    status TEXT NOT NULL DEFAULT 'available'
        CHECK (status IN ('available', 'reserved')),
    UNIQUE (screening_id, row_label, seat_number)
);

CREATE TABLE IF NOT EXISTS bookings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    receipt_number TEXT NOT NULL UNIQUE,
    customer_id INTEGER REFERENCES customers(id),
    screening_id INTEGER NOT NULL REFERENCES screenings(id),
    staff_id INTEGER NOT NULL REFERENCES staff(id),
    seat_labels TEXT NOT NULL,
    ticket_count INTEGER NOT NULL,
    subtotal REAL NOT NULL,
    discount_amount REAL NOT NULL,
    discount_rate REAL NOT NULL,
    gst_amount REAL NOT NULL,
    total REAL NOT NULL,
    points_earned REAL NOT NULL DEFAULT 0,
    tier_at_purchase TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS booking_seats (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    booking_id INTEGER NOT NULL REFERENCES bookings(id) ON DELETE CASCADE,
    seat_id INTEGER NOT NULL REFERENCES seats(id),
    UNIQUE (seat_id)
);

CREATE TABLE IF NOT EXISTS payments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    booking_id INTEGER NOT NULL UNIQUE REFERENCES bookings(id) ON DELETE CASCADE,
    method TEXT NOT NULL CHECK (method IN ('Cash', 'Card', 'Voucher')),
    amount REAL NOT NULL,
    tendered REAL,
    change_due REAL,
    reference TEXT,
    voucher_code TEXT,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS vouchers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT NOT NULL UNIQUE,
    balance REAL NOT NULL,
    active INTEGER NOT NULL DEFAULT 1
);
