import sqlite3
import json
from pathlib import Path

DB_FILE = Path.home() / ".kaliguru" / "kaliguru.db"

def get_db_connection():
    DB_FILE.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()

    # User Profile table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS profile (
            id INTEGER PRIMARY KEY,
            username TEXT,
            level TEXT,
            cert_goal TEXT,
            weak_areas TEXT,
            last_assessment_date TEXT
        )
    ''')

    # Assessment History table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS assessments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            score INTEGER,
            results_json TEXT
        )
    ''')

    # Roadmaps table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS roadmaps (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cert TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            roadmap_json TEXT
        )
    ''')

    conn.commit()
    conn.close()

def save_profile(username, level, cert_goal, weak_areas):
    conn = get_db_connection()
    cursor = conn.cursor()
    # Assuming single user for CLI
    cursor.execute("DELETE FROM profile")
    cursor.execute('''
        INSERT INTO profile (id, username, level, cert_goal, weak_areas)
        VALUES (1, ?, ?, ?, ?)
    ''', (username, level, cert_goal, json.dumps(weak_areas)))
    conn.commit()
    conn.close()

def get_profile():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM profile WHERE id = 1")
    row = cursor.fetchone()
    conn.close()
    if row:
        return dict(row)
    return None

def save_roadmap(cert, roadmap_json):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO roadmaps (cert, roadmap_json)
        VALUES (?, ?)
    ''', (cert, json.dumps(roadmap_json)))
    conn.commit()
    conn.close()

def get_latest_roadmap(cert=None):
    conn = get_db_connection()
    cursor = conn.cursor()
    if cert:
        cursor.execute("SELECT * FROM roadmaps WHERE cert = ? ORDER BY created_at DESC LIMIT 1", (cert,))
    else:
        cursor.execute("SELECT * FROM roadmaps ORDER BY created_at DESC LIMIT 1")
    row = cursor.fetchone()
    conn.close()
    if row:
        return dict(row)
    return None
