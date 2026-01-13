CREATE TABLE IF NOT EXISTS events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    event_name TEXT NOT NULL,
    event_code TEXT UNIQUE NOT NULL,
    media_path TEXT NOT NULL,
    music_path TEXT,
    starts_at DATE NOT NULL,
    expires_at DATE NOT NULL
);
CREATE TABLE IF NOT EXISTS booking_requests (
    request_id INTEGER PRIMARY KEY AUTOINCREMENT,
    event_date DATE NOT NULL,
    start_time TIME NOT NULL,
    end_time TIME NOT NULL,
    location TEXT NOT NULL,
    name TEXT NOT NULL,
    email TEXT NOT NULL,
    phone_number TEXT NOT NULL,
    event_type TEXT NOT NULL
)