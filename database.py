import sqlite3

def init_db():
    conn = sqlite3.connect('entries.db')
    cursor = conn.cursor()
    # Enforce relational integrity
    cursor.execute("PRAGMA foreign_keys = ON;")

    # 1. Master Table (The Registry)
    cursor.execute('''CREATE TABLE IF NOT EXISTS master_logs (
        id TEXT PRIMARY KEY, 
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP, 
        entry_type TEXT CHECK(entry_type IN ('diary', 'one_line', 'productivity')),
        metadata_id TEXT)''')

    # 2. Module: One Line
    cursor.execute('''CREATE TABLE IF NOT EXISTS one_line_logs (
        id TEXT PRIMARY KEY, 
        log_id TEXT UNIQUE, 
        content TEXT, 
        FOREIGN KEY (log_id) REFERENCES master_logs (id))''')

    # 3. Module: Productivity (Single text block)
    cursor.execute('''CREATE TABLE IF NOT EXISTS productivity_logs (
        id TEXT PRIMARY KEY, 
        log_id TEXT UNIQUE, 
        content TEXT, 
        FOREIGN KEY (log_id) REFERENCES master_logs (id))''')

    # 4. Module: Diary
    cursor.execute('''CREATE TABLE IF NOT EXISTS diary_entries (
        id TEXT PRIMARY KEY, 
        log_id TEXT UNIQUE, 
        content TEXT, 
        FOREIGN KEY (log_id) REFERENCES master_logs (id))''')

    conn.commit()
    conn.close()
    print("Database structure verified.")

if __name__ == "__main__":
    init_db()