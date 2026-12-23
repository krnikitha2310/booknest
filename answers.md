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
