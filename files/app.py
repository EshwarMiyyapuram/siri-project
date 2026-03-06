"""
Smart Medicine Reminder & Health Tracker
A modern, visually stunning Streamlit web application for health monitoring.
"""

import streamlit as st
import pandas as pd
import sqlite3
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from datetime import datetime, date
import os

# ─────────────────────────────────────────────
# PAGE CONFIG  (must be the very first st call)
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="Smart Medicine Reminder & Health Tracker",
    page_icon="💊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────
# CUSTOM CSS  – soft healthcare palette
# ─────────────────────────────────────────────
st.markdown(
    """
    <style>
    /* ── Google Font ── */
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500;600;700&family=DM+Serif+Display&display=swap');

    /* ── Root tokens ── */
    :root {
        --teal:      #0d9488;
        --teal-lt:   #ccfbf1;
        --teal-mid:  #14b8a6;
        --blue:      #3b82f6;
        --blue-lt:   #dbeafe;
        --green:     #22c55e;
        --green-lt:  #dcfce7;
        --rose:      #f43f5e;
        --rose-lt:   #ffe4e6;
        --amber:     #f59e0b;
        --amber-lt:  #fef3c7;
        --slate:     #475569;
        --slate-lt:  #f1f5f9;
        --white:     #ffffff;
        --card-r:    16px;
        --shadow:    0 4px 24px rgba(13,148,136,.10);
    }

    /* ── Global ── */
    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
        background: #f0fdfa;
    }

    /* ── Sidebar ── */
    section[data-testid="stSidebar"] {
        background: linear-gradient(175deg, #0f766e 0%, #0d9488 55%, #14b8a6 100%);
        border-right: none;
    }
    section[data-testid="stSidebar"] * { color: #fff !important; }
    section[data-testid="stSidebar"] .stRadio label {
        font-size: 1rem;
        font-weight: 500;
        padding: 0.5rem 0.8rem;
        border-radius: 10px;
        transition: background .2s;
    }
    section[data-testid="stSidebar"] .stRadio label:hover {
        background: rgba(255,255,255,.18);
    }

    /* ── Hero title ── */
    .hero-title {
        font-family: 'DM Serif Display', serif;
        font-size: 2.8rem;
        color: var(--teal);
        margin-bottom: .25rem;
        line-height: 1.15;
    }
    .hero-sub {
        font-size: 1.1rem;
        color: var(--slate);
        margin-bottom: 2rem;
    }

    /* ── Card ── */
    .card {
        background: var(--white);
        border-radius: var(--card-r);
        padding: 1.5rem 1.75rem;
        box-shadow: var(--shadow);
        margin-bottom: 1.25rem;
        border-left: 4px solid var(--teal);
    }
    .card-title {
        font-size: 1.1rem;
        font-weight: 600;
        color: var(--teal);
        margin-bottom: 1rem;
    }

    /* ── Stat badge ── */
    .stat-badge {
        display: inline-block;
        padding: .25rem .75rem;
        border-radius: 999px;
        font-size: .82rem;
        font-weight: 600;
    }
    .badge-green  { background: var(--green-lt);  color: #166534; }
    .badge-amber  { background: var(--amber-lt);  color: #92400e; }
    .badge-rose   { background: var(--rose-lt);   color: #9f1239; }
    .badge-blue   { background: var(--blue-lt);   color: #1e40af; }
    .badge-teal   { background: var(--teal-lt);   color: #115e59; }

    /* ── Section header ── */
    .section-header {
        font-family: 'DM Serif Display', serif;
        font-size: 1.6rem;
        color: var(--teal);
        border-bottom: 2px solid var(--teal-lt);
        padding-bottom: .4rem;
        margin-bottom: 1.25rem;
    }

    /* ── Welcome strip ── */
    .welcome-strip {
        background: linear-gradient(135deg, #0d9488 0%, #3b82f6 100%);
        border-radius: 20px;
        padding: 2rem 2.5rem;
        color: #fff;
        margin-bottom: 2rem;
    }
    .welcome-strip h2 { margin: 0 0 .4rem; font-size: 1.7rem; }
    .welcome-strip p  { margin: 0; opacity: .88; font-size: 1rem; }

    /* ── Info pill ── */
    .info-pill {
        background: var(--teal-lt);
        color: var(--teal);
        border-radius: 10px;
        padding: .6rem 1rem;
        font-weight: 500;
        font-size: .9rem;
        display: inline-block;
        margin: .25rem;
    }

    /* ── Dataframe ── */
    .stDataFrame { border-radius: 12px; overflow: hidden; }

    /* ── Buttons ── */
    .stButton > button {
        background: linear-gradient(135deg, var(--teal), var(--blue));
        color: #fff;
        border: none;
        border-radius: 10px;
        padding: .55rem 1.4rem;
        font-weight: 600;
        font-size: .95rem;
        transition: opacity .2s, transform .15s;
    }
    .stButton > button:hover { opacity: .88; transform: translateY(-1px); }

    /* ── Input labels ── */
    label { font-weight: 500 !important; color: var(--slate) !important; }

    /* ── Metrics override ── */
    [data-testid="stMetric"] {
        background: var(--white);
        border-radius: 14px;
        padding: 1rem 1.25rem;
        box-shadow: var(--shadow);
    }
    [data-testid="stMetricLabel"] { color: var(--slate) !important; font-weight: 500; }
    [data-testid="stMetricValue"] { color: var(--teal) !important; font-weight: 700; }

    /* ── Divider ── */
    hr { border-color: var(--teal-lt); }
    </style>
    """,
    unsafe_allow_html=True,
)

# ─────────────────────────────────────────────
# DATABASE  – SQLite helpers
# ─────────────────────────────────────────────
DB_PATH = "health_tracker.db"


def get_connection():
    """Return a SQLite connection."""
    return sqlite3.connect(DB_PATH, check_same_thread=False)


def init_db():
    """Create tables if they don't exist."""
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS medicines (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            name      TEXT    NOT NULL,
            dosage    TEXT    NOT NULL,
            time      TEXT    NOT NULL,
            added_on  TEXT    NOT NULL
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS health_records (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            date            TEXT NOT NULL,
            blood_pressure  TEXT,
            sugar_level     REAL,
            heart_rate      INTEGER
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS user_profile (
            id     INTEGER PRIMARY KEY,
            name   TEXT,
            age    INTEGER,
            weight REAL
        )
        """
    )

    conn.commit()
    conn.close()


# ── Medicine CRUD ──────────────────────────────
def add_medicine(name: str, dosage: str, time_str: str) -> None:
    conn = get_connection()
    conn.execute(
        "INSERT INTO medicines (name, dosage, time, added_on) VALUES (?, ?, ?, ?)",
        (name, dosage, time_str, datetime.now().strftime("%Y-%m-%d")),
    )
    conn.commit()
    conn.close()


def get_medicines() -> pd.DataFrame:
    conn = get_connection()
    df = pd.read_sql("SELECT * FROM medicines ORDER BY id DESC", conn)
    conn.close()
    return df


def delete_medicine(med_id: int) -> None:
    conn = get_connection()
    conn.execute("DELETE FROM medicines WHERE id = ?", (med_id,))
    conn.commit()
    conn.close()


# ── Health records CRUD ───────────────────────
def add_health_record(date_str: str, bp: str, sugar: float, hr: int) -> None:
    conn = get_connection()
    conn.execute(
        "INSERT INTO health_records (date, blood_pressure, sugar_level, heart_rate) VALUES (?, ?, ?, ?)",
        (date_str, bp, sugar, hr),
    )
    conn.commit()
    conn.close()


def get_health_records() -> pd.DataFrame:
    conn = get_connection()
    df = pd.read_sql("SELECT * FROM health_records ORDER BY date DESC", conn)
    conn.close()
    return df


# ── User profile CRUD ─────────────────────────
def save_profile(name: str, age: int, weight: float) -> None:
    conn = get_connection()
    conn.execute("DELETE FROM user_profile")
    conn.execute(
        "INSERT INTO user_profile (id, name, age, weight) VALUES (1, ?, ?, ?)",
        (name, age, weight),
    )
    conn.commit()
    conn.close()


def load_profile() -> dict:
    conn = get_connection()
    cur = conn.execute("SELECT name, age, weight FROM user_profile WHERE id = 1")
    row = cur.fetchone()
    conn.close()
    if row:
        return {"name": row[0], "age": row[1], "weight": row[2]}
    return {"name": "", "age": 30, "weight": 70.0}


# ─────────────────────────────────────────────
# CHART HELPERS  (matplotlib)
# ─────────────────────────────────────────────
PALETTE = dict(bp="#14b8a6", sugar="#3b82f6", hr="#f43f5e")


def _base_fig(title: str, color: str):
    fig, ax = plt.subplots(figsize=(6, 3))
    fig.patch.set_facecolor("#f0fdfa")
    ax.set_facecolor("#f8fffd")
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines[["left", "bottom"]].set_color("#cbd5e1")
    ax.tick_params(colors="#475569")
    ax.set_title(title, fontsize=13, fontweight="bold", color="#0f766e", pad=10)
    return fig, ax


def chart_blood_pressure(df: pd.DataFrame):
    fig, ax = _base_fig("🩺 Blood Pressure Trend", PALETTE["bp"])
    if df.empty:
        ax.text(0.5, 0.5, "No data yet", ha="center", va="center", color="#94a3b8")
        return fig
    # Extract systolic from "120/80" format; skip rows that don't match
    systolic, diastolic, dates = [], [], []
    for _, row in df.iterrows():
        try:
            s, d = map(int, str(row["blood_pressure"]).split("/"))
            systolic.append(s)
            diastolic.append(d)
            dates.append(row["date"])
        except Exception:
            pass
    if not dates:
        ax.text(0.5, 0.5, "No valid BP data", ha="center", va="center", color="#94a3b8")
        return fig
    ax.plot(dates, systolic, marker="o", color=PALETTE["bp"], lw=2.5, label="Systolic")
    ax.plot(dates, diastolic, marker="s", color="#0d9488", lw=2, linestyle="--", label="Diastolic")
    ax.fill_between(dates, systolic, diastolic, alpha=0.08, color=PALETTE["bp"])
    ax.legend(fontsize=9)
    plt.xticks(rotation=30, ha="right", fontsize=8)
    plt.tight_layout()
    return fig


def chart_sugar(df: pd.DataFrame):
    fig, ax = _base_fig("🩸 Sugar Level Trend (mg/dL)", PALETTE["sugar"])
    if df.empty or df["sugar_level"].isna().all():
        ax.text(0.5, 0.5, "No data yet", ha="center", va="center", color="#94a3b8")
        return fig
    valid = df.dropna(subset=["sugar_level"])
    ax.plot(valid["date"], valid["sugar_level"], marker="o", color=PALETTE["sugar"], lw=2.5)
    ax.fill_between(valid["date"], valid["sugar_level"], alpha=0.12, color=PALETTE["sugar"])
    ax.axhline(140, color="#f59e0b", lw=1.5, linestyle="--", label="High threshold (140)")
    ax.legend(fontsize=9)
    plt.xticks(rotation=30, ha="right", fontsize=8)
    plt.tight_layout()
    return fig


def chart_heart_rate(df: pd.DataFrame):
    fig, ax = _base_fig("❤️ Heart Rate Trend (BPM)", PALETTE["hr"])
    if df.empty or df["heart_rate"].isna().all():
        ax.text(0.5, 0.5, "No data yet", ha="center", va="center", color="#94a3b8")
        return fig
    valid = df.dropna(subset=["heart_rate"])
    ax.plot(valid["date"], valid["heart_rate"], marker="o", color=PALETTE["hr"], lw=2.5)
    ax.fill_between(valid["date"], valid["heart_rate"], alpha=0.10, color=PALETTE["hr"])
    ax.axhspan(60, 100, alpha=0.06, color="#22c55e", label="Normal range (60–100)")
    ax.legend(fontsize=9)
    plt.xticks(rotation=30, ha="right", fontsize=8)
    plt.tight_layout()
    return fig


# ─────────────────────────────────────────────
# SIDEBAR NAVIGATION
# ─────────────────────────────────────────────
def sidebar():
    with st.sidebar:
        st.markdown(
            "<h2 style='font-family:DM Serif Display,serif;font-size:1.5rem;margin-bottom:.25rem'>💊 MedTrack</h2>",
            unsafe_allow_html=True,
        )
        st.markdown(
            "<p style='font-size:.85rem;opacity:.8;margin-bottom:1.5rem'>Your personal health companion</p>",
            unsafe_allow_html=True,
        )
        st.markdown("---")
        nav = st.radio(
            "Navigate",
            ["🏠  Home", "👤  Profile", "💊  Add Medicine", "🩺  Health Tracker", "📊  Dashboard"],
            label_visibility="collapsed",
        )
        st.markdown("---")
        st.markdown(
            "<p style='font-size:.75rem;opacity:.65;text-align:center'>© 2025 MedTrack · Stay Healthy</p>",
            unsafe_allow_html=True,
        )
    return nav


# ─────────────────────────────────────────────
# PAGE: HOME
# ─────────────────────────────────────────────
def page_home():
    profile = load_profile()
    name_disp = profile["name"] if profile["name"] else "Friend"

    st.markdown(
        f"""
        <div class="welcome-strip">
            <h2>👋 Welcome back, {name_disp}!</h2>
            <p>Track your medicines, monitor your vitals, and stay on top of your health — all in one place.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<p class="section-header">📋 Today\'s Snapshot</p>', unsafe_allow_html=True)

    meds_df = get_medicines()
    health_df = get_health_records()
    today_str = date.today().strftime("%Y-%m-%d")
    today_health = health_df[health_df["date"] == today_str] if not health_df.empty else pd.DataFrame()

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("💊 Total Medicines", len(meds_df))
    with col2:
        st.metric("📅 Health Records", len(health_df))
    with col3:
        hr_val = int(today_health["heart_rate"].iloc[0]) if not today_health.empty and today_health["heart_rate"].notna().any() else "—"
        st.metric("❤️ Today's Heart Rate", f"{hr_val} BPM" if hr_val != "—" else "—")

    st.markdown("<br>", unsafe_allow_html=True)

    c1, c2 = st.columns(2)

    with c1:
        st.markdown(
            """
            <div class="card">
                <div class="card-title">💊 Today's Medicines</div>
            """,
            unsafe_allow_html=True,
        )
        if meds_df.empty:
            st.info("No medicines added yet. Go to **Add Medicine** to get started.")
        else:
            for _, row in meds_df.iterrows():
                st.markdown(
                    f"""
                    <div style="display:flex;justify-content:space-between;align-items:center;
                                padding:.5rem 0;border-bottom:1px solid #f0fdfa;">
                        <span style="font-weight:600;color:#0f766e">{row['name']}</span>
                        <span class="info-pill">{row['dosage']} · {row['time']}</span>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
        st.markdown("</div>", unsafe_allow_html=True)

    with c2:
        st.markdown(
            '<div class="card"><div class="card-title">🩺 Today\'s Vitals</div>',
            unsafe_allow_html=True,
        )
        if today_health.empty:
            st.info("No vitals logged today. Go to **Health Tracker** to add.")
        else:
            row = today_health.iloc[0]
            st.markdown(
                f"""
                <div style="display:grid;gap:.6rem;margin-top:.5rem">
                    <div class="stat-badge badge-teal">🩺 BP: {row['blood_pressure']}</div><br>
                    <div class="stat-badge badge-blue">🩸 Sugar: {row['sugar_level']} mg/dL</div><br>
                    <div class="stat-badge badge-rose">❤️ Heart Rate: {row['heart_rate']} BPM</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        st.markdown("</div>", unsafe_allow_html=True)

    # Health tips strip
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<p class="section-header">💡 Quick Health Tips</p>', unsafe_allow_html=True)
    tips = [
        ("🥤", "Stay Hydrated", "Drink at least 8 glasses of water daily to maintain energy and focus."),
        ("🚶", "Walk Daily", "Even 30 minutes of walking reduces cardiovascular risk significantly."),
        ("😴", "Quality Sleep", "Aim for 7–9 hours of sleep; poor sleep elevates blood pressure."),
        ("🥗", "Eat Smart", "Fill half your plate with vegetables and whole grains every meal."),
    ]
    cols = st.columns(4)
    for col, (icon, title, desc) in zip(cols, tips):
        with col:
            st.markdown(
                f"""
                <div class="card" style="border-left-color:#3b82f6;text-align:center;padding:1.2rem">
                    <div style="font-size:2rem">{icon}</div>
                    <div style="font-weight:700;color:#1e40af;margin:.4rem 0">{title}</div>
                    <div style="font-size:.82rem;color:#475569">{desc}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )


# ─────────────────────────────────────────────
# PAGE: PROFILE
# ─────────────────────────────────────────────
def page_profile():
    st.markdown('<p class="hero-title">👤 User Profile</p>', unsafe_allow_html=True)
    st.markdown('<p class="hero-sub">Update your personal health information below.</p>', unsafe_allow_html=True)

    profile = load_profile()

    with st.form("profile_form"):
        st.markdown('<div class="card"><div class="card-title">📋 Personal Details</div>', unsafe_allow_html=True)
        c1, c2, c3 = st.columns(3)
        with c1:
            name = st.text_input("Full Name", value=profile["name"], placeholder="e.g. Jane Doe")
        with c2:
            age = st.number_input("Age", min_value=1, max_value=120, value=int(profile["age"]))
        with c3:
            weight = st.number_input("Weight (kg)", min_value=1.0, max_value=300.0, value=float(profile["weight"]), step=0.5)
        st.markdown("</div>", unsafe_allow_html=True)

        submitted = st.form_submit_button("💾 Save Profile")
        if submitted:
            if not name.strip():
                st.error("Please enter your name.")
            else:
                save_profile(name.strip(), age, weight)
                st.success(f"✅ Profile saved! Hello, {name.strip()}!")

    # Display profile summary card if data exists
    if profile["name"]:
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown(
            f"""
            <div class="card">
                <div class="card-title">📊 Your Profile Summary</div>
                <div style="display:flex;gap:1rem;flex-wrap:wrap">
                    <span class="info-pill">🙍 {profile['name']}</span>
                    <span class="info-pill">🎂 {profile['age']} years</span>
                    <span class="info-pill">⚖️ {profile['weight']} kg</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )


# ─────────────────────────────────────────────
# PAGE: ADD MEDICINE
# ─────────────────────────────────────────────
def page_medicines():
    st.markdown('<p class="hero-title">💊 Medicine Reminder</p>', unsafe_allow_html=True)
    st.markdown('<p class="hero-sub">Manage your daily medications in one place.</p>', unsafe_allow_html=True)

    with st.form("medicine_form", clear_on_submit=True):
        st.markdown('<div class="card"><div class="card-title">➕ Add New Medicine</div>', unsafe_allow_html=True)
        c1, c2, c3 = st.columns(3)
        with c1:
            med_name = st.text_input("Medicine Name", placeholder="e.g. Paracetamol")
        with c2:
            dosage = st.text_input("Dosage", placeholder="e.g. 500mg")
        with c3:
            med_time = st.text_input("Time to Take", placeholder="e.g. 08:00 AM")
        st.markdown("</div>", unsafe_allow_html=True)

        submitted = st.form_submit_button("💊 Add Medicine")
        if submitted:
            if not med_name.strip() or not dosage.strip() or not med_time.strip():
                st.error("Please fill in all fields.")
            else:
                add_medicine(med_name.strip(), dosage.strip(), med_time.strip())
                st.success(f"✅ {med_name} added successfully!")

    # Display medicine list
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<p class="section-header">📋 Your Medicine List</p>', unsafe_allow_html=True)

    meds_df = get_medicines()
    if meds_df.empty:
        st.info("No medicines added yet. Use the form above to add your first medicine.")
    else:
        # Rename columns for display
        display_df = meds_df[["id", "name", "dosage", "time", "added_on"]].copy()
        display_df.columns = ["ID", "Medicine", "Dosage", "Time", "Added On"]
        st.dataframe(display_df, use_container_width=True, hide_index=True)

        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown('<div class="card"><div class="card-title">🗑️ Delete a Medicine</div>', unsafe_allow_html=True)
        col1, col2 = st.columns([2, 1])
        with col1:
            med_ids = meds_df["id"].tolist()
            med_labels = [f"ID {row['id']} – {row['name']} ({row['dosage']})" for _, row in meds_df.iterrows()]
            selected_label = st.selectbox("Select medicine to delete", med_labels)
        with col2:
            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("🗑️ Delete Selected"):
                idx = med_labels.index(selected_label)
                delete_medicine(med_ids[idx])
                st.success("Medicine deleted.")
                st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# PAGE: HEALTH TRACKER
# ─────────────────────────────────────────────
def page_health_tracker():
    st.markdown('<p class="hero-title">🩺 Health Tracker</p>', unsafe_allow_html=True)
    st.markdown('<p class="hero-sub">Log your daily vitals and keep a close eye on your health trends.</p>', unsafe_allow_html=True)

    with st.form("health_form", clear_on_submit=True):
        st.markdown('<div class="card"><div class="card-title">📝 Log Today\'s Vitals</div>', unsafe_allow_html=True)
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            record_date = st.date_input("Date", value=date.today())
        with c2:
            bp = st.text_input("Blood Pressure", placeholder="e.g. 120/80")
        with c3:
            sugar = st.number_input("Sugar Level (mg/dL)", min_value=0.0, max_value=800.0, step=1.0, value=100.0)
        with c4:
            hr = st.number_input("Heart Rate (BPM)", min_value=0, max_value=250, step=1, value=72)
        st.markdown("</div>", unsafe_allow_html=True)

        submitted = st.form_submit_button("💾 Save Record")
        if submitted:
            if not bp.strip():
                st.error("Please enter blood pressure (e.g. 120/80).")
            else:
                try:
                    sys_val, dia_val = map(int, bp.strip().split("/"))
                    if not (0 < sys_val < 300 and 0 < dia_val < 200):
                        raise ValueError
                    add_health_record(str(record_date), bp.strip(), sugar, int(hr))
                    st.success(f"✅ Health record saved for {record_date}!")
                except ValueError:
                    st.error("Blood pressure must be in the format Systolic/Diastolic (e.g. 120/80).")

    # Latest records
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<p class="section-header">📅 Recent Health Records</p>', unsafe_allow_html=True)

    health_df = get_health_records()
    if health_df.empty:
        st.info("No records yet. Log your first vitals above.")
    else:
        display_df = health_df[["date", "blood_pressure", "sugar_level", "heart_rate"]].copy()
        display_df.columns = ["Date", "Blood Pressure", "Sugar Level (mg/dL)", "Heart Rate (BPM)"]
        st.dataframe(display_df.head(10), use_container_width=True, hide_index=True)

        # Status analysis for latest entry
        latest = health_df.iloc[0]
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown('<div class="card"><div class="card-title">📊 Latest Status Analysis</div>', unsafe_allow_html=True)

        cc1, cc2, cc3 = st.columns(3)
        with cc1:
            try:
                sys_v, _ = map(int, str(latest["blood_pressure"]).split("/"))
                if sys_v < 120:
                    bp_badge, bp_label = "badge-green", "Normal ✅"
                elif sys_v < 130:
                    bp_badge, bp_label = "badge-amber", "Elevated ⚠️"
                else:
                    bp_badge, bp_label = "badge-rose", "High ❗"
            except Exception:
                bp_badge, bp_label = "badge-blue", "Unknown"
            st.markdown(f'<div class="card" style="text-align:center"><b>Blood Pressure</b><br><br><span class="stat-badge {bp_badge}">{bp_label}</span></div>', unsafe_allow_html=True)

        with cc2:
            sugar_v = float(latest["sugar_level"]) if latest["sugar_level"] else 0
            if sugar_v < 100:
                s_badge, s_label = "badge-green", "Normal ✅"
            elif sugar_v < 140:
                s_badge, s_label = "badge-amber", "Pre-diabetic ⚠️"
            else:
                s_badge, s_label = "badge-rose", "High ❗"
            st.markdown(f'<div class="card" style="text-align:center"><b>Sugar Level</b><br><br><span class="stat-badge {s_badge}">{s_label}</span></div>', unsafe_allow_html=True)

        with cc3:
            hr_v = int(latest["heart_rate"]) if latest["heart_rate"] else 0
            if 60 <= hr_v <= 100:
                h_badge, h_label = "badge-green", "Normal ✅"
            elif hr_v < 60:
                h_badge, h_label = "badge-blue", "Low ⬇️"
            else:
                h_badge, h_label = "badge-rose", "High ❗"
            st.markdown(f'<div class="card" style="text-align:center"><b>Heart Rate</b><br><br><span class="stat-badge {h_badge}">{h_label}</span></div>', unsafe_allow_html=True)

        st.markdown("</div>", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# PAGE: DASHBOARD
# ─────────────────────────────────────────────
def page_dashboard():
    st.markdown('<p class="hero-title">📊 Health Dashboard</p>', unsafe_allow_html=True)
    st.markdown('<p class="hero-sub">Visualize your health trends and spot patterns over time.</p>', unsafe_allow_html=True)

    health_df = get_health_records()

    if health_df.empty:
        st.warning("No health records found. Start logging in the **Health Tracker** section!")
        return

    # Reverse for chronological chart order
    chart_df = health_df.sort_values("date")

    # Summary metrics
    st.markdown('<p class="section-header">📈 Summary Metrics</p>', unsafe_allow_html=True)
    m1, m2, m3, m4 = st.columns(4)
    with m1:
        st.metric("📅 Total Records", len(health_df))
    with m2:
        avg_hr = health_df["heart_rate"].dropna().mean()
        st.metric("❤️ Avg Heart Rate", f"{avg_hr:.0f} BPM" if not pd.isna(avg_hr) else "—")
    with m3:
        avg_sugar = health_df["sugar_level"].dropna().mean()
        st.metric("🩸 Avg Sugar Level", f"{avg_sugar:.1f} mg/dL" if not pd.isna(avg_sugar) else "—")
    with m4:
        st.metric("🩺 Latest BP", health_df.iloc[0]["blood_pressure"] or "—")

    # Charts
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<p class="section-header">📉 Trend Charts</p>', unsafe_allow_html=True)

    cc1, cc2 = st.columns(2)
    with cc1:
        st.pyplot(chart_blood_pressure(chart_df))
    with cc2:
        st.pyplot(chart_sugar(chart_df))

    st.markdown("<br>", unsafe_allow_html=True)
    c_hr, c_gap = st.columns([2, 1])
    with c_hr:
        st.pyplot(chart_heart_rate(chart_df))

    # Full history table
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<p class="section-header">📋 Full Health History</p>', unsafe_allow_html=True)
    display = health_df[["date", "blood_pressure", "sugar_level", "heart_rate"]].copy()
    display.columns = ["Date", "Blood Pressure", "Sugar (mg/dL)", "Heart Rate (BPM)"]
    st.dataframe(display, use_container_width=True, hide_index=True)

    # Download
    csv_data = display.to_csv(index=False).encode("utf-8")
    st.download_button(
        "⬇️ Download CSV",
        data=csv_data,
        file_name="health_records.csv",
        mime="text/csv",
    )


# ─────────────────────────────────────────────
# MAIN ENTRY POINT
# ─────────────────────────────────────────────
def main():
    init_db()
    nav = sidebar()

    if nav == "🏠  Home":
        page_home()
    elif nav == "👤  Profile":
        page_profile()
    elif nav == "💊  Add Medicine":
        page_medicines()
    elif nav == "🩺  Health Tracker":
        page_health_tracker()
    elif nav == "📊  Dashboard":
        page_dashboard()


if __name__ == "__main__":
    main()
