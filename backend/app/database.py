
import sqlite3
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATABASE_PATH = PROJECT_ROOT / "database" / "basket.db"


def get_connection():
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)

    conn = get_connection()

    conn.executescript("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            brand TEXT,
            price REAL NOT NULL,
            expected_weight_g REAL NOT NULL,
            tolerance_g REAL NOT NULL DEFAULT 5
        );

        CREATE TABLE IF NOT EXISTS nfc_tags (
            uid TEXT PRIMARY KEY,
            product_id INTEGER NOT NULL,
            FOREIGN KEY (product_id)
                REFERENCES products(id)
        );

        CREATE TABLE IF NOT EXISTS basket_items (
            uid TEXT PRIMARY KEY,
            product_id INTEGER NOT NULL,
            added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (uid)
                REFERENCES nfc_tags(uid),
            FOREIGN KEY (product_id)
                REFERENCES products(id)
        );
    """)

    conn.commit()
    conn.close()
