import sqlite3
import os
from pathlib import Path


DB_PATH = Path(os.getenv("DATA_DIR", Path(__file__).parent)) / "app.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        role TEXT NOT NULL
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS refresh_sessions (
        jti TEXT PRIMARY KEY,
        username TEXT NOT NULL,
        revoked INTEGER NOT NULL DEFAULT 0,
        replaced_by TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS assets (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        owner TEXT NOT NULL,
        tags TEXT NOT NULL DEFAULT '',
        description TEXT NOT NULL DEFAULT ''
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS asset_files (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        asset_id INTEGER NOT NULL,
        original_name TEXT NOT NULL,
        stored_name TEXT NOT NULL,
        content_type TEXT NOT NULL,
        size INTEGER NOT NULL,
        owner TEXT NOT NULL,
        FOREIGN KEY(asset_id) REFERENCES assets(id)
    )
    """)

    cur.execute("""
    INSERT OR IGNORE INTO users (id, username, password, role)
    VALUES
        (1, 'admin', '1234', 'admin'),
        (2, 'user1', '1234', 'user')
    """)

    cur.execute("""
    INSERT OR IGNORE INTO assets (id, name, owner, tags, description)
    VALUES
        (1, 'WetAsphalt', 'user1', 'street,texture,wet', 'Мокрый асфальт'),
        (2, 'OldWood', 'admin', 'wood,texture', 'Старая древесина'),
        (3, 'LampPost', 'admin', 'street,prop', 'Фонарный столб'),
        (4, 'BrickWall', 'user1', 'wall,brick,texture', 'Кирпичная стена'),
        (5, 'RustMetal', 'admin', 'metal,rust,texture', 'Ржавый металл'),
        (6, 'ForestMoss', 'user1', 'nature,moss,texture', 'Лесной мох')
    """)

    conn.commit()
    conn.close()


init_db()
