import streamlit as st
import psycopg2
from datetime import date

st.set_page_config(page_title="Student Attendance", page_icon="📋")

# ---------- DB CONNECTION ----------
@st.cache_resource
def get_connection():
    return psycopg2.connect(
        host=st.secrets["DB_HOST"],
        dbname=st.secrets["DB_NAME"],
        user=st.secrets["DB_USER"],
        password=st.secrets["DB_PASS"],
        port=st.secrets.get("DB_PORT", "5432"),
        sslmode="require",
    )

def init_db():
    conn = get_connection()
    with conn.cursor() as cur:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS attendance (
                id SERIAL PRIMARY KEY,
                name TEXT NOT NULL,
                roll_no TEXT NOT NULL,
                att_date DATE NOT NULL,
                status TEXT NOT NULL
            );
        """)
        conn.commit()

def insert_record(name, roll_no, att_date, status):
    conn = get_connection()
    with conn.cursor() as cur:
        cur.execute(
            "INSERT INTO attendance (name, roll_no, att_date, status) VALUES (%s,%s,%s,%s)",
            (name, roll_no, att_date, status),
        )
        conn.commit()

def fetch_records():
    conn = get_connection()
    with conn.cursor() as cur:
        cur.execute("SELECT name, roll_no, att_date, status FROM attendance ORDER BY id DESC")
        return cur.fetchall()

# ---------- APP ----------
init_db()

st.title("📋 Student Attendance")

with st.form("attendance_form", clear_on_submit=True):
    name = st.text_input("Student Name")
    roll_no = st.text_input("Roll No")
    att_date = st.date_input("Date", value=date.today())
    status = st.selectbox("Status", ["Present", "Absent"])
    submitted = st.form_submit_button("Submit")

    if submitted:
        if name.strip() == "" or roll_no.strip() == "":
            st.warning("Please fill Name and Roll No.")
        else:
            insert_record(name, roll_no, att_date, status)
            st.success("Attendance recorded!")

st.subheader("All Records")
rows = fetch_records()
if rows:
    st.dataframe(
        rows,
        column_config=None,
        use_container_width=True,
        hide_index=True,
    )
else:
    st.info("No records yet.")
