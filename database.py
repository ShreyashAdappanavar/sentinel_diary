import sqlite3
from datetime import date

def init_db():
    conn = sqlite3.connect('entries.db')
    cursor = conn.cursor()
    cursor.execute("PRAGMA foreign_keys = ON;")

    # 1. Metadata Table
    cursor.execute('''CREATE TABLE IF NOT EXISTS app_metadata (
        key TEXT PRIMARY KEY,
        value TEXT
    )''')

    # 2. Parent Table
    cursor.execute('''CREATE TABLE IF NOT EXISTS days (
        id TEXT PRIMARY KEY, 
        date DATE UNIQUE NOT NULL,
        aqi INTEGER,
        location TEXT
    )''')

    # 3. Module Tables
    cursor.execute('''CREATE TABLE IF NOT EXISTS diary_entries (
        id TEXT PRIMARY KEY, 
        day_id TEXT UNIQUE NOT NULL, 
        content TEXT, 
        FOREIGN KEY (day_id) REFERENCES days (id) ON DELETE CASCADE)''')

    # Note the included is_office_day column here
    cursor.execute('''CREATE TABLE IF NOT EXISTS productivity_logs (
        id TEXT PRIMARY KEY, 
        day_id TEXT UNIQUE NOT NULL, 
        content TEXT, 
        is_office_day BOOLEAN DEFAULT 0,
        FOREIGN KEY (day_id) REFERENCES days (id) ON DELETE CASCADE)''')

    cursor.execute('''CREATE TABLE IF NOT EXISTS one_line_logs (
        id TEXT PRIMARY KEY, 
        day_id TEXT UNIQUE NOT NULL, 
        content TEXT, 
        FOREIGN KEY (day_id) REFERENCES days (id) ON DELETE CASCADE)''')

    # --- SEEDING DEFAULT METADATA ---
    # This ensures your 04:30 offset is actually in the database
    initial_settings = [
        ('diary_start_date', '2026-03-14'),
        ('day_rollover_time', '04:30')
    ]
    for key, value in initial_settings:
        cursor.execute("INSERT OR IGNORE INTO app_metadata (key, value) VALUES (?, ?)", (key, value))

    conn.commit()
    conn.close()
    print("Database initialized and metadata seeded.")

if __name__ == "__main__":
    init_db()