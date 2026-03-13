import streamlit as st
from datetime import date
from engine import save_entry, get_entries, get_temporal_echoes
from config import OFFICE_TEMPLATE, NON_OFFICE_TEMPLATE

# --- PAGE CONFIGURATION ---
st.set_page_config(
    page_title="SENTINEL // Life Ledger",
    page_icon="🌌",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# --- CUSTOM CINEMATIC STYLING ---
st.markdown("""
    <style>
    /* Dark Theme Base */
    .stApp {
        background-color: #0E1117;
        color: #E0E0E0;
    }
    /* Headers */
    h1, h2, h3 {
        font-family: 'Inter', sans-serif;
        letter-spacing: -0.5px;
        color: #FFFFFF;
    }
    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 24px;
    }
    .stTabs [data-baseweb="tab"] {
        height: 50px;
        white-space: pre-wrap;
        font-weight: 600;
        font-size: 16px;
    }
    /* Text Areas */
    .stTextArea textarea {
        background-color: #161B22 !important;
        color: #C9D1D9 !important;
        border: 1px solid #30363D !important;
        border-radius: 8px;
        font-family: 'Courier New', monospace;
    }
    /* Metric Cards */
    [data-testid="stMetricValue"] {
        font-size: 20px;
        color: #58A6FF;
    }
    </style>
    """, unsafe_allow_html=True)

# --- HEADER ---
st.title("🌌 SENTINEL")
today = date.today()
st.caption(f"SYSTEM DATE: {today.strftime('%A, %d %B %Y')} | LOCATION: GURUGRAM")

# --- NAVIGATION TABS ---
tab_one, tab_prod, tab_diary = st.tabs([
    "📍 TIME MACHINE", 
    "📊 PRODUCTIVITY AUDIT", 
    "🖋️ DEEP DIARY"
])

# --- 1. ONE LINE / TIME MACHINE ---
with tab_one:
    st.subheader("The Five Year Line")
    
    with st.form("one_line_form", clear_on_submit=True):
        content = st.text_input("One sentence to anchor today:", placeholder="What defines today?")
        if st.form_submit_button("COMMIT ENTRY"):
            success, msg = save_entry('one_line', str(today), content=content)
            if success: st.success(msg)
            else: st.error(msg)

    st.markdown("---")
    st.subheader("Temporal Echoes")
    echoes = get_temporal_echoes(str(today))
    
    col1, col2, col3 = st.columns(3)
    for i, (label, data) in enumerate(echoes.items()):
        cols = [col1, col2, col3]
        with cols[i]:
            st.metric(label, "Retrieved")
            date_val, text = data
            if date_val:
                st.caption(f"Recorded on: {date_val}")
                st.info(text)
            else:
                st.warning(text)

# --- 2. PRODUCTIVITY AUDIT ---
with tab_prod:
    col_l, col_r = st.columns([2, 1])
    
    with col_l:
        st.subheader("Daily Audit")
        day_type = st.selectbox("Log Type", ["Office Day", "Non-Office Day"])
        template = OFFICE_TEMPLATE if day_type == "Office Day" else NON_OFFICE_TEMPLATE
        is_office = 1 if day_type == "Office Day" else 0

        with st.form("prod_form"):
            content = st.text_area("Structured Log:", value=template, height=600)
            if st.form_submit_button("SYNC AUDIT"):
                success, msg = save_entry('productivity', str(today), content=content, is_office_day=is_office)
                if success: st.success(msg)
                else: st.error(msg)

    with col_r:
        st.subheader("Audit History")
        history = get_entries('productivity')
        for date_str, text in history[:10]: # Show last 10
            with st.expander(f"Log: {date_str}"):
                st.text(text)

# --- 3. DEEP DIARY ---
with tab_diary:
    col_dl, col_dr = st.columns([3, 1])
    
    with col_dl:
        st.subheader("Deep Thought")
        with st.form("diary_form"):
            content = st.text_area("Unfiltered flow:", height=500, placeholder="Start typing...")
            if st.form_submit_button("ARCHIVE THOUGHT"):
                success, msg = save_entry('diary', str(today), content=content)
                if success: st.success(msg)
                else: st.error(msg)

    with col_dr:
        st.subheader("History")
        diary_history = get_entries('diary')
        for date_str, text in diary_history:
            with st.expander(f"Entry: {date_str}"):
                st.write(text)

# --- FOOTER ---
st.markdown("---")
st.caption("Sentinel Alpha v2.0 // Local-First Relational Architecture")