"""
Sentinel Configuration File
Centralized settings for database schema and UI templates.
"""

# --- DATABASE CONFIGURATION ---
DB_NAME = "entries.db"

# MODULE_CONFIG defines how each feature maps to the database.
# 'table': The name of the SQLite table.
# 'cols': The columns available for that module (excluding id and day_id).
MODULE_CONFIG = {
    'diary': {
        'table': 'diary_entries',
        'cols': ['content']
    },
    'one_line': {
        'table': 'one_line_logs',
        'cols': ['content']
    },
    'productivity': {
        'table': 'productivity_logs',
        'cols': ['content', 'is_office_day']
    }
}

# --- UI TEMPLATES ---

# Office Days Template
OFFICE_TEMPLATE = """DATE: 
DAY: 

GENERAL_NOTES
- 

ACTIVITY LOG

MORNING (wake → office start)
- 
- 

OFFICE — FIRST HALF
- 
- 

OFFICE — SECOND HALF
- 
- 

AFTER OFFICE (until sleep)
- 
- 

DISTRACTION_TYPES
[ ] phone
[ ] youtube
[ ] social media
[ ] browsing
[ ] whatsapp
[ ] day dreaming about situations in the future 
    without taking any meaningful actions towards 
    making that a reality
[ ] private_browser 
[ ] solo_reset (BM) 
[ ] anxiety_loops
[ ] other:

BIGGEST_BLOCKER: 
"""

# SLEEP_HOURS: 
# SLEEP_QUALITY (1–5): 

# ENERGY_MORNING (1–5): 
# ENERGY_AFTERNOON (1–5): 
# ENERGY_NIGHT (1–5): 

# CAFFEINE: 
# 0 / 1 / 2 / 3+ 

# MOOD (1–5): 
# DAY_RATING (1–5): 

# Non-Office Days Template
NON_OFFICE_TEMPLATE = """DATE: 
DAY: 

GENERAL_NOTES
- 

ACTIVITY LOG

MORNING
- 
- 

AFTERNOON
- 
- 

EVENING
- 
- 

NIGHT
- 
- 

DISTRACTION_TYPES
[ ] phone
[ ] youtube
[ ] social media
[ ] browsing
[ ] whatsapp
[ ] day dreaming about situations in the future 
    without taking any meaningful actions towards 
    making that a reality
[ ] private_browser
[ ] solo_reset (BM) 
[ ] anxiety_loops
[ ] other:

BIGGEST_BLOCKER: 
"""