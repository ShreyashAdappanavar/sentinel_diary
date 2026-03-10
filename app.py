import streamlit as st
from engine import save_to_db, get_entries # Update your import

# 1. Page Config
st.set_page_config(page_title="Sentinel MVP", layout="centered")

# 2. Define the Productivity Template
# This is the 'Auto-generated' part you wanted.
PROD_TEMPLATE = """### PRODUCTIVITY SOURCES (What worked?)
- 

### PRODUCTIVITY SINKS (What failed?)
- 

### CORE TAKEAWAY
- """

st.title("Sentinel: Life Ledger")
st.markdown("---")

# 3. Create Tabs for Navigation
tab_prod, tab_diary, tab_one = st.tabs(["Productivity Log", "Deep Diary", "One Line"])

# --- PRODUCTIVITY TAB ---
with tab_prod:
    st.header("Daily Productivity Audit")
    # Using a form ensures the page doesn't refresh until you hit Submit
    with st.form("prod_form", clear_on_submit=True):
        prod_content = st.text_area(
            "Analyze your day:", 
            value=PROD_TEMPLATE, 
            height=300
        )
        submit_prod = st.form_submit_button("Commit Audit")
        
        if submit_prod:
            success, msg = save_to_db('productivity', prod_content)
            if success:
                st.success(msg)
            else:
                st.error(msg)

    # --- INSIDE THE PRODUCTIVITY TAB (at the bottom) ---
    st.markdown("---")
    st.subheader("Recent Productivity Audits")
    history = get_entries('productivity')
    for date, content in history:
        with st.expander(f"Log from {date}"):
            st.text(content)

# --- DIARY TAB ---
with tab_diary:
    st.header("Unfiltered Thoughts")
    with st.form("diary_form", clear_on_submit=True):
        diary_content = st.text_area("Write anything...", height=400)
        submit_diary = st.form_submit_button("Archive Thought")
        
        if submit_diary:
            success, msg = save_to_db('diary', diary_content)
            if success:
                st.success(msg)
            else:
                st.error(msg)

    # --- INSIDE THE DIARY TAB (at the bottom) ---
    st.markdown("---")
    st.subheader("Archived Thoughts")
    history = get_entries('diary')
    for date, content in history:
        with st.expander(f"Thought from {date}"):
            st.write(content)

# --- ONE LINE TAB (Placeholder for now) ---
with tab_one:
    st.info("We will build the 5-Year 'One Line' view here next.")