CREATE TABLE IF NOT EXISTS events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    event_name TEXT NOT NULL,
    event_code TEXT UNIQUE NOT NULL,
    media_path TEXT NOT NULL,
    created_at DATE DEFAULT CURRENT_DATE,
    expires_at DATE DEFAULT (date('now', '+30 days'))
);