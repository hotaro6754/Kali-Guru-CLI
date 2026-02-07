import sqlite3
import json
from datetime import datetime
from .config import DB_FILE, CONFIG_DIR

def get_connection():
    if not CONFIG_DIR.exists():
        CONFIG_DIR.mkdir(parents=True)
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS profile (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            skill_level TEXT,
            certification_goal TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS assessment (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            profile_id INTEGER,
            score REAL,
            skill_area TEXT,
            result_json TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (profile_id) REFERENCES profile (id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS roadmap (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            profile_id INTEGER,
            cert_type TEXT,
            roadmap_json TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (profile_id) REFERENCES profile (id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS chat_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            profile_id INTEGER,
            role TEXT,
            content TEXT,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (profile_id) REFERENCES profile (id)
        )
    """)

    conn.commit()
    conn.close()

def get_profile():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM profile ORDER BY id DESC LIMIT 1")
    profile = cursor.fetchone()
    conn.close()
    return profile

def update_profile(name=None, skill_level=None, certification_goal=None):
    conn = get_connection()
    cursor = conn.cursor()
    profile = get_profile()

    if profile:
        cursor.execute("""
            UPDATE profile
            SET name = COALESCE(?, name),
                skill_level = COALESCE(?, skill_level),
                certification_goal = COALESCE(?, certification_goal)
            WHERE id = ?
        """, (name, skill_level, certification_goal, profile['id']))
    else:
        cursor.execute("""
            INSERT INTO profile (name, skill_level, certification_goal)
            VALUES (?, ?, ?)
        """, (name or "Unknown", skill_level or "Beginner", certification_goal or "OSCP"))

    conn.commit()
    conn.close()

def add_assessment(score, skill_area, result_data):
    profile = get_profile()
    if not profile: update_profile()
    profile = get_profile()

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO assessment (profile_id, score, skill_area, result_json)
        VALUES (?, ?, ?, ?)
    """, (profile['id'], score, skill_area, json.dumps(result_data)))
    conn.commit()
    conn.close()

def save_roadmap(cert_type, roadmap_data):
    profile = get_profile()
    if not profile: update_profile()
    profile = get_profile()

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO roadmap (profile_id, cert_type, roadmap_json)
        VALUES (?, ?, ?)
    """, (profile['id'], cert_type.upper(), json.dumps(roadmap_data)))
    conn.commit()
    conn.close()

def get_latest_roadmap(cert_type=None):
    conn = get_connection()
    cursor = conn.cursor()
    if cert_type:
        cursor.execute("SELECT * FROM roadmap WHERE cert_type = ? ORDER BY id DESC LIMIT 1", (cert_type.upper(),))
    else:
        cursor.execute("SELECT * FROM roadmap ORDER BY id DESC LIMIT 1")
    roadmap = cursor.fetchone()
    conn.close()
    return roadmap

def add_chat_message(role, content):
    profile = get_profile()
    if not profile: update_profile()
    profile = get_profile()

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO chat_history (profile_id, role, content)
        VALUES (?, ?, ?)
    """, (profile['id'], role, content))
    conn.commit()
    conn.close()

def get_chat_history(limit=50):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT role, content FROM chat_history ORDER BY id DESC LIMIT ?", (limit,))
    history = cursor.fetchall()
    conn.close()
    return history[::-1]
