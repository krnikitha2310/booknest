-- =====================================================================
-- BookNest Library System - schema.sql
-- Part A3: DDL + Appendix data (SQLite)
-- Run:  sqlite3 booknest.db < schema.sql
-- =====================================================================

PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS loans;
DROP TABLE IF EXISTS members;
DROP TABLE IF EXISTS books;

-- ---------------------------------------------------------------------
-- books
-- ---------------------------------------------------------------------
CREATE TABLE books (
    book_id     TEXT    PRIMARY KEY,
    isbn        TEXT    NOT NULL UNIQUE,
    title       TEXT    NOT NULL,
    author      TEXT    NOT NULL,
    genre       TEXT    NOT NULL,
    price       INTEGER NOT NULL CHECK (price > 0),
    copies      INTEGER NOT NULL CHECK (copies >= 0),
    available   INTEGER NOT NULL,
    CHECK (available BETWEEN 0 AND copies)
);

-- ---------------------------------------------------------------------
-- members
-- ---------------------------------------------------------------------
CREATE TABLE members (
    member_id    TEXT PRIMARY KEY,
    name         TEXT NOT NULL,
    email        TEXT NOT NULL UNIQUE,
    member_type  TEXT NOT NULL CHECK (member_type IN ('Student', 'Staff')),
    city         TEXT NOT NULL,
    join_date    TEXT NOT NULL            -- ISO date 'YYYY-MM-DD'
);

-- ---------------------------------------------------------------------
-- loans
-- ---------------------------------------------------------------------
CREATE TABLE loans (
    loan_id      TEXT    PRIMARY KEY,
    book_id      TEXT    NOT NULL,
    member_id    TEXT    NOT NULL,
    loan_date    TEXT    NOT NULL,        -- ISO date 'YYYY-MM-DD'
    due_date     TEXT    NOT NULL,        -- ISO date 'YYYY-MM-DD'
    return_date  TEXT,                    -- NULL = not yet returned
    fine         INTEGER NOT NULL DEFAULT 0 CHECK (fine >= 0),
    FOREIGN KEY (book_id)   REFERENCES books (book_id),
    FOREIGN KEY (member_id) REFERENCES members (member_id)
);

-- =====================================================================
-- Appendix data
-- =====================================================================

INSERT INTO books (book_id, isbn, title, author, genre, price, copies, available) VALUES
    ('B01', 'ISBN-1001', 'Python Crash Path',    'R. Menon', 'Programming', 550, 2, 1),
    ('B02', 'ISBN-1002', 'Data Stories',         'A. Iyer',  'Data',        420, 1, 1),
    ('B03', 'ISBN-1003', 'The Silent River',     'K. Das',   'Fiction',     350, 3, 1),
    ('B04', 'ISBN-1004', 'Learning SQL Fast',    'R. Menon', 'Programming', 480, 2, 1),
    ('B05', 'ISBN-1005', 'Monsoon Letters',      'S. Rao',   'Fiction',     299, 1, 0),
    ('B06', 'ISBN-1006', 'Algorithms Made Easy', 'P. Nair',  'Programming', 650, 1, 0),
    ('B07', 'ISBN-1007', 'Never Odd or Even',    'T. Bose',  'Fiction',     380, 1, 1),
    ('B08', 'ISBN-1008', 'Cloud Basics',         'A. Iyer',  'Data',        520, 2, 2),
    ('B09', 'ISBN-1009', 'Python for Data',      'M. Khan',  'Data',        600, 1, 0),
    ('B10', 'ISBN-1010', 'Hill Station Tales',   'K. Das',   'Fiction',     310, 2, 2);

INSERT INTO members (member_id, name, email, member_type, city, join_date) VALUES
    ('M101', 'Anitha R',  'anitha@example.com',  'Student', 'Chennai',    '2025-06-10'),
    ('M102', 'Bharath K', 'bharath@example.com', 'Staff',   'Madurai',    '2024-11-02'),
    ('M103', 'Celina D',  'celina@example.com',  'Student', 'Chennai',    '2025-01-15'),
    ('M104', 'Dinesh M',  'dinesh@example.com',  'Student', 'Coimbatore', '2026-02-20'),
    ('M105', 'Eswari P',  'eswari@example.com',  'Staff',   'Trichy',     '2025-08-30'),
    ('M106', 'Faizal A',  'faizal@example.com',  'Student', 'Madurai',    '2026-07-01');

INSERT INTO loans (loan_id, book_id, member_id, loan_date, due_date, return_date, fine) VALUES
    ('L01', 'B01', 'M101', '2026-11-01', '2026-11-15', '2026-11-14', 0),
    ('L02', 'B03', 'M101', '2026-11-20', '2026-12-04', NULL,         0),
    ('L03', 'B06', 'M101', '2026-12-01', '2026-12-15', NULL,         0),
    ('L04', 'B02', 'M102', '2026-10-10', '2026-10-24', '2026-10-30', 12),
    ('L05', 'B04', 'M102', '2026-11-25', '2026-12-09', NULL,         0),
    ('L06', 'B09', 'M103', '2026-11-05', '2026-11-19', '2026-11-25', 30),
    ('L07', 'B05', 'M103', '2026-12-02', '2026-12-16', NULL,         0),
    ('L08', 'B07', 'M104', '2026-11-10', '2026-11-24', '2026-11-24', 0),
    ('L09', 'B08', 'M105', '2026-11-12', '2026-11-26', '2026-11-28', 4),
    ('L10', 'B01', 'M105', '2026-12-05', '2026-12-19', NULL,         0),
    ('L11', 'B03', 'M104', '2026-12-03', '2026-12-17', NULL,         0),
    ('L12', 'B09', 'M101', '2026-12-08', '2026-12-22', NULL,         0);
