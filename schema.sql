CREATE TABLE IF NOT EXISTS medicine_checks (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 medicine_name TEXT NOT NULL,
 batch_number TEXT,
 expiry_date TEXT NOT NULL,
 status TEXT NOT NULL,
 days_remaining INTEGER,
 checked_at TEXT NOT NULL
);
