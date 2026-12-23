"""BookNest Library System - Part D: connecting Python to the database.

Uses the standard sqlite3 module (Python DB-API 2.0, PEP 249) against schema.sql.
"""

import sqlite3
from datetime import date
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "booknest.db"
SCHEMA_PATH = BASE_DIR / "schema.sql"

# Fine per day late, by member type (from the scenario).
FINE_PER_DAY = {"Student": 5, "Staff": 2}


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


# ---------------------------------------------------------------------------
# D4. Returning a book in one transaction
# ---------------------------------------------------------------------------

def return_book(conn, loan_id, return_date):
    """Return a loan on return_date and give back the fine.

    Looks up the loan, works out days late and the fine for the member's
    type, then updates the loan and the book's available count. All of it
    is one transaction: COMMIT on success, ROLLBACK on any error.
    Raises ValueError if the loan does not exist or is already returned.
    """
    cur = conn.cursor()
    try:
        cur.execute("BEGIN")
        cur.execute(
            """
            SELECT l.book_id, l.due_date, l.return_date, m.member_type
            FROM   loans   AS l
            JOIN   members AS m ON m.member_id = l.member_id
            WHERE  l.loan_id = ?
            """,
            (loan_id,),
        )
        row = cur.fetchone()
        if row is None:
            raise ValueError(f"Loan {loan_id} does not exist")
        book_id, due_date, already_returned, member_type = row
        if already_returned is not None:
            raise ValueError(f"Loan {loan_id} was already returned on {already_returned}")

        days_late = max(0, (date.fromisoformat(return_date) - date.fromisoformat(due_date)).days)
        fine = days_late * FINE_PER_DAY[member_type]

        cur.execute(
            "UPDATE loans SET return_date = ?, fine = ? WHERE loan_id = ? AND return_date IS NULL",
            (return_date, fine, loan_id),
        )
        cur.execute(
            "UPDATE books SET available = available + 1 WHERE book_id = ?",
            (book_id,),
        )
        conn.commit()
        return fine
    except Exception:
        conn.rollback()
        raise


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

    print("\n=== D4. return_book(conn, loan_id, return_date) ===")

    def show_state(label):
        print(f"  {label}")
        rows = conn.execute(
            """
            SELECT l.loan_id, l.book_id, l.return_date, l.fine, b.available
            FROM   loans AS l JOIN books AS b ON b.book_id = l.book_id
            WHERE  l.loan_id IN ('L02', 'L05') ORDER BY l.loan_id
            """
        ).fetchall()
        for loan_id, book_id, return_date, fine, available in rows:
            print(f"    {loan_id} ({book_id}): return_date={return_date}, fine={fine}, book available={available}")
        loans_count = conn.execute("SELECT COUNT(*) FROM loans").fetchone()[0]
        total_available = conn.execute("SELECT SUM(available) FROM books").fetchone()[0]
        print(f"    loans rows={loans_count}, total available copies={total_available}")

    show_state("Before:")
    for loan_id in ("L02", "L05"):
        fine = return_book(conn, loan_id, "2026-12-15")
        print(f"  return_book(conn, {loan_id!r}, '2026-12-15') -> COMMITTED, fine Rs.{fine}")
    show_state("After the two returns:")

    for loan_id in ("L02", "L99"):
        try:
            return_book(conn, loan_id, "2026-12-15")
        except ValueError as error:
            print(f"  return_book(conn, {loan_id!r}, '2026-12-15') -> REJECTED and rolled back: {error}")
    print(f"  conn.in_transaction after the rejections -> {conn.in_transaction}")
    show_state("After the two rejected attempts (unchanged):")
    conn.close()
