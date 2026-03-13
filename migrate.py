import sqlite3

def migrate():
    conn = sqlite3.connect('entries.db')
    cursor = conn.cursor()
    try:
        cursor.execute("ALTER TABLE productivity_logs ADD COLUMN is_office_day BOOLEAN DEFAULT 0;")
        conn.commit()
        print("Migration successful: 'is_office_day' added to productivity_logs.")
    except sqlite3.OperationalError:
        print("Column already exists or table not found.")
    finally:
        conn.close()

if __name__ == "__main__":
    migrate()