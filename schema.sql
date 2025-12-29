CREATE TABLE IF NOT EXISTS events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    event_name TEXT NOT NULL,
    event_code TEXT UNIQUE NOT NULL,
    media_path TEXT NOT NULL,
    starts_at DATE NOT NULL,
    expires_at DATE NOT NULL
);