import sqlite3
import uuid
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