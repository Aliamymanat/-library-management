-- سامانه امانت کتابخانه (گروه B) - جلسه ۵ - SQLite
PRAGMA foreign_keys = ON;

CREATE TABLE Book (
  book_id   INTEGER PRIMARY KEY,
  isbn      TEXT NOT NULL UNIQUE CHECK (length(trim(isbn)) > 0),
  title     TEXT NOT NULL CHECK (length(trim(title)) > 0),
  author    TEXT NOT NULL CHECK (length(trim(author)) > 0),
  is_active INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0, 1))
);

CREATE TABLE BookCopy (
  copy_id   INTEGER PRIMARY KEY,
  book_id   INTEGER NOT NULL REFERENCES Book(book_id),
  copy_no   INTEGER NOT NULL CHECK (typeof(copy_no) = 'integer' AND copy_no > 0),
  is_active INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0, 1)),
  UNIQUE (book_id, copy_no)
);

CREATE TABLE Student (
  student_id INTEGER PRIMARY KEY,
  student_no TEXT NOT NULL UNIQUE CHECK (length(trim(student_no)) > 0),
  full_name  TEXT NOT NULL CHECK (length(trim(full_name)) > 0)
);

CREATE TABLE Loan (
  loan_id     INTEGER PRIMARY KEY,
  student_id  INTEGER NOT NULL REFERENCES Student(student_id),
  copy_id     INTEGER NOT NULL REFERENCES BookCopy(copy_id),
  loan_date   TEXT NOT NULL CHECK (length(loan_date) = 10 AND date(loan_date, '+0 days') IS loan_date),
  due_date    TEXT NOT NULL CHECK (length(due_date) = 10 AND date(due_date, '+0 days') IS due_date),
  return_date TEXT CHECK (return_date IS NULL OR length(return_date) = 10 AND date(return_date, '+0 days') IS return_date),
  CHECK (due_date >= loan_date),
  CHECK (return_date IS NULL OR return_date >= loan_date)
);

-- هر نسخه حداکثر یک امانت باز دارد
CREATE UNIQUE INDEX one_open_loan_per_copy ON Loan(copy_id) WHERE return_date IS NULL;
