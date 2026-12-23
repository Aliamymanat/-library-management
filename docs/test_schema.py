"""آزمون محدودیت‌های واقعی SQLite با داده‌های نمونه در حافظه."""
import sqlite3
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent


class SchemaTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        for name in ("schema.sql", "sample-data.sql"):
            self.db.executescript((HERE / name).read_text(encoding="utf-8-sig"))

    def scalar(self, sql, args=()):
        return self.db.execute(sql, args).fetchone()[0]

    def loan(self, student=1, copy=3, start="2026-12-20",
             due="2026-12-25", returned=None):
        self.db.execute(
            "INSERT INTO Loan(student_id,copy_id,loan_date,due_date,return_date) VALUES(?,?,?,?,?)",
            (student, copy, start, due, returned))

    def free(self, book):
        return self.scalar("""
            SELECT count(*) FROM BookCopy c JOIN Book b ON b.book_id=c.book_id
            WHERE b.book_id=? AND b.is_active=1 AND c.is_active=1
            AND NOT EXISTS (SELECT 1 FROM Loan l WHERE l.copy_id=c.copy_id
                            AND l.return_date IS NULL)
        """, (book,))

    def test_initial_inventory_and_foreign_keys(self):
        self.assertEqual(self.scalar("PRAGMA foreign_keys"), 1)
        self.assertEqual(self.db.execute("PRAGMA foreign_key_check").fetchall(), [])
        self.assertEqual((self.free(1), self.free(2)), (0, 1))

    def test_required_book_fields_and_unique_isbn(self):
        for values in ((None, "t", "a"), ("x", "", "a"), ("x", "t", " "),
                       ("9780000000019", "t", "a")):
            with self.subTest(values=values), self.assertRaises(sqlite3.IntegrityError):
                self.db.execute("INSERT INTO Book(isbn,title,author) VALUES(?,?,?)", values)

    def test_foreign_keys(self):
        for student, copy in ((999, 3), (1, 999)):
            with self.subTest(student=student, copy=copy), self.assertRaises(sqlite3.IntegrityError):
                self.loan(student=student, copy=copy)

    def test_unique_student_number(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute("INSERT INTO Student(student_no,full_name) VALUES('40110001','name')")
        self.assertEqual(self.scalar("SELECT count(*) FROM Student WHERE full_name=(SELECT full_name FROM Student WHERE student_id=1)"), 2)

    def test_copy_numbers(self):
        for number in (0, -1, 1.5, 1, "abc"):
            with self.subTest(number=number), self.assertRaises(sqlite3.IntegrityError):
                self.db.execute("INSERT INTO BookCopy(book_id,copy_no) VALUES(1,?)", (number,))

    def test_duplicate_open_loan(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.loan(copy=1)

    def test_return_and_reborrow_preserves_history(self):
        self.db.execute("UPDATE Loan SET return_date='2026-12-21' WHERE loan_id=1 AND return_date IS NULL")
        self.assertEqual(self.free(1), 1)
        self.loan(copy=1, start="2026-12-22")
        self.assertGreaterEqual(
            self.scalar("SELECT loan_date FROM Loan WHERE copy_id=1 AND return_date IS NULL"),
            self.scalar("SELECT return_date FROM Loan WHERE loan_id=1"),
        )
        self.assertEqual(self.free(1), 0)
        self.assertEqual(self.scalar("SELECT count(*) FROM Loan WHERE copy_id=1"), 2)
        self.assertEqual(self.scalar("SELECT return_date FROM Loan WHERE loan_id=1"), "2026-12-21")

    def test_distinct_copies(self):
        self.db.execute("UPDATE Loan SET return_date='2026-12-21' WHERE loan_id IN (1,3)")
        self.loan(copy=1, start="2026-12-22")
        self.loan(copy=2, start="2026-12-22")
        for previous_id, copy_id in ((1, 1), (3, 2)):
            with self.subTest(copy=copy_id):
                self.assertGreaterEqual(
                    self.scalar("SELECT loan_date FROM Loan WHERE copy_id=? AND return_date IS NULL", (copy_id,)),
                    self.scalar("SELECT return_date FROM Loan WHERE loan_id=?", (previous_id,)),
                )
        self.assertEqual(self.free(1), 0)
        self.assertEqual(self.scalar("SELECT count(*) FROM Loan WHERE copy_id IN (1,2) AND return_date IS NULL"), 2)

    def test_invalid_calendar_dates(self):
        for start, due, returned in (
            ("2026-02-30", "2026-03-05", None),
            ("2026-02-01", "2026-02-30", None),
            ("2026-02-01", "2026-03-05", "2026-02-30"),
            ("2025-02-29", "2025-03-05", None),
            ("2026-2-01", "2026-03-05", None),
            ("2026-12-20", "2026-12-19", None),
            ("2026-12-20", "2026-12-25", "2026-12-19"),
        ):
            with self.subTest(start=start, due=due, returned=returned), self.assertRaises(sqlite3.IntegrityError):
                self.loan(start=start, due=due, returned=returned)

    def test_valid_leap_day_and_equal_dates(self):
        self.loan(start="2024-02-29", due="2024-02-29", returned="2024-02-29")
        self.assertEqual(self.scalar("SELECT count(*) FROM Loan WHERE loan_date='2024-02-29'"), 1)

    def test_overdue_boundary_and_book_trace(self):
        rows = self.db.execute("""
            SELECT l.loan_id,b.book_id FROM Loan l
            JOIN BookCopy c ON c.copy_id=l.copy_id JOIN Book b ON b.book_id=c.book_id
            WHERE l.return_date IS NULL AND l.due_date < ?
            ORDER BY l.loan_id
        """, ("2026-12-15",)).fetchall()
        self.assertEqual(rows, [])
        rows = self.db.execute("""
            SELECT l.loan_id,b.book_id FROM Loan l
            JOIN BookCopy c ON c.copy_id=l.copy_id JOIN Book b ON b.book_id=c.book_id
            WHERE l.return_date IS NULL AND l.due_date < ?
            ORDER BY l.loan_id
        """, ("2026-12-20",)).fetchall()
        self.assertEqual(rows, [(1, 1)])

    def test_inactive_inventory_excluded(self):
        self.db.execute("UPDATE BookCopy SET is_active=0 WHERE copy_id=3")
        self.assertEqual(self.free(2), 0)
        self.db.execute("UPDATE BookCopy SET is_active=1 WHERE copy_id=3")
        self.db.execute("UPDATE Book SET is_active=0 WHERE book_id=2")
        self.assertEqual(self.free(2), 0)


if __name__ == "__main__":
    print("SQLite", sqlite3.sqlite_version, flush=True)
    unittest.main(verbosity=2)
