# BookNest Library System — Answers

---

## Part A: Database (SQL)

### A1. Normalisation (1NF → 2NF → 3NF) and denormalisation

**Starting point (unnormalised).** The old sheet keeps one row per member, and the "Books borrowed" cell packs several books into one value, separated by `;` and `,`. For example, Anitha's row holds two loans in a single cell.

#### 1NF: remove repeating groups and non-atomic values

**Problem removed:** one cell held many values (a repeating group). You could not search, sort or count individual loans.

**Fix:** use one row per loan, with every value in its own column.

| member | email | type | title | author | genre | price | loan_date | due_date |
|---|---|---|---|---|---|---|---|---|
| Anitha R | anitha@example.com | Student | Python Crash Path | R. Menon | Programming | 550 | 2026-11-01 | 2026-11-15 |
| Anitha R | anitha@example.com | Student | The Silent River | K. Das | Fiction | 350 | 2026-11-20 | 2026-12-04 |
| Bharath K | bharath@example.com | Staff | Data Stories | A. Iyer | Data | 420 | 2026-10-10 | 2026-10-24 |

Key: (email, title, loan_date).

#### 2NF: remove partial dependencies

**Problem removed:** some columns depend on only part of the composite key.
- `member`, `type` depend only on `email`.
- `author`, `genre`, `price` depend only on `title`.

Because of this, member and book details repeat on every loan, which causes three anomalies:
- **Update anomaly:** changing a price means editing many rows.
- **Insert anomaly:** you can't add a book that nobody has borrowed yet.
- **Delete anomaly:** deleting a member's only loan also loses the member.

**Fix:** split the table into three, each with its own key:
- **members**(member_id **PK**, name, email, member_type)
- **books**(book_id **PK**, title, author, genre, price)
- **loans**(member_id **FK**, book_id **FK**, loan_date, due_date)

#### 3NF: remove transitive dependencies

**Problem removed:** a non-key column must not depend on another non-key column.

**Fix:**
- Give loans its own key `loan_id`. Loans then hold only `member_id` and `book_id` as references, never member or book details. If a loan row stored the member's name or type, that would be transitive: loan_id → member_id → name/type.
- The fine rate (Rs.5 / Rs.2) and the borrow limit (3 / 5) depend on `member_type`, not on the individual member. Store them once per type as a business rule, not as columns on each member row. Otherwise member_id → member_type → rate would be a transitive dependency.

**Final 3NF design (matches the Appendix):**
- **books**(book_id PK, isbn UNIQUE, title, author, genre, price, copies, available)
- **members**(member_id PK, name, email UNIQUE, member_type, city, join_date)
- **loans**(loan_id PK, book_id FK, member_id FK, loan_date, due_date, return_date, fine)

#### When BookNest might denormalise, and the risk

**Situation:** `books.available` is stored as a column. Strictly, you could calculate it every time as `copies − (count of loans with return_date IS NULL)`. The desk checks availability constantly, though, so storing the number makes that lookup instant, with no join or count.

**Risk:** the stored number can drift from the real loan records. For example, if a loan is inserted but the `available` update fails or is forgotten, the system could show a copy as available when it is out, or the reverse. To prevent this, every borrow or return must update both tables together inside one transaction.

---

### A2. ER diagram and placement of loan attributes

```mermaid
erDiagram
    MEMBERS ||--o{ LOANS : "makes"
    BOOKS   ||--o{ LOANS : "is lent in"

    MEMBERS {
        TEXT member_id PK
        TEXT name
        TEXT email UK
        TEXT member_type
        TEXT city
        TEXT join_date
    }
    BOOKS {
        TEXT book_id PK
        TEXT isbn UK
        TEXT title
        TEXT author
        TEXT genre
        INTEGER price
        INTEGER copies
        INTEGER available
    }
    LOANS {
        TEXT loan_id PK
        TEXT book_id FK
        TEXT member_id FK
        TEXT loan_date
        TEXT due_date
        TEXT return_date
        INTEGER fine
    }
```

**Cardinality**
- **MEMBERS 1 —— 0..\* LOANS:** a member can have zero or many loans; each loan belongs to exactly one member (`loans.member_id` → `members.member_id`).
- **BOOKS 1 —— 0..\* LOANS:** a book can appear in zero or many loans; each loan is for exactly one book (`loans.book_id` → `books.book_id`).
- So **MEMBERS and BOOKS are many-to-many**, and `loans` is the table that resolves that many-to-many link.

**Why `loan_date`, `due_date` and `fine` belong in `loans`**

These values describe one borrowing event, not the book or the member on their own.
- **Not in `books`:** the same book (e.g. B01) is borrowed many times (L01, L10), each with different dates and fines. One column on `books` could hold only one of them.
- **Not in `members`:** a member (e.g. M101) has several loans at once (L02, L03, L12), each with its own due date.

Only the combination "this member borrowed this book on this date" has exactly one loan date, one due date and one fine. That combination is a row in `loans`.

---

### A3. DDL and Appendix data

See [schema.sql](schema.sql). Summary:

| Requirement | Where |
|---|---|
| Sensible data types | IDs/text/dates as `TEXT` (ISO `YYYY-MM-DD`), money and counts as `INTEGER` |
| PRIMARY KEY | `books.book_id`, `members.member_id`, `loans.loan_id` |
| FOREIGN KEY | `loans.book_id → books`, `loans.member_id → members` (`PRAGMA foreign_keys = ON`) |
| NOT NULL | All required columns; only `loans.return_date` is nullable (NULL = not returned) |
| UNIQUE | `books.isbn`, `members.email` |
| CHECK | `price > 0`; `member_type IN ('Student','Staff')`; `available BETWEEN 0 AND copies` |
| Data | All Appendix rows loaded with `INSERT` statements |

**Output:** loaded `schema.sql` with Python's `sqlite3`, counted the rows, then tried bad inserts to confirm the constraints reject them:

```
books 10
members 6
loans 12
price<=0 -> rejected: CHECK constraint failed: price > 0
available>copies -> rejected: CHECK constraint failed: available BETWEEN 0 AND copies
dup isbn -> rejected: UNIQUE constraint failed: books.isbn
bad type -> rejected: CHECK constraint failed: member_type IN ('Student', 'Staff')
dup email -> rejected: UNIQUE constraint failed: members.email
bad FK -> rejected: FOREIGN KEY constraint failed
```

---

### A4. Filtering

Queries: [queries.sql](queries.sql), section A4.

#### A4(a) Fiction books priced BETWEEN 300 and 400, most expensive first

```sql
SELECT book_id, title, author, genre, price
FROM   books
WHERE  genre = 'Fiction'
  AND  price BETWEEN 300 AND 400
ORDER  BY price DESC;
```

```
book_id | title              | author  | genre   | price
--------+--------------------+---------+---------+------
B07     | Never Odd or Even  | T. Bose | Fiction | 380
B03     | The Silent River   | K. Das  | Fiction | 350
B10     | Hill Station Tales | K. Das  | Fiction | 310
(3 rows)
```

`BETWEEN` includes both end values (300 and 400). B05 *Monsoon Letters* is Fiction but costs 299, so it is left out.

#### A4(b) Books whose title contains Python (LIKE)

```sql
SELECT book_id, title, author, genre, price
FROM   books
WHERE  title LIKE '%Python%';
```

```
book_id | title             | author   | genre       | price
--------+-------------------+----------+-------------+------
B01     | Python Crash Path | R. Menon | Programming | 550
B09     | Python for Data   | M. Khan  | Data        | 600
(2 rows)
```

`%` matches any run of characters, so `'%Python%'` finds "Python" anywhere in the title.

#### A4(c) Members from Chennai or Madurai (IN) who joined during 2025

```sql
SELECT member_id, name, city, join_date
FROM   members
WHERE  city IN ('Chennai', 'Madurai')
  AND  join_date BETWEEN '2025-01-01' AND '2025-12-31';
```

```
member_id | name     | city    | join_date
----------+----------+---------+-----------
M101      | Anitha R | Chennai | 2025-06-10
M103      | Celina D | Chennai | 2025-01-15
(2 rows)
```

Dates are stored as ISO text (`YYYY-MM-DD`), so comparing them as text gives the correct date order. Two Madurai members are left out: Bharath K joined in 2024 and Faizal A in 2026.

#### A4(d) The 3 most expensive books (LIMIT)

```sql
SELECT book_id, title, price
FROM   books
ORDER  BY price DESC
LIMIT  3;
```

```
book_id | title                | price
--------+----------------------+------
B06     | Algorithms Made Easy | 650
B09     | Python for Data      | 600
B01     | Python Crash Path    | 550
(3 rows)
```

---

### A5. Joins

Queries: [queries.sql](queries.sql), section A5. Run on SQLite 3.50.4. RIGHT JOIN and FULL OUTER JOIN need SQLite 3.39 or later.

#### A5(a) INNER JOIN: books currently on loan, earliest due date first

```sql
SELECT l.loan_id, m.name AS member_name, b.title, l.due_date
FROM   loans   AS l
INNER JOIN books   AS b ON b.book_id   = l.book_id
INNER JOIN members AS m ON m.member_id = l.member_id
WHERE  l.return_date IS NULL
ORDER  BY l.due_date ASC;
```

```
loan_id | member_name | title                | due_date
--------+-------------+----------------------+-----------
L02     | Anitha R    | The Silent River     | 2026-12-04
L05     | Bharath K   | Learning SQL Fast    | 2026-12-09
L03     | Anitha R    | Algorithms Made Easy | 2026-12-15
L07     | Celina D    | Monsoon Letters      | 2026-12-16
L11     | Dinesh M    | The Silent River     | 2026-12-17
L10     | Eswari P    | Python Crash Path    | 2026-12-19
L12     | Anitha R    | Python for Data      | 2026-12-22
(7 rows)
```

INNER JOIN keeps only loans that have a matching book and member. `return_date IS NULL` limits the result to books not yet returned.

#### A5(b) LEFT JOIN: books that have never been borrowed

```sql
SELECT b.book_id, b.title
FROM   books AS b
LEFT JOIN loans AS l ON l.book_id = b.book_id
WHERE  l.loan_id IS NULL;
```

```
book_id | title
--------+-------------------
B10     | Hill Station Tales
(1 rows)
```

LEFT JOIN keeps every book. Where a book has no loan, the loan columns come back as NULL, so filtering on `l.loan_id IS NULL` leaves only the books that were never lent.

#### A5(c) RIGHT JOIN: every member with their number of loans

```sql
SELECT m.member_id, m.name, COUNT(l.loan_id) AS loan_count
FROM   loans AS l
RIGHT JOIN members AS m ON m.member_id = l.member_id
GROUP  BY m.member_id, m.name
ORDER  BY m.member_id;
```

```
member_id | name      | loan_count
----------+-----------+-----------
M101      | Anitha R  | 4
M102      | Bharath K | 2
M103      | Celina D  | 2
M104      | Dinesh M  | 2
M105      | Eswari P  | 2
M106      | Faizal A  | 0
(6 rows)
```

RIGHT JOIN keeps every row from the right-hand table (`members`), even with no matching loan. `COUNT(l.loan_id)` counts only non-NULL values, so Faizal A shows 0 rather than 1.

#### A5(d) What a FULL OUTER JOIN of books and loans would return

A FULL OUTER JOIN returns three kinds of rows:
1. **Matched rows:** every loan paired with its book (12 rows, one per loan; a book borrowed twice appears twice).
2. **Books with no loan:** these appear once, with NULL in all loan columns. Here that is only **B10 Hill Station Tales**.
3. **Loans with no book:** these would appear with NULL book columns. Here there are **none**, because the foreign key `loans.book_id → books.book_id` makes such a loan impossible.

So the result is **13 rows**: 12 matched plus 1 unborrowed book. In this database it gives the same result as `books LEFT JOIN loans`, because the foreign key rules out the third kind of row.

Supporting query and output (`None` is how Python prints NULL):

```sql
SELECT b.book_id, b.title, l.loan_id, l.member_id
FROM   books AS b
FULL OUTER JOIN loans AS l ON l.book_id = b.book_id
ORDER  BY b.book_id, l.loan_id;
```

```
book_id | title                | loan_id | member_id
--------+----------------------+---------+----------
B01     | Python Crash Path    | L01     | M101
B01     | Python Crash Path    | L10     | M105
B02     | Data Stories         | L04     | M102
B03     | The Silent River     | L02     | M101
B03     | The Silent River     | L11     | M104
B04     | Learning SQL Fast    | L05     | M102
B05     | Monsoon Letters      | L07     | M103
B06     | Algorithms Made Easy | L03     | M101
B07     | Never Odd or Even    | L08     | M104
B08     | Cloud Basics         | L09     | M105
B09     | Python for Data      | L06     | M103
B09     | Python for Data      | L12     | M101
B10     | Hill Station Tales   | None    | None
(13 rows)
```

---

### A6. Aggregations

Queries: [queries.sql](queries.sql), section A6.

#### A6(a) Members with 3 or more loans in total (GROUP BY, HAVING)

```sql
SELECT m.member_id, m.name, COUNT(l.loan_id) AS total_loans
FROM   members AS m
INNER JOIN loans AS l ON l.member_id = m.member_id
GROUP  BY m.member_id, m.name
HAVING COUNT(l.loan_id) >= 3;
```

```
member_id | name     | total_loans
----------+----------+------------
M101      | Anitha R | 4
(1 rows)
```

`GROUP BY` makes one group per member. `HAVING` then filters the groups after counting; `WHERE` can't do that, because it filters rows before grouping.

#### A6(b) Per genre: number of loans, total fines and highest fine

```sql
SELECT b.genre,
       COUNT(l.loan_id) AS loan_count,
       SUM(l.fine)      AS total_fines,
       MAX(l.fine)      AS highest_fine
FROM   books AS b
INNER JOIN loans AS l ON l.book_id = b.book_id
GROUP  BY b.genre
ORDER  BY b.genre;
```

```
genre       | loan_count | total_fines | highest_fine
------------+------------+-------------+-------------
Data        | 4          | 46          | 30
Fiction     | 4          | 0           | 0
Programming | 4          | 0           | 0
(3 rows)
```

Genre lives on `books` and fines live on `loans`, so the two tables are joined before grouping. All Data fines come from three loans: L04 (12), L06 (30) and L09 (4), totalling 46.

#### A6(c) Per genre: average (1 decimal), minimum and maximum book price

```sql
SELECT genre,
       ROUND(AVG(price), 1) AS avg_price,
       MIN(price)           AS min_price,
       MAX(price)           AS max_price
FROM   books
GROUP  BY genre
ORDER  BY genre;
```

```
genre       | avg_price | min_price | max_price
------------+-----------+-----------+----------
Data        | 513.3     | 420       | 600
Fiction     | 334.8     | 299       | 380
Programming | 560.0     | 480       | 650
(3 rows)
```

`ROUND(AVG(price), 1)` rounds the average to one decimal place. For example, Fiction is (350 + 299 + 380 + 310) / 4 = 334.75, which rounds to 334.8.

---

### A7. Subqueries

Queries: [queries.sql](queries.sql), section A7.

#### A7(a) Books priced above the average book price

```sql
SELECT book_id, title, price
FROM   books
WHERE  price > (SELECT AVG(price) FROM books)
ORDER  BY price DESC;
```

```
book_id | title                | price
--------+----------------------+------
B06     | Algorithms Made Easy | 650
B09     | Python for Data      | 600
B01     | Python Crash Path    | 550
B08     | Cloud Basics         | 520
B04     | Learning SQL Fast    | 480
(5 rows)
```

The inner query runs first and returns one value: the average price of all 10 books, 4559 / 10 = **455.9**. The outer query then keeps books priced above that value. A plain `WHERE price > AVG(price)` isn't allowed, because an aggregate can't be used directly in `WHERE`.

#### A7(b) Names of members who have an overdue loan (not returned, due before 15 Dec 2026)

```sql
SELECT name
FROM   members
WHERE  member_id IN (
         SELECT member_id
         FROM   loans
         WHERE  return_date IS NULL
           AND  due_date < '2026-12-15'
       )
ORDER  BY name;
```

```
name
---------
Anitha R
Bharath K
(2 rows)
```

The inner query finds the members with an open loan whose due date has passed: L02 (Anitha R, due 2026-12-04) and L05 (Bharath K, due 2026-12-09). L03 is due on 2026-12-15 itself, which is not *before* today, so it doesn't count as overdue. Using `IN` means a member with several overdue loans is still listed only once.

---

### A8. DML & transactions

Statements: [queries.sql](queries.sql), section A8. Run them on a freshly loaded `schema.sql`, because they change data.

#### Working out the fine

Fine = days late × rate per day. Days late = return date − due date. The rate is Rs.5 for a Student and Rs.2 for Staff.

```sql
SELECT l.loan_id, m.name, m.member_type, l.due_date,
       '2026-12-15' AS return_date,
       CAST(julianday('2026-12-15') - julianday(l.due_date) AS INTEGER) AS days_late,
       CASE m.member_type WHEN 'Student' THEN 5 ELSE 2 END AS rate_per_day,
       CAST(julianday('2026-12-15') - julianday(l.due_date) AS INTEGER)
         * CASE m.member_type WHEN 'Student' THEN 5 ELSE 2 END AS fine
FROM   loans   AS l
JOIN   members AS m ON m.member_id = l.member_id
WHERE  l.loan_id = 'L02';
```

```
loan_id | name     | member_type | due_date   | return_date | days_late | rate_per_day | fine
--------+----------+-------------+------------+-------------+-----------+--------------+-----
L02     | Anitha R | Student     | 2026-12-04 | 2026-12-15  | 11        | 5            | 55
(1 rows)
```

L02 was due on 2026-12-04 and returned on 2026-12-15, so it is **11 days late**. Anitha R is a **Student** (Rs.5 per day), so the fine is 11 × 5 = **Rs.55**. `julianday()` turns a date into a day number, so subtracting two of them gives the number of days between the dates.

#### The two transactions

```sql
-- Transaction 1: Anitha returns L02 on 2026-12-15 -> COMMIT.
-- Fine = 55, as worked out above.
BEGIN TRANSACTION;
UPDATE loans SET return_date = '2026-12-15', fine = 55
WHERE  loan_id = 'L02' AND return_date IS NULL;
UPDATE books SET available = available + 1
WHERE  book_id = 'B03';
COMMIT;

-- Transaction 2: same kind of change for L03 -> ROLLBACK.
BEGIN TRANSACTION;
UPDATE loans SET return_date = '2026-12-15', fine = 0
WHERE  loan_id = 'L03' AND return_date IS NULL;
UPDATE books SET available = available + 1
WHERE  book_id = 'B06';
ROLLBACK;
```

The same SELECT on L02 and L03 runs before and after both transactions. Output:

```
A8(b) BEFORE: L02/B03 (to be committed) and L03/B06 (to be rolled back).
loan_id | book_id | return_date | fine | available
--------+---------+-------------+------+----------
L02     | B03     | None        | 0    | 1
L03     | B06     | None        | 0    | 0
(2 rows)

> BEGIN TRANSACTION;
> UPDATE loans SET return_date = '2026-12-15', fine = 55 WHERE loan_id = 'L02' AND return_date IS NULL;   [rows changed: 1]
> UPDATE books SET available = available + 1 WHERE book_id = 'B03';   [rows changed: 1]
> COMMIT;
> BEGIN TRANSACTION;
> UPDATE loans SET return_date = '2026-12-15', fine = 0 WHERE loan_id = 'L03' AND return_date IS NULL;   [rows changed: 1]
> UPDATE books SET available = available + 1 WHERE book_id = 'B06';   [rows changed: 1]
> ROLLBACK;

A8(c) AFTER: L02/B03 changed (committed); L03/B06 unchanged (rolled back).
loan_id | book_id | return_date | fine | available
--------+---------+-------------+------+----------
L02     | B03     | 2026-12-15  | 55   | 2
L03     | B06     | None        | 0    | 0
(2 rows)
```

(`None` is how Python prints NULL.)

- **Committed:** L02 now has a return date and the Rs.55 fine, and B03's available count went from 1 to 2.
- **Rolled back, the proof:** both of transaction 2's updates ran (each changed 1 row), but the L03/B06 row afterwards is identical to the before row, so nothing was kept.
- The `return_date IS NULL` condition stops a loan from being returned twice.

#### ACID, using this example

A return touches two tables, `loans` (return date and fine) and `books` (available count). ACID is what keeps the two consistent with each other.

- **Atomicity (all or nothing):** both updates succeed together or neither does. In transaction 2, `ROLLBACK` undid both. If the program had crashed after the `loans` update but before the `books` update, the database would also undo the half-finished work, so you never get "loan returned but copy not back on the shelf".
- **Consistency (rules always hold):** the transaction moves the database from one valid state to another. The `CHECK (available BETWEEN 0 AND copies)` constraint is still enforced: if the `available + 1` would push B03 above its 3 copies, the update fails and the transaction can be rolled back, so the rule is never broken.
- **Isolation (no half-finished views):** while transaction 1 is running, another connection (e.g. the front desk checking whether B03 is available) can't see the new return date without the new available count. It sees either the full before state or the full after state.
- **Durability (committed means saved):** once `COMMIT` returns, L02's return on 2026-12-15 with its Rs.55 fine and B03's available count of 2 are saved to disk, and they survive a crash or power cut straight afterwards.

---

### A9. Indexes

Statements: [queries.sql](queries.sql), section A9.

#### Plan BEFORE the index

```sql
EXPLAIN QUERY PLAN
SELECT * FROM loans WHERE member_id = 'M101';
```

```
id | parent | notused | detail
---+--------+---------+-----------
2  | 0      | 216     | SCAN loans
(1 rows)
```

`SCAN loans` means SQLite reads **every row** of `loans` and checks `member_id` on each one: a full table scan, O(n).

#### Create the index

```sql
CREATE INDEX IF NOT EXISTS idx_loans_member_id ON loans (member_id);
```

#### Plan AFTER the index

```sql
EXPLAIN QUERY PLAN
SELECT * FROM loans WHERE member_id = 'M101';
```

```
id | parent | notused | detail
---+--------+---------+-----------------------------------------------------------
3  | 0      | 61      | SEARCH loans USING INDEX idx_loans_member_id (member_id=?)
(1 rows)
```

`SEARCH ... USING INDEX` means SQLite now looks up `'M101'` in the index, a sorted B-tree, which takes O(log n). It then reads only the matching rows (L01, L02, L03 and L12) instead of all 12. `member_id` is a good index choice because it is a foreign key that's searched often ("show this member's loans", borrow-limit checks), and it has many different values.

#### When adding an index is *not* a good idea

**Low-selectivity column:** an index on `members.member_type` would not help. It has only two values, `Student` and `Staff`, so a search would still match roughly half the table. Reading the index and then jumping to each row is no faster than just scanning, and often slower.

**The cost is still paid:** every `INSERT`, `UPDATE` and `DELETE` on `members` must also update that index, and the index takes up disk space. So it slows down writes without speeding up reads.

---

## Part B: Python + OOP

### B1. Setup & basics

See [README.md](README.md). It gives the exact commands to create and activate a venv on Windows (PowerShell and Command Prompt) and on macOS/Linux, and to install from [requirements.txt](requirements.txt).

`requirements.txt` lists no packages because BookNest uses only the standard library (`abc`, `functools`, `sqlite3`). The install step still runs cleanly in a fresh venv.

The code follows the same basics throughout: 4-space indentation, f-strings for all formatted output, and meaningful names (for example `borrow_limit`, `fine_per_day`, `books_on_loan`).

**Output:** created a fresh venv and installed from `requirements.txt`:

```
> python -m venv .venv
> .\.venv\Scripts\Activate.ps1
(.venv) > python -m pip install -r requirements.txt
(no packages to install - completed without errors)
```

---

### B2. Classes, objects, `__init__`

Code: [booknest.py](booknest.py), classes `Book` and `Member`.

**Use of `self`:** `self` is the object being created or used. Inside `__init__`, `self.title = title` stores the value on that one object, so `b1` and `b2` each keep their own `title`, `price` and so on. Methods such as `describe()` read the object's data through `self`.

**Instance vs class attribute:**

| | Defined | Shared? | Example |
|---|---|---|---|
| Instance attribute | in `__init__` with `self.x = ...` | No, one value per object | `isbn`, `title`, `author`, `genre`, `price` |
| Class attribute | in the class body | Yes, one value for the whole class | `Book.total_books` |

`total_books` is updated as `Book.total_books += 1`. Writing `self.total_books += 1` would create a new instance attribute on that one book and leave the class counter at 0.

**Naming conventions:**

| Convention | Meaning | In BookNest |
|---|---|---|
| `public` | Free for any code to use | `isbn`, `title`, `member_id`, `name`, `email` |
| `_protected` | "Internal, don't touch from outside." This is only a convention; Python does not enforce it | `Book._copies` (default 1), `Book._available` behind the `available` property |
| `__private` | Python renames it to `_ClassName__name` (name mangling), so outside code and subclasses can't reach it by accident | `Member.__loans`, read only through the `loans` property, which returns a copy |

`available` is a `@property`. Its setter raises `ValueError` when the value is below 0 or above `_copies`.

**Output:** a short demo script imports `Book` and `Member`. Because `Member` is abstract, the demo uses a demo-only subclass. The StudentMember and StaffMember subclasses come in a later question.

```
[Book] ISBN-1001 | Python Crash Path by R. Menon | Programming | Rs.550 | available 2/2
[Book] ISBN-1002 | Data Stories by A. Iyer | Data | Rs.420 | available 1/1
Book.total_books = 2
b1.total_books is Book.total_books -> True
b1.title = 'Python Crash Path', b2.title = 'Data Stories'
b2._copies (default) = 1
ValueError: available must be between 0 and 1 for 'Data Stories', got 2
[DemoMember] M101 | Anitha R | anitha@example.com | holding 0/3
after appending to the copy: len(m.loans) = 0
AttributeError: 'DemoMember' object has no attribute '__loans'
name-mangled: m._Member__loans = []
TypeError: Can't instantiate abstract class Member without an implementation for abstract methods 'borrow_limit', 'fine_per_day'
```

---

### B3. Inheritance & polymorphism

Code: [booknest.py](booknest.py), classes `Member`, `StudentMember`, `StaffMember` and the function `print_report()`.

**Abstract `Member`:** `Member` inherits from `ABC`. It declares `borrow_limit` (an abstract property) and `fine_per_day()` (an abstract method) but doesn't define them, so you can't create a `Member` directly. It holds everything the two member types share: `member_id`, `name`, `email`, the private loans list, `borrow()`, `return_book()` and `describe()`.

**Two subclasses:**

| | `borrow_limit` | `fine_per_day()` | `describe()` |
|---|---|---|---|
| `StudentMember` | 3 | 5 | inherited unchanged |
| `StaffMember` | 5 | 2 | overridden, using `super()` |

**Overriding:** each subclass supplies its own `borrow_limit` and `fine_per_day()`. `borrow()` and `return_book()` are written once in `Member` and call `self.borrow_limit` and `self.fine_per_day()`. Python looks these up on the actual object, so the same `return_book()` gives a student Rs.5 per day and a staff member Rs.2 per day. That is polymorphism: one call, with behaviour that depends on the object's class.

**`super()`:** `StaffMember.describe()` calls `super().describe()` to get the parent's text and adds the staff rate to the end, rather than copying the parent's code.

**Duck typing in `print_report()`:** `print_report(items)` just calls `item.describe()` on each item, without checking its type. `Book` and `Member` are unrelated classes, but both have a `describe()` method, so a mixed list of books and members works. In other words, if an object has `describe()`, that's all `print_report()` needs.

`borrow()` raises `BorrowLimitError` when the member is at their limit and `BookUnavailableError` when no copy is free. Both inherit from `LibraryError`, which B5 covers.

**Output:** a short demo script imports from `booknest.py`:

```
isinstance(s, Member) -> True, isinstance(t, Member) -> True
limits: student 3, staff 5; fines: student 5, staff 2
BookUnavailableError: No copy of 'Monsoon Letters' is available
fine for student 4 days late: Rs.20
fine for staff 3 days late: Rs.6
BorrowLimitError: Celina D has reached the limit of 3 books
--- print_report (books and members in one list) ---
[Book] ISBN-1001 | Python Crash Path by R. Menon | Programming | Rs.550 | available 0/2
[Book] ISBN-1005 | Monsoon Letters by S. Rao | Fiction | Rs.299 | available 1/1
[StudentMember] M101 | Anitha R | anitha@example.com | holding 2/3
[StaffMember] M102 | Bharath K | bharath@example.com | holding 0/5 | staff rate Rs.2/day
```

---

### B4. Encapsulation & abstraction

Code: [booknest.py](booknest.py), `Book.available`, `Member.loans` and the abstract members of `Member`.

**Encapsulation** means keeping an object's data behind its own methods, so outside code can't put it into an invalid state. **Abstraction** means showing what an object can do and hiding how it does it.

#### 1. `@property` with a validated setter (`Book.available`)

The real value is stored in `_available`. Outside code reads and writes `book.available` as though it were a plain attribute, but each write goes through the setter. The setter raises `ValueError` if the value is below 0 or above `_copies`. So a book can never show −1 copies, or more copies than the library owns. `Member.borrow()` and `return_book()` also change the count through `book.available -= 1` / `+= 1`, so they get the same check.

#### 2. Private loans list exposed safely (`Member.__loans`)

- `__loans` is name-mangled to `_Member__loans`, so `member.__loans` doesn't work from outside.
- The `loans` property returns `list(self.__loans)`, which is a **new copy** each time. Code that receives the copy can clear it or append to it without touching the member's real list.
- `loans` has no setter, so `member.loans = []` fails.
- The only way to change the list is through `borrow()` and `return_book()`. Those methods check the borrow limit and keep the book's available count in step.

The copy is shallow: it holds the same `Book` objects. That's fine here, because `Book` guards its own count with the `available` setter.

#### 3. ABC with abstract members (`Member`)

`Member` inherits from `ABC` and marks `borrow_limit` (a property) and `fine_per_day()` with `@abstractmethod`. Python then refuses to create:
- a plain `Member`, because it's only an idea of a member, not a real kind of member;
- any subclass that forgets one of the two abstract members.

The rest of the code (`borrow()`, `return_book()`, and later `Library`) works with "a Member" and calls `borrow_limit` and `fine_per_day()` without knowing whether it has a student or a staff member. That is the abstraction: the rules differ per subclass, but callers use one interface.

**Output:** a short demo script imports from `booknest.py`:

```
--- 1. @property with a validated setter ---
b.available = 3 (read through the property)
after b.available = 1 -> 1
b.available = -1 -> ValueError: available must be between 0 and 3 for 'The Silent River', got -1
b.available = 4 -> ValueError: available must be between 0 and 3 for 'The Silent River', got 4
0-copy book, available = 2 -> ValueError: available must be between 0 and 0 for 'Zero Copy Book', got 2
--- 2. Private loans list, exposed only as a copy ---
cleared the copy: len(copy) = 0, len(s.loans) = 1
s.loans is s.loans -> False (a new list every time)
s.loans = [] -> AttributeError: property 'loans' of 'StudentMember' object has no setter
s.__loans -> AttributeError: 'StudentMember' object has no attribute '__loans'
--- 3. ABC with abstract members ---
Member(...) -> TypeError: Can't instantiate abstract class Member without an implementation for abstract methods 'borrow_limit', 'fine_per_day'
HalfMember(...) -> TypeError: Can't instantiate abstract class HalfMember without an implementation for abstract method 'borrow_limit'
StudentMember(...) works -> [StudentMember] M101 | Anitha R | anitha@example.com | holding 1/3
```

---

### B5. Collections, comprehensions & exceptions

Code: [booknest.py](booknest.py), class `Library` and `main()`.

#### Collections used

| Collection | Where | Why this one |
|---|---|---|
| **dict** | `Library.books` (isbn → Book), `Library.members` (member_id → Member) | Looking up a book or member by its key is O(1) on average, with no searching through a list. |
| **list** | `Member.__loans`; the `actions` list; the title lists in `genre_titles()` | Ordered, and it allows repeats, e.g. the actions run in the given order. |
| **set** | `{book.genre for book in self.books.values()}` in `genre_titles()` | A set keeps only unique values, so each genre appears once even though several books share it. |
| **tuple** | each action, e.g. `("return", "M101", "ISBN-1005", 4)` | A fixed group of values that belong together and are not changed. |

#### Tuple unpacking of actions

```python
kind, member_id, isbn, *rest = action
days_late = rest[0] if rest else 0
```

Borrow actions have three values and return actions have four. The starred `*rest` collects whatever is left over into a list: empty for a borrow, `[4]` for a return. So one line handles both shapes.

#### Comprehension in `genre_titles()`

```python
genres = {book.genre for book in self.books.values()}          # set comprehension
return {
    genre: [b.title for b in self.books.values() if b.genre == genre]
    for genre in sorted(genres)
}                                                              # dict comprehension
```

The set comprehension finds the distinct genres. The dict comprehension then builds one entry per genre, with a list comprehension collecting that genre's titles. Sorting the genres gives the same order on every run.

#### Custom exception hierarchy

```
Exception
└── LibraryError
    ├── BookUnavailableError   (no copy free)
    ├── BorrowLimitError       (member at their limit)
    └── MemberNotFoundError    (unknown member id)
```

Because all three inherit from `LibraryError`, `main()` catches them with one `except LibraryError` and still reports which one happened through `type(error).__name__`. A real bug, such as a `TypeError`, isn't a `LibraryError`, so it isn't hidden.

#### try / except / finally

Each action runs inside `try`. A `LibraryError` is caught in `except`, printed and counted, and the loop moves on to the next action, so one failure never stops the program. The `finally` block runs after every action, whether it succeeded or failed, and prints the progress line. The `available = 2` test on a 0-copy book is handled the same way, with `except ValueError`.

#### Output of `python booknest.py`

This matches the self-check: **3 actions fail, total fines Rs.26 (20 + 6), 6 Book objects created** (the 5 books plus the 0-copy validation test book).

```
=== Validation test: available = 2 on a book with 0 copies ===
Handled ValueError: available must be between 0 and 0 for 'Validation Test Book', got 2

=== Processing actions ===
OK: M101 borrowed ISBN-1001
  -- action 1/9 processed
OK: M101 borrowed ISBN-1005
  -- action 2/9 processed
FAILED (BookUnavailableError): No copy of 'Monsoon Letters' is available
  -- action 3/9 processed
OK: M101 borrowed ISBN-1003
  -- action 4/9 processed
FAILED (BorrowLimitError): Anitha R has reached the limit of 3 books
  -- action 5/9 processed
FAILED (MemberNotFoundError): No member with id M999
  -- action 6/9 processed
OK: M101 returned ISBN-1005, 4 days late, fine Rs.20
  -- action 7/9 processed
OK: M102 borrowed ISBN-1005
  -- action 8/9 processed
OK: M102 returned ISBN-1005, 3 days late, fine Rs.6
  -- action 9/9 processed
Failed actions: 3

=== Books report ===
[Book] ISBN-1001 | Python Crash Path by R. Menon | Programming | Rs.550 | available 1/2
[Book] ISBN-1002 | Data Stories by A. Iyer | Data | Rs.420 | available 1/1
[Book] ISBN-1003 | The Silent River by K. Das | Fiction | Rs.350 | available 2/3
[Book] ISBN-1004 | Learning SQL Fast by R. Menon | Programming | Rs.480 | available 2/2
[Book] ISBN-1005 | Monsoon Letters by S. Rao | Fiction | Rs.299 | available 1/1

=== Members report ===
[StudentMember] M101 | Anitha R | anitha@example.com | holding 2/3
[StaffMember] M102 | Bharath K | bharath@example.com | holding 0/5 | staff rate Rs.2/day

=== Titles by genre ===
Data: Data Stories
Fiction: The Silent River, Monsoon Letters
Programming: Python Crash Path, Learning SQL Fast

Total fines: Rs.26
Total Book objects created: 6
```

This was the output at the end of B5. B6 adds the `[LOG]` lines, the books on loan, the Rs.400 filter and the GST prices; the full final output is under B6.

---

### B6. Pythonic essentials

Code: [booknest.py](booknest.py).

#### `*args`: `Library.add_books(*books)`

`*books` collects any number of positional arguments into a tuple, so `main()` adds all five books in one call, `library.add_books(b1, b2, b3, b4, b5)`, and the same method works for one book or fifty.

#### `**kwargs`: `Library.add_member(member, **details)`

`**details` collects any keyword arguments into a dict. `add_member(student, city="Chennai")` gives `details = {"city": "Chennai"}`, and `setattr()` turns each pair into an attribute, so `member.city == "Chennai"`. A new detail (phone, department) needs no change to the method.

#### The decorator: `log_action`

```python
def log_action(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        print(f"[LOG] {func.__name__} called")
        return func(*args, **kwargs)
    return wrapper
```

A decorator is a function that takes a function and returns a new one wrapped around it. Writing `@log_action` above `Library.borrow` and `Library.give_back` is the same as `borrow = log_action(borrow)`. The wrapper prints the log line, then calls the original with whatever arguments it got (`*args, **kwargs`), and passes back its return value, so `give_back()` still returns the fine. `@wraps(func)` keeps the original name, so the log shows `borrow`, not `wrapper`. The log line prints *before* the function runs, so it appears even for the three actions that then fail.

#### The generator: `Library.books_on_loan()`

```python
def books_on_loan(self):
    for member in self.members.values():
        for book in member.loans:
            yield member.name, book.title
```

`yield` makes this a generator: it hands back one `(member name, title)` tuple at a time and pauses until the loop asks for the next one, instead of building the whole list in memory first. `main()` unpacks each tuple straight into `member_name, title`.

#### `lambda` with `filter` and `map`

```python
filter(lambda b: b.price < 400, library.books.values())          # books under Rs.400
map(lambda b: (b.title, b.price * 1.10), library.books.values())  # prices with 10% GST
```

A `lambda` is a small unnamed one-expression function, handy when it's used only once. `filter` keeps the books for which the lambda returns `True`. `map` applies the lambda to every book and gives back `(title, price with GST)`. Both are lazy, like the generator: they produce items only as the `for` loop asks for them.

#### Final output of `python booknest.py`

Self-check still holds: **3 actions fail, total fines Rs.26, 6 Book objects created.**

```
=== Validation test: available = 2 on a book with 0 copies ===
Handled ValueError: available must be between 0 and 0 for 'Validation Test Book', got 2

=== Processing actions ===
[LOG] borrow called
OK: M101 borrowed ISBN-1001
  -- action 1/9 processed
[LOG] borrow called
OK: M101 borrowed ISBN-1005
  -- action 2/9 processed
[LOG] borrow called
FAILED (BookUnavailableError): No copy of 'Monsoon Letters' is available
  -- action 3/9 processed
[LOG] borrow called
OK: M101 borrowed ISBN-1003
  -- action 4/9 processed
[LOG] borrow called
FAILED (BorrowLimitError): Anitha R has reached the limit of 3 books
  -- action 5/9 processed
[LOG] borrow called
FAILED (MemberNotFoundError): No member with id M999
  -- action 6/9 processed
[LOG] give_back called
OK: M101 returned ISBN-1005, 4 days late, fine Rs.20
  -- action 7/9 processed
[LOG] borrow called
OK: M102 borrowed ISBN-1005
  -- action 8/9 processed
[LOG] give_back called
OK: M102 returned ISBN-1005, 3 days late, fine Rs.6
  -- action 9/9 processed
Failed actions: 3

=== Books report ===
[Book] ISBN-1001 | Python Crash Path by R. Menon | Programming | Rs.550 | available 1/2
[Book] ISBN-1002 | Data Stories by A. Iyer | Data | Rs.420 | available 1/1
[Book] ISBN-1003 | The Silent River by K. Das | Fiction | Rs.350 | available 2/3
[Book] ISBN-1004 | Learning SQL Fast by R. Menon | Programming | Rs.480 | available 2/2
[Book] ISBN-1005 | Monsoon Letters by S. Rao | Fiction | Rs.299 | available 1/1

=== Members report ===
[StudentMember] M101 | Anitha R | anitha@example.com | holding 2/3
[StaffMember] M102 | Bharath K | bharath@example.com | holding 0/5 | staff rate Rs.2/day

=== Books on loan ===
Anitha R: Python Crash Path
Anitha R: The Silent River

=== Titles by genre ===
Data: Data Stories
Fiction: The Silent River, Monsoon Letters
Programming: Python Crash Path, Learning SQL Fast

=== Books under Rs.400 (filter + lambda) ===
The Silent River: Rs.350
Monsoon Letters: Rs.299

=== Prices with 10% GST (map + lambda) ===
Python Crash Path: Rs.605.00
Data Stories: Rs.462.00
The Silent River: Rs.385.00
Learning SQL Fast: Rs.528.00
Monsoon Letters: Rs.328.90

Total fines: Rs.26
Total Book objects created: 6
```

---

### B7. SOLID principles, and why Python has no true private attributes

#### 1. Single Responsibility Principle: a class should have one job

Each class in [booknest.py](booknest.py) looks after one thing:

| Class | Its one job |
|---|---|
| `Book` | Its own details and keeping `available` between 0 and its copies |
| `Member` (and subclasses) | One member's loans and their rules: limit and fine rate |
| `Library` | Finding books and members by key, and keeping the total of fines |
| `print_report()` | Printing; it doesn't know or care what it is printing |

**Example:** `Library.give_back()` doesn't work out the fine or change the book's count itself. It finds the member, then calls `member.return_book()`. The member works out the fine using its own rate, and the book's `available` setter checks the count. If the fine rule changes, only `Member` changes; if the stock rule changes, only `Book` changes. Neither change touches `Library`.

#### 2. Open/Closed Principle: open for extension, closed for modification

New behaviour should come from adding code, not from editing code that already works.

**Example:** suppose BookNest adds a `GuestMember` who may hold 1 book and pays Rs.10 per day. That means writing one new subclass:

```python
class GuestMember(Member):
    @property
    def borrow_limit(self):
        return 1

    def fine_per_day(self):
        return 10
```

`Member.borrow()`, `Member.return_book()`, every method of `Library` and `print_report()` all work with it unchanged, because they call `self.borrow_limit` and `self.fine_per_day()` instead of checking `if member_type == "Student" ... elif ...`. The existing code is closed to modification but open to extension. The abstract `Member` class also forces the new subclass to supply both rules, so it can't be half-finished by mistake.

#### Why Python has no true private attributes (two lines)

Python only renames a double-underscore attribute: `__loans` becomes `_Member__loans` (name mangling), so `member._Member__loans` still reaches it, as the B2 output shows.
Privacy in Python is a convention, not a lock: `_` and `__` tell other programmers "don't touch", and the language trusts them to respect that rather than stopping them.

---

## Part C: Data Structures & Algorithms

Code: [dsa_tools.py](dsa_tools.py). Run with `python dsa_tools.py`. The test data is the same 10 books as the database, each one a dictionary of isbn, title, author, genre and price. Every function's docstring states its time and space complexity, and C8 collects them in one table.

### C1. Searching

**`linear_search(items, target)`** checks each item from the start until it finds the target, and returns its index, or -1 if it reaches the end.

**`binary_search(sorted_items, target)`** returns `(index, steps)`. Each step looks at the middle item of the current range. If that is the target, it stops. If the middle item is smaller than the target, the target can only be in the right half, so the left half is discarded, and the other way round. `steps` counts how many middle items were compared.

**Trace for ISBN-1008** (10 items, indexes 0–9):
1. low 0, high 9 → mid 4 = ISBN-1005. Smaller than ISBN-1008, so low = 5.
2. low 5, high 9 → mid 7 = ISBN-1008. **Found at index 7 in 2 steps.**

**Trace for ISBN-2000:** mid 4 (1005), then 7 (1008), then 8 (1009), then 9 (1010). Each is smaller, low passes high, so it's **not found after 4 steps**. Linear search would need all 10 comparisons to say the same.

**Output:**

```
=== C1. Searching (ISBN list) ===
ISBN list: ['ISBN-1001', 'ISBN-1002', 'ISBN-1003', 'ISBN-1004', 'ISBN-1005', 'ISBN-1006', 'ISBN-1007', 'ISBN-1008', 'ISBN-1009', 'ISBN-1010']
linear_search(ISBNS, 'ISBN-1008') -> 7
linear_search(ISBNS, 'ISBN-2000') -> -1
binary_search(ISBNS, 'ISBN-1008') -> index 7, steps 2
binary_search(ISBNS, 'ISBN-2000') -> index -1, steps 4
```

**Why binary search needs a sorted list:** throwing away half the list is only safe if the order guarantees the target can't be there. In a sorted list, everything left of the middle is smaller and everything right of it is bigger, so one comparison tells you which side to keep. In an unsorted list, the target could sit on either side, so discarding a half could throw it away and give a wrong "not found". Here the ISBNs happen to be stored in order, and they compare correctly as strings because they all have the same `ISBN-` prefix and four digits.

---

### C2. Sorting

#### (a) Insertion sort on [7, 3, 9, 1, 5]

**How it works:** the left part of the list is kept sorted. Each pass takes the next item (the *key*), shifts every bigger item in the sorted part one place to the right, and drops the key into the gap.

**Hand trace** (the sorted part is everything up to and including the key's new position):

| Pass | Key | What happens | List after the pass |
|---|---|---|---|
| start | – | – | [7, 3, 9, 1, 5] |
| 1 | 3 | 7 > 3, so 7 shifts right; 3 goes to index 0 | [3, 7, 9, 1, 5] |
| 2 | 9 | 7 < 9, so nothing moves; 9 stays | [3, 7, 9, 1, 5] |
| 3 | 1 | 9, 7 and 3 are all > 1, so all three shift right; 1 goes to index 0 | [1, 3, 7, 9, 5] |
| 4 | 5 | 9 and 7 shift right; 3 < 5 stops it; 5 goes to index 2 | [1, 3, 5, 7, 9] |

4 passes for 5 items (n − 1 passes). The function `insertion_sort(items, show_passes=True)` prints the list after every pass, and its output (below) matches the hand trace line for line. It works on a copy, so the original list is not changed.

#### (b) Bubble sort and selection sort compared with insertion sort

- **Bubble sort:** repeatedly compares *neighbouring* pairs and swaps them if they're in the wrong order, so the largest item "bubbles" to the end on each pass. Insertion sort instead takes one new item and slides it back into an already sorted left part.
- **Selection sort:** each pass scans the whole unsorted part to *find the smallest* item, then makes one swap to put it in place. It always does about n²/2 comparisons, even on a sorted list, whereas insertion sort stops early and is O(n) on an already sorted list.

#### (c) `sorted()` with a key: genre A to Z, then price highest first

```python
sorted(books, key=lambda book: (book["genre"], -book["price"]))
```

The key gives each book a tuple, and Python compares tuples item by item: first the genre (A to Z), and only when genres tie, the second item. Negating the price makes the highest price the smallest number, so it comes first, while the genre still sorts ascending. One `sorted()` call handles both orders.

**Output:**

```
=== C2. Sorting ===
(a) insertion_sort([7, 3, 9, 1, 5]), list after every pass:
  pass 1 (key 3): [3, 7, 9, 1, 5]
  pass 2 (key 9): [3, 7, 9, 1, 5]
  pass 3 (key 1): [1, 3, 7, 9, 5]
  pass 4 (key 5): [1, 3, 5, 7, 9]
  result: [1, 3, 5, 7, 9]
  matches the hand trace -> True
  original list unchanged -> [7, 3, 9, 1, 5]
(c) sort_books_by_genre_then_price(BOOKS):
  Data          600  Python for Data
  Data          520  Cloud Basics
  Data          420  Data Stories
  Fiction       380  Never Odd or Even
  Fiction       350  The Silent River
  Fiction       310  Hill Station Tales
  Fiction       299  Monsoon Letters
  Programming   650  Algorithms Made Easy
  Programming   550  Python Crash Path
  Programming   480  Learning SQL Fast
```

---

### C3. Strings + two pointers

```python
def is_palindrome_title(title):
    left, right = 0, len(title) - 1
    while left < right:
        if not title[left].isalnum():       # skip space/punctuation on the left
            left += 1
        elif not title[right].isalnum():    # skip space/punctuation on the right
            right -= 1
        elif title[left].lower() != title[right].lower():
            return False                    # mismatch: not a palindrome
        else:
            left += 1                       # match: move both inwards
            right -= 1
    return True
```

**How it works:** one pointer starts at the first character and one at the last. Each loop either skips a character that isn't a letter or digit, or compares the two characters in lower case. A mismatch returns `False` at once. A match moves both pointers inwards. When the pointers meet or cross, every pair has matched, so the title is a palindrome. The string is never reversed or copied, so it uses O(1) extra space.

**Trace for "Step on no pets!":** the right pointer first skips `!`. Then it compares S/s, t/t, e/e, p/p, skips the spaces, o/o, n/n, and the pointers meet in the middle. True.

**"Monsoon Letters":** the first comparison is M against s, a mismatch, so it returns False straight away.

**Output:**

```
=== C3. Strings + two pointers ===
is_palindrome_title('Never Odd or Even') -> True
is_palindrome_title('Monsoon Letters') -> False
is_palindrome_title('Step on no pets!') -> True
```

---

### C4. Hashing

Dicts and sets are hash tables. Python turns the key into a number (its hash) that points almost straight to where the value is stored, so a lookup, insert or membership test takes **O(1) on average**, with no scan through the data. Every function here makes one pass over the data, so each is O(n).

#### (a) `genre_frequency(books)`: dict

For each book, `counts[genre] = counts.get(genre, 0) + 1`. `get(..., 0)` returns 0 the first time a genre is seen. Result: Programming 3, Data 3, Fiction 4 (10 books in total).

#### (b) `find_duplicates(isbns)`: set

A `seen` set holds every ISBN met so far. If an ISBN is already in `seen`, it goes into `duplicates`. The real ISBN list has no duplicates, so the result is an empty set. To show the function working, a second test adds three repeated ISBNs. Because `duplicates` is also a set, ISBN-1003 is reported once even though it appears three times. A nested-loop version, comparing every pair, would be O(n²).

#### (c) `two_sum_budget(books, budget)`: one pass with a dict

For each book, the other book would need to cost `budget − price`. A dict maps price → title for the books already passed, so "have I seen that price?" is one O(1) lookup. If yes, the pair is returned. If not, the current book is added and the loop moves on.

| Budget | Result | Why |
|---|---|---|
| 900 | Python Crash Path + The Silent River | At The Silent River (350), 900 − 350 = 550 was already seen (Python Crash Path) |
| 1000 | The Silent River + Algorithms Made Easy | At Algorithms Made Easy (650), 1000 − 650 = 350 was already seen. (Learning SQL Fast 480 + Cloud Basics 520 also works, but the question asks for *any* pair, and the first one found is returned.) |
| 100 | None | The cheapest book is Rs.299, so no two prices can add up to 100 |

A book is checked *before* it's added to the dict, so it can't be paired with itself, e.g. one Rs.500 book for a budget of 1000.

#### (d) `group_by_author(books)`

`groups.setdefault(author, []).append(title)` creates an empty list the first time an author appears, then appends to it. Titles stay in list order. R. Menon, A. Iyer and K. Das each have two books.

**Output:**

```
=== C4. Hashing ===
(a) genre_frequency(BOOKS) -> {'Programming': 3, 'Data': 3, 'Fiction': 4}
(b) find_duplicates(ISBNS) -> set()
    find_duplicates(ISBNS + ['ISBN-1003', 'ISBN-1008', 'ISBN-1003']) -> ['ISBN-1003', 'ISBN-1008']
(c) two_sum_budget(BOOKS, 900) -> ('Python Crash Path', 'The Silent River')
(c) two_sum_budget(BOOKS, 1000) -> ('The Silent River', 'Algorithms Made Easy')
(c) two_sum_budget(BOOKS, 100) -> None
(d) group_by_author(BOOKS):
    R. Menon: ['Python Crash Path', 'Learning SQL Fast']
    A. Iyer: ['Data Stories', 'Cloud Basics']
    K. Das: ['The Silent River', 'Hill Station Tales']
    S. Rao: ['Monsoon Letters']
    P. Nair: ['Algorithms Made Easy']
    T. Bose: ['Never Odd or Even']
    M. Khan: ['Python for Data']
```

---

### C5. Stack and queue

#### `UndoStack`: a stack on a Python list (last in, first out)

Undo has to reverse the *most recent* action first, which is exactly what a stack does. The end of the list is the top: `push` is `list.append()`, `pop` is `list.pop()`, and `peek` reads `list[-1]`. All of these work at the end of the list, so they're O(1) and nothing has to shift. `is_empty` checks the length.

#### `Waitlist`: a queue on `collections.deque` (first in, first out)

Reservations must be fair: whoever joined first gets the book first. `join` adds to the back with `append()`, and `next_member` takes from the front with `popleft()`. Both are O(1) on a deque. `length` returns `len()`.

#### Clear errors when empty

`pop()` and `peek()` on an empty stack, and `next_member()` on an empty waitlist, check first and raise `IndexError` with a message that says what's wrong, e.g. "UndoStack is empty: nothing to undo". Without the check, the caller would get Python's general "pop from empty list", which doesn't say *which* structure was empty or why.

#### Why a list is a poor choice for the queue

A queue removes from the *front*. On a list, `list.pop(0)` removes item 0, and then every remaining item has to shift one place left to fill the gap. That makes each removal **O(n)**, so serving a waitlist of n members costs O(n²) in total. A `deque` is built to add and remove at both ends without shifting anything, so `popleft()` is **O(1)**. (A list is fine for the stack because a stack only works at the *end* of the list.)

**Output:** the waitlist uses Monsoon Letters, which has 0 copies available in the database.

```
=== C5. Stack and queue ===
UndoStack: is_empty() -> True
  push('borrow M101 ISBN-1001')
  push('borrow M101 ISBN-1003')
  push('return M101 ISBN-1005')
  peek() -> 'return M101 ISBN-1005'
  pop() -> 'return M101 ISBN-1005'
  pop() -> 'borrow M101 ISBN-1003'
  pop() -> 'borrow M101 ISBN-1001'
  is_empty() -> True
  pop() on empty -> IndexError: UndoStack is empty: nothing to undo
  peek() on empty -> IndexError: UndoStack is empty: nothing to peek at
Waitlist for ISBN-1005 Monsoon Letters:
  join('M104') -> length 1
  join('M106') -> length 2
  join('M102') -> length 3
  next_member() -> 'M104', length 2
  next_member() -> 'M106', length 1
  next_member() -> 'M102', length 0
  next_member() on empty -> IndexError: Waitlist is empty: no member is waiting
```

---

### C6. Linked list

**`Node`** holds one loan (`data`) and `next`, a reference to the following node, or `None` for the last one.

**`LoanHistory`** stores only `head`, the first node. The loans are chained head → next → next … → `None`, in the order they happened.

- **`append(data)`:** if the list is empty, the new node becomes the head. Otherwise it starts at the head, follows `next` until it reaches the node whose `next` is `None`, and links the new node there.
- **`to_list()`:** walks from the head to the end, copying each node's data into a Python list.
- **`count()`:** walks the same way, adding 1 per node.

The test data is M101 Anitha R's four loans from the Appendix, in date order: L01, L02, L03 and L12.

```
head → [L01 Python Crash Path] → [L02 The Silent River] → [L03 Algorithms Made Easy] → [L12 Python for Data] → None
```

#### The cost of append without a tail pointer

With only a head pointer, the list doesn't know where its last node is. Every `append` has to start at the head and step through every node to find the end, so appending to a list of n loans costs **O(n)**. Building a history of n loans one by one costs 1 + 2 + … + (n − 1), which is **O(n²)** in total. For Anitha's 4th loan (L12), `append` had to step past L01, L02 and L03 first.

**Fix:** also keep a `tail` reference to the last node. Then `append` just does `tail.next = new_node; tail = new_node`, which is **O(1)** however long the history is. Likewise, keeping a running size counter would make `count()` O(1) instead of a full traversal. Here `count()` traverses, as the question asks.

**Output:**

```
=== C6. Linked list ===
LoanHistory for M101 Anitha R: count() -> 0, to_list() -> []
  append(('L01', 'Python Crash Path')) -> count 1
  append(('L02', 'The Silent River')) -> count 2
  append(('L03', 'Algorithms Made Easy')) -> count 3
  append(('L12', 'Python for Data')) -> count 4
  to_list() -> [('L01', 'Python Crash Path'), ('L02', 'The Silent River'), ('L03', 'Algorithms Made Easy'), ('L12', 'Python for Data')]
  count() -> 4
```

---

### C7. Recursion

A recursive function calls itself on a smaller version of the same problem. It needs a **base case**, a version small enough to answer directly that stops the calls, and a **recursive case** that moves the problem towards the base case. Each function in [dsa_tools.py](dsa_tools.py) marks both with comments.

#### (a) `sum_of_digits(n)`

```python
if n < 10:                              # base case: a single digit
    return n
return n % 10 + sum_of_digits(n // 10)  # recursive case: last digit + the rest
```

`n % 10` is the last digit and `n // 10` drops it. For 2026: 6 + sum_of_digits(202) → 2 + sum_of_digits(20) → 0 + sum_of_digits(2) → 2 (base case). Adding back up: 2 + 0 + 2 + 6 = **10**.

#### (b) `count_books(shelf)`

```python
for value in shelf.values():
    if isinstance(value, dict):
        total += count_books(value)     # recursive case: a sub-section
    else:
        total += value                  # base case: a plain count of books
```

Each value is either a number, which is added directly, or another dict, which is counted the same way. This works however deep the nesting goes. "Data" sits two levels down inside "Tech".
Fiction (12 + 5 = 17) + Tech (8 + (4 + 3) = 15) + Magazines 6 = **38**.

#### (c) `fib(n)`

```python
if n < 2:                               # base case: fib(0) = 0, fib(1) = 1
    return n
return fib(n - 1) + fib(n - 2)          # recursive case
```

#### Why naive `fib(35)` is slow

Each call makes **two** more calls, so the number of calls roughly doubles with every step of n: **O(2ⁿ)**. Most of that work is repeated. `fib(35)` calls `fib(34)` and `fib(33)`, but `fib(34)` calls `fib(33)` again, and so on all the way down. In total, `fib(35)` makes **29,860,703 calls** to produce one number. For example, it works out `fib(30)` 8 times and `fib(2)` 5,702,887 times. In the run below it took about 5.7 seconds.

#### One fix: memoisation

Remember each answer the first time it's worked out, and look it up after that. `fib_memo` is the same function with `@functools.lru_cache` added, which stores results in a dict keyed by n. Each `fib_memo(k)` for k = 0 … 35 is now computed only **once**, so the time drops to **O(n)**: 36 real computations instead of nearly 30 million calls. In the run below, it gave the same answer in a fraction of a millisecond. (A plain loop that keeps only the last two values would also be O(n) time, using O(1) space.)

**Output:** the times vary from run to run and machine to machine.

```
=== C7. Recursion ===
(a) sum_of_digits(2026) -> 10
(b) count_books(SHELF) -> 38
(c) fib(n) for n = 0..10 -> [0, 1, 1, 2, 3, 5, 8, 13, 21, 34, 55]
    naive fib(35)    -> 9227465 in 5.817 s
    fib_memo(35)     -> 9227465 in 0.000222 s
```

---

### C8. Big-O table

n = number of items (books, ISBNs, loans or members); g = number of distinct genres; d = number of digits; s = number of sections in the shelf. "Average" means the usual case for hash lookups, which can degrade only in rare collision cases.

| Q | Function | Time | Space | Reason |
|---|---|---|---|---|
| C1 | `linear_search(items, target)` | O(n) | O(1) | May have to check every item before finding the target or giving up. |
| C1 | `binary_search(sorted_items, target)` | O(log n) | O(1) | The search range halves each step; only three indexes are stored. |
| C2 | `insertion_sort(items)` | O(n²) worst/avg, O(n) best | O(n) | Each key may shift past all earlier items; already sorted means no shifts. Space is the copy, and the sorting itself is in place. |
| C2 | `sort_books_by_genre_then_price(books)` | O(n log n) | O(n) | `sorted()` uses Timsort and returns a new list. |
| C3 | `is_palindrome_title(title)` | O(n) | O(1) | Each character is visited at most once by one of the two pointers, with no reversed copy. |
| C4 | `genre_frequency(books)` | O(n) | O(g) | One pass with O(1) average dict updates; one entry per genre. |
| C4 | `find_duplicates(isbns)` | O(n) | O(n) | One pass with O(1) average set lookups; `seen` can hold every ISBN. |
| C4 | `two_sum_budget(books, budget)` | O(n) | O(n) | One pass; each "needed price" check is an O(1) average dict lookup. |
| C4 | `group_by_author(books)` | O(n) | O(n) | One pass; every title is stored once in some author's list. |
| C5 | `UndoStack.push` | O(1) amortised | O(1) | `list.append` at the end; an occasional resize averages out. |
| C5 | `UndoStack.pop` / `peek` / `is_empty` | O(1) | O(1) | Works only at the end of the list, so nothing shifts. |
| C5 | `Waitlist.join` / `next_member` / `length` | O(1) | O(1) | A deque adds at the back and removes at the front without shifting. |
| C6 | `Node(data)` | O(1) | O(1) | Stores one value and one link. |
| C6 | `LoanHistory.append` | O(n) | O(1) | No tail pointer, so it walks to the last node first. |
| C6 | `LoanHistory.to_list` | O(n) | O(n) | Visits every node and builds a list of n items. |
| C6 | `LoanHistory.count` | O(n) | O(1) | Visits every node, keeping only a counter. |
| C7 | `sum_of_digits(n)` | O(d) | O(d) | One call per digit; d calls wait on the call stack. |
| C7 | `count_books(shelf)` | O(s) | O(depth) | Every section is visited once; the stack is as deep as the nesting. |
| C7 | `fib(n)` (naive) | O(2ⁿ) | O(n) | Two calls per call, repeating the same work; at most n calls are on the stack at once. |
| C7 | `fib_memo(n)` | O(n) | O(n) | Each value from 0 to n is computed once and cached. |

The same complexities appear in each function's docstring in [dsa_tools.py](dsa_tools.py).

---

## Part D: Connecting Python to the Database

Code: [db_layer.py](db_layer.py). It uses the standard `sqlite3` module (Python DB-API 2.0, PEP 249) against [schema.sql](schema.sql). Run with `python db_layer.py`. Every run rebuilds `booknest.db` from `schema.sql` first, so the results are the same each time.

### D1. `get_connection()` and `setup()`

```python
def get_connection(db_path=DB_PATH):
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def setup(db_path=DB_PATH, schema_path=SCHEMA_PATH):
    schema_sql = Path(schema_path).read_text(encoding="utf-8")
    conn = get_connection(db_path)
    try:
        conn.executescript(schema_sql)
        conn.commit()
    finally:
        conn.close()
```

- **`get_connection()`** opens `booknest.db` and turns foreign keys on. SQLite leaves foreign keys **off** by default, and the setting belongs to each connection, not to the database file. That's why it's switched on inside `get_connection()`: every connection the program opens enforces `loans.book_id → books` and `loans.member_id → members`.
- **`setup()`** reads `schema.sql` and runs it with `executescript()`, which runs many statements in one go. The script drops and re-creates the three tables and loads the Appendix data. `finally` closes the connection even if the script fails.
- The paths are built from the location of `db_layer.py`, so it works whichever folder you run it from.

#### What the connection and cursor objects each do

- **Connection (`sqlite3.Connection`)** is the link to one database file. It owns the **transaction**: `commit()` saves the changes made since the last commit, and `rollback()` throws them away. It also holds per-connection settings like `PRAGMA foreign_keys`, and `close()` releases the file.
- **Cursor (`sqlite3.Cursor`)** is the object that **runs a statement and walks through its results**. `cursor.execute(sql, params)` sends one statement, and `fetchone()` / `fetchall()` read the result rows. It also reports details such as `rowcount`, the rows changed by the last UPDATE. One connection can have several cursors. They all share the connection's transaction.

In short: the connection decides *where* the data lives and *when* changes become permanent; the cursor does the actual *asking* and *reading*.

**Output:** the last line proves foreign keys are on. A loan for a book that doesn't exist (B99) is rejected.

```
=== D1. get_connection() and setup() ===
setup(): database created from schema.sql -> booknest.db
PRAGMA foreign_keys -> 1 (1 = on)
books: 10 rows
members: 6 rows
loans: 12 rows
insert loan for missing book B99 -> IntegrityError: FOREIGN KEY constraint failed
```

---

### D2. `member_loans(conn, member_id)`: parameterised join

```python
sql = """
    SELECT l.loan_id, b.title, l.loan_date, l.due_date, l.return_date, l.fine
    FROM   loans AS l
    JOIN   books AS b ON b.book_id = l.book_id
    WHERE  l.member_id = ?
    ORDER  BY l.loan_date
"""
cur.execute(sql, (member_id,))
return cur.fetchall()
```

- **The join:** `loans` holds only `book_id`, so it's joined to `books` to get the title. The query returns one row per loan.
- **The parameter:** the SQL contains a `?` placeholder, and the member id goes separately as a tuple, `(member_id,)`. The trailing comma makes it a one-item tuple. sqlite3 sends the value to the database *as data*, never as part of the SQL text, so it can't change what the query does. D3 shows why that matters.
- `fetchall()` returns a list of tuples, which the test block unpacks straight into named variables.

**Output:** M101 Anitha R's four loans, matching L01, L02, L03 and L12 in the Appendix. `None` is how Python shows SQL NULL, so these three loans aren't returned yet.

```
=== D2. member_loans(conn, 'M101') ===
loan_id | title                | loan_date  | due_date   | return_date | fine
L01     | Python Crash Path    | 2026-11-01 | 2026-11-15 | 2026-11-14  | 0
L02     | The Silent River     | 2026-11-20 | 2026-12-04 | None        | 0
L03     | Algorithms Made Easy | 2026-12-01 | 2026-12-15 | None        | 0
L12     | Python for Data      | 2026-12-08 | 2026-12-22 | None        | 0
```

---

### D3. The danger of string-formatted SQL

```python
# UNSAFE: the input is pasted into the SQL text
sql = f"SELECT member_id, name, email FROM members WHERE email = '{email}'"
conn.execute(sql)

# SAFE: the SQL has a placeholder; the input travels separately as a value
sql = "SELECT member_id, name, email FROM members WHERE email = ?"
conn.execute(sql, (email,))
```

#### Called with `x' OR '1'='1`

**`unsafe_lookup` returns all 6 members.** The f-string pastes the input into the SQL, and the input's own quote marks close the string early. The database receives:

```sql
SELECT member_id, name, email FROM members WHERE email = 'x' OR '1'='1'
```

The input has turned into SQL code: `email = 'x'` matches nobody, but `OR '1'='1'` is true for **every** row, so the WHERE clause lets the whole table through. A login form or a "find my account" box built this way would leak every member's name and email. Worse input, such as `'; DROP TABLE loans; --`, could try to change or destroy data. This is **SQL injection**.

**`safe_lookup` returns 0 rows.** With `?`, the SQL text is fixed before the value arrives, and sqlite3 passes the value to the database separately, as plain data. The database looks for a member whose email is literally the 12 characters `x' OR '1'='1`, quotes and all. No email matches, so the result is empty, which is the correct answer.

**With a normal email** (`anitha@example.com`), both functions return the same single row. The unsafe version looks fine in normal use and fails only when someone types a quote, which is why it's dangerous.

**Rule:** never build SQL by pasting in user input with f-strings, `%` or `+`. Always use placeholders (`?` in sqlite3) and pass the values as the second argument of `execute()`.

**Output:**

```
=== D3. unsafe_lookup vs safe_lookup ===
email = 'anitha@example.com'
  SQL the f-string builds: SELECT member_id, name, email FROM members WHERE email = 'anitha@example.com'
  unsafe_lookup -> 1 row(s)
    ('M101', 'Anitha R', 'anitha@example.com')
  safe_lookup   -> 1 row(s)
    ('M101', 'Anitha R', 'anitha@example.com')
email = "x' OR '1'='1"
  SQL the f-string builds: SELECT member_id, name, email FROM members WHERE email = 'x' OR '1'='1'
  unsafe_lookup -> 6 row(s)
    ('M101', 'Anitha R', 'anitha@example.com')
    ('M102', 'Bharath K', 'bharath@example.com')
    ('M103', 'Celina D', 'celina@example.com')
    ('M104', 'Dinesh M', 'dinesh@example.com')
    ('M105', 'Eswari P', 'eswari@example.com')
    ('M106', 'Faizal A', 'faizal@example.com')
  safe_lookup   -> 0 row(s)
```

---

### D4. `return_book(conn, loan_id, return_date)`: one transaction

```python
cur = conn.cursor()
try:
    cur.execute("BEGIN")
    # 1. Look up the loan and the member's type (parameterised)
    cur.execute("""SELECT l.book_id, l.due_date, l.return_date, m.member_type
                   FROM loans AS l JOIN members AS m ON m.member_id = l.member_id
                   WHERE l.loan_id = ?""", (loan_id,))
    row = cur.fetchone()
    if row is None:
        raise ValueError(f"Loan {loan_id} does not exist")
    book_id, due_date, already_returned, member_type = row
    if already_returned is not None:
        raise ValueError(f"Loan {loan_id} was already returned on {already_returned}")

    # 2. Days late and fine for that member type
    days_late = max(0, (date.fromisoformat(return_date) - date.fromisoformat(due_date)).days)
    fine = days_late * FINE_PER_DAY[member_type]          # {"Student": 5, "Staff": 2}

    # 3. Update the loan and the book
    cur.execute("UPDATE loans SET return_date = ?, fine = ? WHERE loan_id = ? AND return_date IS NULL",
                (return_date, fine, loan_id))
    cur.execute("UPDATE books SET available = available + 1 WHERE book_id = ?", (book_id,))
    conn.commit()                                         # success: save both updates
    return fine
except Exception:
    conn.rollback()                                       # any error: undo everything
    raise
```

**Steps:**
1. **`BEGIN`** starts the transaction, so the lookup and both updates form one unit.
2. **Look up** the loan, joined to `members` to get the member type. A missing loan or one that's already returned raises `ValueError`.
3. **Calculate:** days late = return date − due date, never below 0, so an early return costs nothing. Fine = days late × Rs.5 (Student) or Rs.2 (Staff).
4. **Update** both tables: the loan's `return_date` and `fine`, and the book's `available + 1`.
5. **`commit()`** if everything worked. **`rollback()`** on *any* exception, whether it's one of our `ValueError`s or a database error such as a CHECK failure. The error is then re-raised so the caller knows the return didn't happen.

**The fines:**
- **L02:** Anitha R, Student, due 2026-12-04. 11 days late × Rs.5 = **Rs.55**.
- **L05:** Bharath K, Staff, due 2026-12-09. 6 days late × Rs.2 = **Rs.12**.

Both match the self-check, and L02's Rs.55 also matches the SQL transaction in A8.

**The rejected attempts:**
- **L02 again** is rejected because its `return_date` is already set. Without this check, the second return would add a second copy of B03 to the shelf that doesn't exist.
- **L99** is rejected because no such loan exists.

In both cases `rollback()` ran. The output shows `conn.in_transaction` is `False` afterwards, so no half-open transaction is left behind. The before/after check also shows nothing changed: the same return dates and fines, 12 loan rows, and 11 available copies in total. Both rejections happen *before* any UPDATE runs. The same `except` / `rollback()` would also undo the loan update if the book update failed after it, so the two tables can never disagree.

The `AND return_date IS NULL` in the UPDATE is a second safeguard: even without the Python check, an already-returned loan would not be updated again.

**Output:**

```
=== D4. return_book(conn, loan_id, return_date) ===
  Before:
    L02 (B03): return_date=None, fine=0, book available=1
    L05 (B04): return_date=None, fine=0, book available=1
    loans rows=12, total available copies=9
  return_book(conn, 'L02', '2026-12-15') -> COMMITTED, fine Rs.55
  return_book(conn, 'L05', '2026-12-15') -> COMMITTED, fine Rs.12
  After the two returns:
    L02 (B03): return_date=2026-12-15, fine=55, book available=2
    L05 (B04): return_date=2026-12-15, fine=12, book available=2
    loans rows=12, total available copies=11
  return_book(conn, 'L02', '2026-12-15') -> REJECTED and rolled back: Loan L02 was already returned on 2026-12-15
  return_book(conn, 'L99', '2026-12-15') -> REJECTED and rolled back: Loan L99 does not exist
  conn.in_transaction after the rejections -> False
  After the two rejected attempts (unchanged):
    L02 (B03): return_date=2026-12-15, fine=55, book available=2
    L05 (B04): return_date=2026-12-15, fine=12, book available=2
    loans rows=12, total available copies=11
```

---

### D5. SQLAlchemy ORM instead of raw sqlite3

With the SQLAlchemy ORM, `books`, `members` and `loans` would become Python classes (`Book`, `Member`, `Loan`) with relationships, and I'd work with objects such as `loan.member.member_type` instead of writing SQL strings and unpacking tuples.
Placeholders, joins, and commit/rollback would be handled by a `Session`, and the same code could move from SQLite to PostgreSQL by changing only the connection URL.
I'd choose **raw sqlite3** for a small script or a lesson like this one, where I want to see and control the exact SQL with no extra dependency.
I'd choose the **ORM** for a larger, growing application with many tables and developers, where models, relationships, safer defaults and database portability save more time than the extra layer costs.
