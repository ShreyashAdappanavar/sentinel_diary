import sqlite3

def get_earliest_date():
    try:
        conn = sqlite3.connect('entries.db')
        cursor = conn.cursor()
        
        # We query the 'days' table which acts as our anchor
        cursor.execute("SELECT MIN(date) FROM days")
        result = cursor.fetchone()[0]
        
        if result:
            print(f"\n>>> Your earliest entry was on: {result}")
            return result
        else:
            print("\n>>> No data found in the 'days' table yet.")
            return None
            
    except sqlite3.OperationalError:
        print("\n>>> Error: 'days' table doesn't exist yet. Initialize your DB first.")
    finally:
        conn.close()

if __name__ == "__main__":
    get_earliest_date()