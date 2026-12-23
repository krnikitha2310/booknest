# BookNest Library System — Answers

| Part            | File(s)                                              | Run                        |
|-----------------|------------------------------------------------------|----------------------------|
| A — SQL         | [schema.sql](schema.sql), [queries.sql](queries.sql) | see [README.md](README.md) |
| B — OOP         | [booknest.py](booknest.py)                           | `python booknest.py`       |
| C — DSA         | [dsa_tools.py](dsa_tools.py)                         | `python dsa_tools.py`      |
| D — Python ↔ DB | [db_layer.py](db_layer.py)                           | `python db_layer.py`       |

---

## Part A: Database (SQL)

### A1. Normalisation

**1NF.** *Problem removed:* repeating groups. One cell held several books. *Fix:* one row per loan, one value per column.

| member    | email               | type    | title             | author   | genre       | price | loan_date  | due_date   |
|-----------|---------------------|---------|-------------------|----------|-------------|-------|------------|------------|
| Anitha R  | anitha@example.com  | Student | Python Crash Path | R. Menon | Programming | 550   | 2026-11-01 | 2026-11-15 |
| Anitha R  | anitha@example.com  | Student | The Silent River  | K. Das   | Fiction     | 350   | 2026-11-20 | 2026-12-04 |
| Bharath K | bharath@example.com | Staff   | Data Stories      | A. Iyer  | Data        | 420   | 2026-10-10 | 2026-10-24 |

**2NF.** *Problem removed:* partial dependencies on the key (email, title, loan_date). Member columns depend only on `email`, and book columns only on `title`. That causes update, insert and delete anomalies. *Fix:* split into three tables:
`members(member_id PK, name, email, member_type)` · `books(book_id PK, title, author, genre, price)` · `loans(member_id FK, book_id FK, loan_date, due_date)`

**3NF.** *Problem removed:* transitive dependencies, where a non-key column depends on another non-key column. *Fix:* loans get their own key `loan_id` and keep only the FKs, never member or book details. The fine rate and borrow limit depend on `member_type`, so they're a rule per type, not columns on every member.
**Final:** `books(book_id PK, isbn UK, title, author, genre, price, copies, available)` · `members(member_id PK, name, email UK, member_type, city, join_date)` · `loans(loan_id PK, book_id FK, member_id FK, loan_date, due_date, return_date, fine)`

**Denormalisation.** *Situation:* store `books.available` instead of calculating `copies − open loans` on every lookup, because the desk checks availability constantly. *Risk:* the stored count can drift from the loan rows if one update happens without the other. Every borrow or return must update both in one transaction.

---

### A2. ER diagram

![BookNest ER diagram](er_diagram.svg)

- **MEMBERS 1 — 0..\* LOANS:** a member has zero or more loans; each loan belongs to exactly one member.
- **BOOKS 1 — 0..\* LOANS:** a book appears in zero or more loans; each loan is for exactly one book.
- So members and books are many-to-many, and `loans` resolves that link.

**Why `loan_date`, `due_date` and `fine` belong in `loans`:** they describe one borrowing event, not the book or the member on their own. One book is borrowed many times (B01 in L01 and L10), and one member holds several loans at once (M101 has L02, L03 and L12). Only a loan row has exactly one value for each.

---

### A3. DDL and data

**Output** (load `schema.sql`, count the rows, then try inserts that break each constraint):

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

**(a) Fiction books priced 300–400, most expensive first**
```
book_id | title              | author  | genre   | price
--------+--------------------+---------+---------+------
B07     | Never Odd or Even  | T. Bose | Fiction | 380
B03     | The Silent River   | K. Das  | Fiction | 350
B10     | Hill Station Tales | K. Das  | Fiction | 310
(3 rows)
```

**(b) Titles containing "Python"**
```
book_id | title             | author   | genre       | price
--------+-------------------+----------+-------------+------
B01     | Python Crash Path | R. Menon | Programming | 550
B09     | Python for Data   | M. Khan  | Data        | 600
(2 rows)
```

**(c) Members from Chennai or Madurai who joined in 2025**
```
member_id | name     | city    | join_date
----------+----------+---------+-----------
M101      | Anitha R | Chennai | 2025-06-10
M103      | Celina D | Chennai | 2025-01-15
(2 rows)
```

**(d) The 3 most expensive books**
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

**(a) INNER JOIN: books currently on loan, earliest due date first**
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

**(b) LEFT JOIN: books never borrowed**
```
book_id | title
--------+-------------------
B10     | Hill Station Tales
(1 rows)
```

**(c) RIGHT JOIN: every member with their number of loans**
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

**(d) What a FULL OUTER JOIN of books and loans returns**
It returns every matched book–loan pair (12 rows), plus books with no loan, with NULL loan columns (B10), plus loans with no book, with NULL book columns. The foreign key makes that last group impossible, so here it's **13 rows**, the same as `books LEFT JOIN loans`.

---

### A6. Aggregations

**(a) Members with 3 or more loans**
```
member_id | name     | total_loans
----------+----------+------------
M101      | Anitha R | 4
(1 rows)
```

**(b) Per genre: loans, total fines, highest fine**
```
genre       | loan_count | total_fines | highest_fine
------------+------------+-------------+-------------
Data        | 4          | 46          | 30
Fiction     | 4          | 0           | 0
Programming | 4          | 0           | 0
(3 rows)
```

**(c) Per genre: average (1 dp), minimum and maximum price**
```
genre       | avg_price | min_price | max_price
------------+-----------+-----------+----------
Data        | 513.3     | 420       | 600
Fiction     | 334.8     | 299       | 380
Programming | 560.0     | 480       | 650
(3 rows)
```

---

### A7. Subqueries

**(a) Books priced above the average (455.9)**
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

**(b) Members with an overdue loan (not returned, due before 2026-12-15)**
```
name
---------
Anitha R
Bharath K
(2 rows)
```

---

### A8. DML & transactions

**Fine for L02:** 11 days late × Rs.5 (Student) = **Rs.55**
```
loan_id | name     | member_type | due_date   | return_date | days_late | rate_per_day | fine
--------+----------+-------------+------------+-------------+-----------+--------------+-----
L02     | Anitha R | Student     | 2026-12-04 | 2026-12-15  | 11        | 5            | 55
(1 rows)
```

**Transaction 1 (L02, COMMIT) and transaction 2 (L03, ROLLBACK):**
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
Proof of the rollback: both L03 updates changed a row, but the L03/B06 row afterwards is identical to the row before.

**ACID, using this example:**
- **Atomicity:** the loan update and the book update happen together or not at all. The ROLLBACK undid both.
- **Consistency:** constraints still hold after the transaction, e.g. `available BETWEEN 0 AND copies`.
- **Isolation:** another connection never sees L02 returned while B03's count is still old.
- **Durability:** after COMMIT, the Rs.55 fine and B03's new count survive a crash.

---

### A9. Indexes

**Before the index:** a full table scan.
```
id | parent | notused | detail
---+--------+---------+-----------
2  | 0      | 216     | SCAN loans
(1 rows)
```

`CREATE INDEX idx_loans_member_id ON loans (member_id);`

**After the index:** a B-tree lookup.
```
id | parent | notused | detail
---+--------+---------+-----------------------------------------------------------
3  | 0      | 61      | SEARCH loans USING INDEX idx_loans_member_id (member_id=?)
(1 rows)
```

**When an index is not a good idea:** on a low-selectivity column like `members.member_type`, which has only two values. A lookup still matches about half the table, so the index doesn't speed up reads. Every INSERT, UPDATE and DELETE still has to maintain it.

---

## Part B: Python + OOP

### B1. Setup

```
> python -m venv .venv
> .\.venv\Scripts\Activate.ps1
(.venv) > python -m pip install -r requirements.txt
(no packages to install - completed without errors)
```
Full commands for Windows and macOS/Linux are in [README.md](README.md).

### B2–B6. Where each is in `booknest.py`

| Q  | Shown by                                                                                                                                                                |
|----|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| B2 | `Book.total_books` (class attribute) vs `self.title` (instance attributes); `isbn` public, `_copies` protected, `__loans` private                                       |
| B3 | `Member(ABC)` → `StudentMember`, `StaffMember`; `StaffMember.describe()` uses `super()`; `print_report()` works on books and members (duck typing)                      |
| B4 | `available` `@property` with a setter that raises `ValueError`; `loans` returns a copy of `__loans`; abstract `borrow_limit` and `fine_per_day()`                       |
| B5 | dicts `books` and `members`; genre set in `genre_titles()`; dict comprehension; `kind, member_id, isbn, *rest = action`; `LibraryError` hierarchy; `try/except/finally` |
| B6 | `add_books(*books)`, `add_member(member, **details)`, `@log_action`, `books_on_loan()` generator, `filter`/`map` with `lambda`                                          |

**Output of `python booknest.py`.** Self-check: 3 actions fail, total fines Rs.26, 6 Book objects.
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

### B7. SOLID and private attributes

**Single Responsibility:** each class has one job. `Book` guards its own stock count, `Member` applies its own limit and fine rate, and `Library` only looks objects up and keeps the fines total. `Library.give_back()` leaves the fine to `member.return_book()`, so a change to the fine rule touches only `Member`.

**Open/Closed:** new behaviour is added without editing working code. A new `GuestMember(Member)` with its own `borrow_limit` and `fine_per_day()` works with `borrow()`, `return_book()`, `Library` and `print_report()` unchanged, because none of them checks the member type.

**Why Python has no true private attributes:**
Python only renames `__loans` to `_Member__loans` (name mangling), so it can still be reached from outside.
Privacy is a convention the language trusts programmers to follow, not something it enforces.

---

## Part C: Data Structures & Algorithms

### C1. Searching

```
=== C1. Searching (ISBN list) ===
ISBN list: ['ISBN-1001', 'ISBN-1002', 'ISBN-1003', 'ISBN-1004', 'ISBN-1005', 'ISBN-1006', 'ISBN-1007', 'ISBN-1008', 'ISBN-1009', 'ISBN-1010']
linear_search(ISBNS, 'ISBN-1008') -> 7
linear_search(ISBNS, 'ISBN-2000') -> -1
binary_search(ISBNS, 'ISBN-1008') -> index 7, steps 2
binary_search(ISBNS, 'ISBN-2000') -> index -1, steps 4
```
**Why binary search needs a sorted list:** it discards half the list after each comparison. That's only safe if everything on the discarded side is known to be smaller or bigger than the target. In an unsorted list, the target could be in the half that was thrown away.

### C2. Sorting

**(a) Hand trace of insertion sort on [7, 3, 9, 1, 5]**

| Pass | Key | List after pass |
|------|-----|-----------------|
| 1    | 3   | [3, 7, 9, 1, 5] |
| 2    | 9   | [3, 7, 9, 1, 5] |
| 3    | 1   | [1, 3, 7, 9, 5] |
| 4    | 5   | [1, 3, 5, 7, 9] |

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
```

**(b) How they differ from insertion sort**
- **Bubble sort:** repeatedly swaps neighbouring pairs, moving the largest item to the end each pass. Insertion sort instead slides each new item back into a sorted left part.
- **Selection sort:** each pass scans the unsorted part for the smallest item and makes one swap. It always does about n²/2 comparisons, whereas insertion sort is O(n) on sorted input.

**(c) Genre A to Z, then price highest first:** `sorted(books, key=lambda b: (b["genre"], -b["price"]))`
```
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

### C3. Palindrome titles (two pointers)

```
=== C3. Strings + two pointers ===
is_palindrome_title('Never Odd or Even') -> True
is_palindrome_title('Monsoon Letters') -> False
is_palindrome_title('Step on no pets!') -> True
```

### C4. Hashing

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

### C5. Stack and queue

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
**Why a list is a poor queue:** a queue removes from the front, and `list.pop(0)` shifts every remaining item left, which is O(n) per removal. `deque.popleft()` is O(1).

### C6. Linked list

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
**Cost of append without a tail pointer:** the list must walk from the head to the last node every time, so each append is **O(n)** and building n loans is O(n²). With a tail pointer, append is O(1).

### C7. Recursion

| Function             | Base case                  | Recursive case                         |
|----------------------|----------------------------|----------------------------------------|
| `sum_of_digits(n)`   | `n < 10` → `n`             | `n % 10 + sum_of_digits(n // 10)`      |
| `count_books(shelf)` | value is a number → add it | value is a dict → `count_books(value)` |
| `fib(n)`             | `n < 2` → `n`              | `fib(n - 1) + fib(n - 2)`              |

```
=== C7. Recursion ===
(a) sum_of_digits(2026) -> 10
(b) count_books(SHELF) -> 38
(c) fib(n) for n = 0..10 -> [0, 1, 1, 2, 3, 5, 8, 13, 21, 34, 55]
    naive fib(35)    -> 9227465 in 5.131 s
    fib_memo(35)     -> 9227465 in 0.000171 s
```
**Why naive `fib(35)` is slow:** each call makes two more calls and recomputes the same values again and again: about 30 million calls, O(2ⁿ).
**Fix:** memoisation. `fib_memo` uses `@lru_cache`, so each value is computed once, which is O(n).

### C8. Big-O summary

| Q  | Function                                   | Time              | Space    | Reason                                                      |
|----|--------------------------------------------|-------------------|----------|-------------------------------------------------------------|
| C1 | `linear_search`                            | O(n)              | O(1)     | May check every item                                        |
| C1 | `binary_search`                            | O(log n)          | O(1)     | Range halves each step                                      |
| C2 | `insertion_sort`                           | O(n²) · best O(n) | O(n)     | Each key may shift past all earlier items; copies the input |
| C2 | `sort_books_by_genre_then_price`           | O(n log n)        | O(n)     | `sorted()` (Timsort) returns a new list                     |
| C3 | `is_palindrome_title`                      | O(n)              | O(1)     | Each character visited once; no reversed copy               |
| C4 | `genre_frequency`                          | O(n)              | O(g)     | One pass; one dict entry per genre                          |
| C4 | `find_duplicates`                          | O(n)              | O(n)     | One pass; O(1) set lookups                                  |
| C4 | `two_sum_budget`                           | O(n)              | O(n)     | One pass; O(1) dict lookup per book                         |
| C4 | `group_by_author`                          | O(n)              | O(n)     | One pass; every title stored once                           |
| C5 | `UndoStack.push`                           | O(1) amortised    | O(1)     | Append at list end; occasional resize averages out          |
| C5 | `UndoStack.pop` · `peek` · `is_empty`      | O(1)              | O(1)     | Work at list end only                                       |
| C5 | `Waitlist.join` · `next_member` · `length` | O(1)              | O(1)     | deque adds/removes at both ends                             |
| C6 | `LoanHistory.append`                       | O(n)              | O(1)     | Walks to the last node (no tail)                            |
| C6 | `LoanHistory.to_list`                      | O(n)              | O(n)     | Visits every node; builds a list                            |
| C6 | `LoanHistory.count`                        | O(n)              | O(1)     | Visits every node; one counter                              |
| C7 | `sum_of_digits`                            | O(d)              | O(d)     | One call per digit                                          |
| C7 | `count_books`                              | O(s)              | O(depth) | Each section once; stack as deep as nesting                 |
| C7 | `fib` (naive)                              | O(2ⁿ)             | O(n)     | Two calls per call; repeated work                           |
| C7 | `fib_memo`                                 | O(n)              | O(n)     | Each value computed once and cached                         |

*n = items · g = genres · d = digits · s = shelf sections*

---

## Part D: Connecting Python to the Database

### D1. Connection and setup

```
=== D1. get_connection() and setup() ===
setup(): database created from schema.sql -> booknest.db
PRAGMA foreign_keys -> 1 (1 = on)
books: 10 rows
members: 6 rows
loans: 12 rows
insert loan for missing book B99 -> IntegrityError: FOREIGN KEY constraint failed
```
- **Connection:** the link to the database file. It owns the transaction (`commit()`, `rollback()`), holds settings like `PRAGMA foreign_keys`, and is closed with `close()`.
- **Cursor:** runs a statement (`execute()`) and reads its result rows (`fetchone()`, `fetchall()`).

### D2. `member_loans(conn, 'M101')`

```
=== D2. member_loans(conn, 'M101') ===
loan_id | title                | loan_date  | due_date   | return_date | fine
L01     | Python Crash Path    | 2026-11-01 | 2026-11-15 | 2026-11-14  | 0
L02     | The Silent River     | 2026-11-20 | 2026-12-04 | None        | 0
L03     | Algorithms Made Easy | 2026-12-01 | 2026-12-15 | None        | 0
L12     | Python for Data      | 2026-12-08 | 2026-12-22 | None        | 0
```

### D3. Unsafe vs safe lookup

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
**Difference:** the f-string pastes the input into the SQL, so it becomes `WHERE email = 'x' OR '1'='1'`. `'1'='1'` is true for every row, so all **6** members leak. With a `?` placeholder, the input is passed as a value, so the database looks for that exact text as an email and returns **0** rows.

### D4. `return_book` in one transaction

Self-check: L02 → Rs.55, L05 → Rs.12.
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

### D5. SQLAlchemy ORM vs raw sqlite3

With the ORM, the tables become Python classes (`Book`, `Member`, `Loan`), and I'd work with objects instead of writing SQL strings and unpacking tuples.
A `Session` handles parameters, joins and transactions, and switching databases only means changing the connection URL.
I'd choose raw sqlite3 for small scripts or learning, where I want to see and control the exact SQL with no extra dependency.
I'd choose the ORM for larger applications with many tables and developers, where models, relationships and portability are worth the extra layer.
