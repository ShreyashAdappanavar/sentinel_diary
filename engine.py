import sqlite3
import uuid

DB_NAME = "entries.db"

def save_to_db(entry_type, content):
    """
    Unified function to save any entry.
    entry_type: 'one_line', 'productivity', or 'diary'
    content: The text from the UI
    """
    if not content or content.strip() == "":
        return False, "Content cannot be empty."

    try:
        with sqlite3.connect(DB_NAME) as conn:
            # Step 0: Ensure Foreign Keys work
            conn.execute("PRAGMA foreign_keys = ON;")
            cursor = conn.cursor()
            
            # Step 1: Create IDs (Using UUIDs for future-proofing)
            master_id = str(uuid.uuid4())
            entry_id = str(uuid.uuid4())

            # Step 2: Insert into Master Table
            cursor.execute(
                "INSERT INTO master_logs (id, entry_type) VALUES (?, ?)", 
                (master_id, entry_type)
            )
            
            # Step 3: Map type to specific table
            table_map = {
                'one_line': 'one_line_logs',
                'productivity': 'productivity_logs',
                'diary': 'diary_entries'
            }
            target_table = table_map[entry_type]
            
            # Step 4: Insert into Module Table
            cursor.execute(
                f"INSERT INTO {target_table} (id, log_id, content) VALUES (?, ?, ?)", 
                (entry_id, master_id, content)
            )
            
            conn.commit()
            return True, "Saved successfully!"
            
    except Exception as e:
        return False, f"Database Error: {str(e)}"
    
def get_entries(entry_type):
    """
    Fetches all entries for a specific type, 
    joining the master_logs with the specific module table.
    """
    table_map = {
        'one_line': 'one_line_logs',
        'productivity': 'productivity_logs',
        'diary': 'diary_entries'
    }
    target_table = table_map.get(entry_type)

    try:
        with sqlite3.connect(DB_NAME) as conn:
            cursor = conn.cursor()
            # The 'JOIN' operation: Connecting Master (Timestamp) with Module (Content)
            query = f"""
                SELECT m.created_at, t.content 
                FROM master_logs m
                JOIN {target_table} t ON m.id = t.log_id
                WHERE m.entry_type = ?
                ORDER BY m.created_at DESC
            """
            cursor.execute(query, (entry_type,))
            return cursor.fetchall()
    except Exception as e:
        print(f"Fetch Error: {e}")
        return []