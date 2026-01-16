import sqlite3
from pathlib import Path

DB_PATH = Path("core/database/data.db")

def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def init_db(conn: sqlite3.Connection):
    conn.executescript("""
    CREATE TABLE IF NOT EXISTS channel_route (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        source_guild_id INTEGER,
        source_category_id INTEGER,
        source_channel_id INTEGER,
        target_channel_id INTEGER,
        enabled INTEGER NOT NULL DEFAULT 1,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    );

    CREATE UNIQUE INDEX IF NOT EXISTS uniq_channel_route
    ON channel_route (
        source_guild_id,
        source_category_id,
        source_channel_id,
        target_channel_id
    );

    CREATE INDEX IF NOT EXISTS idx_channel_route_source_channel
    ON channel_route (source_channel_id)
    WHERE enabled = 1;
    """)
    conn.commit()
