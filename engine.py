import sqlite3
import uuid
from datetime import datetime, timedelta, time
from config import DB_NAME, MODULE_CONFIG

def get_or_create_day(date_str):
    """
    Ensures a date entry exists in the parent 'days' table.
    Returns the unique UUID (day_id) for that date.
    """
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM days WHERE date = ?", (date_str,))
        result = cursor.fetchone()
        
        if result:
            return result[0]
        else:
            new_id = str(uuid.uuid4())
            cursor.execute("INSERT INTO days (id, date) VALUES (?, ?)", (new_id, date_str))
            conn.commit()
            return new_id

def save_entry(entry_type, date_str, **data):
    """
    The Universal Saver.
    - Dynamically builds SQL based on the keys passed in **data.
    - Automatically handles the Parent (days) -> Child (module) relationship.
    """
    config = MODULE_CONFIG.get(entry_type)
    if not config:
        return False, f"Unknown entry type: {entry_type}"

    # Validation: Ensure 'content' isn't just whitespace if provided
    if 'content' in data and (not data['content'] or data['content'].strip() == ""):
        return False, "Error: Content cannot be empty."

    try:
        # Step 1: Ensure the 'day' exists and get its ID
        day_id = get_or_create_day(date_str)
        table = config['table']
        
        with sqlite3.connect(DB_NAME) as conn:
            cursor = conn.cursor()
            
            # Step 2: Check if an entry already exists for this day in the child table
            cursor.execute(f"SELECT id FROM {table} WHERE day_id = ?", (day_id,))
            existing = cursor.fetchone()

            # Separate keys (columns) and values for SQL construction
            columns = list(data.keys())
            values = list(data.values())

            if existing:
                # UPDATE: Dynamic generation: "SET col1 = ?, col2 = ?"
                set_clause = ", ".join([f"{col} = ?" for col in columns])
                query = f"UPDATE {table} SET {set_clause} WHERE day_id = ?"
                cursor.execute(query, values + [day_id])
                message = f"Existing {entry_type} updated."
            else:
                # INSERT: Dynamic generation: "(id, day_id, col1, col2) VALUES (?, ?, ?, ?)"
                all_cols = ["id", "day_id"] + columns
                placeholders = ", ".join(["?" for _ in all_cols])
                query = f"INSERT INTO {table} ({', '.join(all_cols)}) VALUES ({placeholders})"
                cursor.execute(query, [str(uuid.uuid4()), day_id] + values)
                message = f"New {entry_type} saved."
                
            conn.commit()
            return True, message
            
    except Exception as e:
        return False, f"Database Error: {str(e)}"

def get_entries(entry_type):
    """
    Retrieves all history for a module by joining with the 'days' table.
    """
    config = MODULE_CONFIG.get(entry_type)
    if not config:
        return []
    
    table = config['table']

    try:
        with sqlite3.connect(DB_NAME) as conn:
            cursor = conn.cursor()
            # Join module (Child) with days (Parent) to get the actual calendar date
            query = f"""
                SELECT d.date, t.content 
                FROM days d
                JOIN {table} t ON d.id = t.day_id
                ORDER BY d.date DESC
            """
            cursor.execute(query)
            return cursor.fetchall()
    except Exception as e:
        print(f"Retrieval Error: {e}")
        return []

def get_temporal_echoes(current_date):
    """
    Finds One-Line entries from 7 days ago, 30 days ago, and 1 year ago.
    """
    milestones = {
        "Last Week": "-7 days",
        "Last Month": "-30 days",
        "Last Year": "-1 year"
    }
    
    echoes = {}
    
    try:
        with sqlite3.connect(DB_NAME) as conn:
            cursor = conn.cursor()
            for label, period in milestones.items():
                # SQLite DATE function handles the temporal math
                query = """
                    SELECT d.date, t.content 
                    FROM days d
                    JOIN one_line_logs t ON d.id = t.day_id
                    WHERE d.date = DATE(?, ?)
                """
                cursor.execute(query, (current_date, period))
                result = cursor.fetchone()
                echoes[label] = result if result else (None, "Nothing logged for this milestone.")
        return echoes
    except Exception as e:
        print(f"Time-Machine Error: {e}")
        return {}
    
def get_config_value(key):
    """Helper to fetch a single value from app_metadata."""
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT value FROM app_metadata WHERE key = ?", (key,))
        result = cursor.fetchone()
        return result[0] if result else None

def get_logical_date():
    """
    Calculates the 'Logical Day' based on the rollover offset.
    If current time is before the rollover (e.g., 01:30 AM < 04:30 AM),
    it returns yesterday's date.
    """
    now = datetime.now()
    rollover_str = get_config_value('day_rollover_time') or "00:00"
    
    # Convert "04:30" string to a time object
    h, m = map(int, rollover_str.split(':'))
    rollover_time = time(h, m)

    # Compare current time with rollover time
    if now.time() < rollover_time:
        # We are in the "Night Owl" window, return yesterday
        logical_day = now.date() - timedelta(days=1)
    else:
        # We are in the standard day window
        logical_day = now.date()
        
    return str(logical_day)

def is_night_owl():
    """
    Checks if the current system time is within the 'Night Owl' window 
    (after midnight but before the rollover time).
    """
    now = datetime.now()
    rollover_str = get_config_value('day_rollover_time') or "00:00"
    h, m = map(int, rollover_str.split(':'))
    rollover_time = time(h, m)
    
    # Since time objects are compared from 00:00, this correctly
    # identifies the window between midnight and your offset.
    return now.time() < rollover_time

def get_day_name(date_str):
    """Returns the full day name (e.g., 'Monday') for a given YYYY-MM-DD string."""
    dt = datetime.strptime(date_str, '%Y-%m-%d')
    return dt.strftime('%A')

def get_entry_content(entry_type, date_str):
    """
    Fetches the content for a specific entry type on a specific date.
    Returns the content string if found, otherwise None.
    """
    config = MODULE_CONFIG.get(entry_type)
    if not config:
        return None
    
    table = config['table']
    try:
        with sqlite3.connect(DB_NAME) as conn:
            cursor = conn.cursor()
            query = f"""
                SELECT t.content 
                FROM {table} t
                JOIN days d ON t.day_id = d.id
                WHERE d.date = ?
            """
            cursor.execute(query, (date_str,))
            result = cursor.fetchone()
            return result[0] if result else None
    except Exception as e:
        print(f"Error fetching existing content: {e}")
        return None