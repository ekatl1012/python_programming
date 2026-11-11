import os
import sqlite3

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "jo_un.db")

def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS advice (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                text TEXT NOT NULL
            )
        """)

def save_joun(text):
    if not text:
        return
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("INSERT INTO advice (text) VALUES (?)", (text,))

def load_joun():
    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.cursor()
        cur.execute("SELECT text FROM advice ORDER BY id DESC")
        return [row[0] for row in cur.fetchall()]