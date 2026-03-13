import sqlite3

def init_db():
    conn = sqlite3.connect('entries.db')
    cursor = conn.cursor()
    cursor.execute("PRAGMA foreign_keys = ON;")

    # 1. The Parent: The Anchor for the Calendar
    cursor.execute('''CREATE TABLE IF NOT EXISTS days (
        id TEXT PRIMARY KEY, 
        date DATE UNIQUE NOT NULL,
        aqi INTEGER,
        location TEXT
    )''')

    # 2. Module: Diary (1-to-1)
    cursor.execute('''CREATE TABLE IF NOT EXISTS diary_entries (
        id TEXT PRIMARY KEY, 
        day_id TEXT UNIQUE NOT NULL, 
        content TEXT, 
        FOREIGN KEY (day_id) REFERENCES days (id) ON DELETE CASCADE
    )''')

    # 3. Module: Productivity (1-to-1)
    cursor.execute('''CREATE TABLE IF NOT EXISTS productivity_logs (
        id TEXT PRIMARY KEY, 
        day_id TEXT UNIQUE NOT NULL, 
        content TEXT, 
        FOREIGN KEY (day_id) REFERENCES days (id) ON DELETE CASCADE
    )''')

    # 4. Module: One Line (1-to-1)
    cursor.execute('''CREATE TABLE IF NOT EXISTS one_line_logs (
        id TEXT PRIMARY KEY, 
        day_id TEXT UNIQUE NOT NULL, 
        content TEXT, 
        FOREIGN KEY (day_id) REFERENCES days (id) ON DELETE CASCADE
    )''')

    conn.commit()
    conn.close()
    print("Relational 'Parent-Child' Schema Initialized.")

if __name__ == "__main__":
    init_db()