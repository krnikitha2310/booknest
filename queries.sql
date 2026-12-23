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
