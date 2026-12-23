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


# ---------------------------------------------------------------------------
# D2. Parameterized join
# ---------------------------------------------------------------------------

def member_loans(conn, member_id):
    """Return every loan for member_id with the book title, oldest first.

    The member id is passed as a parameter (?), never pasted into the SQL.
    Each row: (loan_id, title, loan_date, due_date, return_date, fine).
    """
    sql = """
        SELECT l.loan_id, b.title, l.loan_date, l.due_date, l.return_date, l.fine
        FROM   loans AS l
        JOIN   books AS b ON b.book_id = l.book_id
        WHERE  l.member_id = ?
        ORDER  BY l.loan_date
    """
    cur = conn.cursor()
    cur.execute(sql, (member_id,))
    return cur.fetchall()


# ---------------------------------------------------------------------------
# D3. SQL injection: string-formatted SQL vs a placeholder
# ---------------------------------------------------------------------------

def unsafe_lookup(email):
    """UNSAFE - for demonstration only. Builds the SQL with an f-string,
    so whatever is in email becomes part of the SQL itself."""
    sql = f"SELECT member_id, name, email FROM members WHERE email = '{email}'"
    conn = get_connection()
    try:
        return conn.execute(sql).fetchall()
    finally:
        conn.close()


def safe_lookup(email):
    """Safe: the SQL has a ? placeholder and email is passed separately,
    so it is only ever compared as a value."""
    sql = "SELECT member_id, name, email FROM members WHERE email = ?"
    conn = get_connection()
    try:
        return conn.execute(sql, (email,)).fetchall()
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

    print("\n=== D2. member_loans(conn, 'M101') ===")
    print(f"{'loan_id':<8}| {'title':<21}| {'loan_date':<11}| {'due_date':<11}| {'return_date':<12}| fine")
    for loan_id, title, loan_date, due_date, return_date, fine in member_loans(conn, "M101"):
        print(f"{loan_id:<8}| {title:<21}| {loan_date:<11}| {due_date:<11}| {str(return_date):<12}| {fine}")

    print("\n=== D3. unsafe_lookup vs safe_lookup ===")
    for email in ("anitha@example.com", "x' OR '1'='1"):
        print(f"email = {email!r}")
        print(f"  SQL the f-string builds: SELECT member_id, name, email FROM members WHERE email = '{email}'")
        unsafe_rows = unsafe_lookup(email)
        print(f"  unsafe_lookup -> {len(unsafe_rows)} row(s)")
        for row in unsafe_rows:
            print(f"    {row}")
        safe_rows = safe_lookup(email)
        print(f"  safe_lookup   -> {len(safe_rows)} row(s)")
        for row in safe_rows:
            print(f"    {row}")
