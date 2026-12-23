"""BookNest Library System - Part D: connecting Python to the database.

Uses the standard sqlite3 module (Python DB-API 2.0, PEP 249) against schema.sql.
"""

import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "booknest.db"
SCHEMA_PATH = BASE_DIR / "schema.sql"


# ---------------------------------------------------------------------------
# D1. Connection and setup
# ---------------------------------------------------------------------------

def get_connection(db_path=DB_PATH):
    """Open a connection to the BookNest database with foreign keys turned on.

    SQLite leaves foreign keys off by default, and the setting belongs to
    each connection, so it is switched on every time a connection is opened.
    """
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def setup(db_path=DB_PATH, schema_path=SCHEMA_PATH):
    """Create (or re-create) the database from schema.sql.

    schema.sql drops and re-creates the tables and loads the Appendix data,
    so every run starts from the same known state.
    """
    schema_sql = Path(schema_path).read_text(encoding="utf-8")
    conn = get_connection(db_path)
    try:
        conn.executescript(schema_sql)
        conn.commit()
    finally:
        conn.close()


if __name__ == "__main__":
    print("=== D1. get_connection() and setup() ===")
    setup()
    print(f"setup(): database created from {SCHEMA_PATH.name} -> {DB_PATH.name}")
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("PRAGMA foreign_keys")
    print(f"PRAGMA foreign_keys -> {cur.fetchone()[0]} (1 = on)")
    for table in ("books", "members", "loans"):
        cur.execute(f"SELECT COUNT(*) FROM {table}")
        print(f"{table}: {cur.fetchone()[0]} rows")
    try:
        cur.execute("INSERT INTO loans VALUES ('L98', 'B99', 'M101', '2026-12-15', '2026-12-29', NULL, 0)")
    except sqlite3.IntegrityError as error:
        print(f"insert loan for missing book B99 -> IntegrityError: {error}")
    conn.rollback()
