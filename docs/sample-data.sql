INSERT INTO Book(book_id, isbn, title, author) VALUES
 (1, '9780000000019', 'مهندسی نرم‌افزار', 'نویسنده الف'),
 (2, '9780000000026', 'مهندسی نرم‌افزار', 'نویسنده ب');
INSERT INTO BookCopy(copy_id, book_id, copy_no) VALUES (1,1,1), (2,1,2), (3,2,1);
INSERT INTO Student VALUES (1,'40110001','علی رضایی'), (2,'40110002','علی رضایی');
INSERT INTO Loan VALUES
 (1, 1, 1, '2026-12-01', '2026-12-15', NULL),
 (2, 2, 3, '2026-12-05', '2026-12-19', '2026-12-18'),
 (3, 2, 2, '2026-12-20', '2027-01-03', NULL);
