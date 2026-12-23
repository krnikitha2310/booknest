-- =====================================================================
-- BookNest Library System - queries.sql
-- Part A: queries, labelled by question number (SQLite)
-- Run after schema.sql has been loaded.
-- =====================================================================

-- =====================================================================
-- A4. Filtering
-- =====================================================================

-- A4(a) Fiction books priced BETWEEN 300 and 400, most expensive first.
SELECT book_id, title, author, genre, price
FROM   books
WHERE  genre = 'Fiction'
  AND  price BETWEEN 300 AND 400
ORDER  BY price DESC;

-- A4(b) Books whose title contains Python (LIKE).
SELECT book_id, title, author, genre, price
FROM   books
WHERE  title LIKE '%Python%';

-- A4(c) Members from Chennai or Madurai (IN) who joined during 2025.
SELECT member_id, name, city, join_date
FROM   members
WHERE  city IN ('Chennai', 'Madurai')
  AND  join_date BETWEEN '2025-01-01' AND '2025-12-31';

-- A4(d) The 3 most expensive books (LIMIT).
SELECT book_id, title, price
FROM   books
ORDER  BY price DESC
LIMIT  3;

-- =====================================================================
-- A5. Joins
-- =====================================================================

-- A5(a) INNER JOIN: every book currently on loan (not returned) with
--       member name, title and due date, earliest due date first.
SELECT l.loan_id, m.name AS member_name, b.title, l.due_date
FROM   loans   AS l
INNER JOIN books   AS b ON b.book_id   = l.book_id
INNER JOIN members AS m ON m.member_id = l.member_id
WHERE  l.return_date IS NULL
ORDER  BY l.due_date ASC;

-- A5(b) LEFT JOIN: books that have never been borrowed.
SELECT b.book_id, b.title
FROM   books AS b
LEFT JOIN loans AS l ON l.book_id = b.book_id
WHERE  l.loan_id IS NULL;

-- A5(c) RIGHT JOIN: every member with their number of loans,
--       including members with none.
SELECT m.member_id, m.name, COUNT(l.loan_id) AS loan_count
FROM   loans AS l
RIGHT JOIN members AS m ON m.member_id = l.member_id
GROUP  BY m.member_id, m.name
ORDER  BY m.member_id;

-- A5(d) FULL OUTER JOIN of books and loans (supporting query for the
--       written explanation in answers.md).
SELECT b.book_id, b.title, l.loan_id, l.member_id
FROM   books AS b
FULL OUTER JOIN loans AS l ON l.book_id = b.book_id
ORDER  BY b.book_id, l.loan_id;

-- =====================================================================
-- A6. Aggregations
-- =====================================================================

-- A6(a) Members with 3 or more loans in total (GROUP BY, HAVING).
SELECT m.member_id, m.name, COUNT(l.loan_id) AS total_loans
FROM   members AS m
INNER JOIN loans AS l ON l.member_id = m.member_id
GROUP  BY m.member_id, m.name
HAVING COUNT(l.loan_id) >= 3;

-- A6(b) Per genre: number of loans, total fines and highest fine.
SELECT b.genre,
       COUNT(l.loan_id) AS loan_count,
       SUM(l.fine)      AS total_fines,
       MAX(l.fine)      AS highest_fine
FROM   books AS b
INNER JOIN loans AS l ON l.book_id = b.book_id
GROUP  BY b.genre
ORDER  BY b.genre;

-- A6(c) Per genre: average (1 decimal), minimum and maximum book price.
SELECT genre,
       ROUND(AVG(price), 1) AS avg_price,
       MIN(price)           AS min_price,
       MAX(price)           AS max_price
FROM   books
GROUP  BY genre
ORDER  BY genre;

-- =====================================================================
-- A7. Subqueries
-- =====================================================================

-- A7(a) Books priced above the average book price.
SELECT book_id, title, price
FROM   books
WHERE  price > (SELECT AVG(price) FROM books)
ORDER  BY price DESC;

-- A7(b) Names of members who have an overdue loan
--       (not returned and due before 15 Dec 2026).
SELECT name
FROM   members
WHERE  member_id IN (
         SELECT member_id
         FROM   loans
         WHERE  return_date IS NULL
           AND  due_date < '2026-12-15'
       )
ORDER  BY name;

-- =====================================================================
-- A8. DML & transactions
-- Run on a freshly loaded schema.sql (these statements change data).
-- =====================================================================

-- A8(a) Before: state of loan L02 and its book B03.
SELECT l.loan_id, l.book_id, l.due_date, l.return_date, l.fine,
       b.copies, b.available
FROM   loans AS l
JOIN   books AS b ON b.book_id = l.book_id
WHERE  l.loan_id = 'L02';

-- A8(a) Work out the fine: Anitha is a Student (Rs.5 per day late).
SELECT l.loan_id, m.name, m.member_type, l.due_date,
       '2026-12-15' AS return_date,
       CAST(julianday('2026-12-15') - julianday(l.due_date) AS INTEGER) AS days_late,
       CAST(julianday('2026-12-15') - julianday(l.due_date) AS INTEGER) * 5 AS fine
FROM   loans   AS l
JOIN   members AS m ON m.member_id = l.member_id
WHERE  l.loan_id = 'L02';

-- A8(a) Transaction 1: Anitha returns L02 on 2026-12-15 -> COMMIT.
BEGIN TRANSACTION;

-- Fine = 11 days late x Rs.5 (Student) = 55
UPDATE loans
SET    return_date = '2026-12-15',
       fine        = 55
WHERE  loan_id = 'L02'
  AND  return_date IS NULL;

UPDATE books
SET    available = available + 1
WHERE  book_id = 'B03';

COMMIT;

-- A8(a) After COMMIT: L02 is returned with fine 55; B03 available 1 -> 2.
SELECT l.loan_id, l.book_id, l.due_date, l.return_date, l.fine,
       b.copies, b.available
FROM   loans AS l
JOIN   books AS b ON b.book_id = l.book_id
WHERE  l.loan_id = 'L02';

-- A8(b) Before transaction 2: state of loan L03 and its book B06.
SELECT l.loan_id, l.book_id, l.return_date, l.fine, b.available
FROM   loans AS l
JOIN   books AS b ON b.book_id = l.book_id
WHERE  l.loan_id = 'L03';

-- A8(b) Transaction 2: same kind of change for L03, then ROLLBACK.
BEGIN TRANSACTION;

UPDATE loans
SET    return_date = '2026-12-15',
       fine        = 0
WHERE  loan_id = 'L03'
  AND  return_date IS NULL;

UPDATE books
SET    available = available + 1
WHERE  book_id = 'B06';

-- A8(b) Inside transaction 2 (not yet committed): changes are visible here.
SELECT l.loan_id, l.book_id, l.return_date, l.fine, b.available
FROM   loans AS l
JOIN   books AS b ON b.book_id = l.book_id
WHERE  l.loan_id = 'L03';

ROLLBACK;

-- A8(b) After ROLLBACK: proof nothing changed (same as "before").
SELECT l.loan_id, l.book_id, l.return_date, l.fine, b.available
FROM   loans AS l
JOIN   books AS b ON b.book_id = l.book_id
WHERE  l.loan_id = 'L03';

-- =====================================================================
-- A9. Indexes
-- =====================================================================

-- A9(a) Plan BEFORE the index.
EXPLAIN QUERY PLAN
SELECT * FROM loans WHERE member_id = 'M101';

-- A9(b) Create an index on the column used in the WHERE clause.
CREATE INDEX IF NOT EXISTS idx_loans_member_id ON loans (member_id);

-- A9(c) Plan AFTER the index.
EXPLAIN QUERY PLAN
SELECT * FROM loans WHERE member_id = 'M101';
