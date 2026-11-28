USE LibraryManagementDB;
GO

/*
    Library Management System - Query Collection
    Run this script in SQL Server Management Studio or another client that
    recognizes GO as a batch separator.
*/

-- 1. Basic SELECT queries
SELECT * FROM Books;
GO

SELECT Title FROM Books;
GO

SELECT Title, AvailableCopies FROM Books;
GO

SELECT * FROM Members;
GO

SELECT FULLName, Email FROM Members;
GO

SELECT * FROM Authors;
GO

SELECT AuthorName FROM Authors;
GO

SELECT * FROM Categories;
GO

SELECT CategoryName FROM Categories;
GO

-- 2. Filtering with WHERE
SELECT * FROM Books WHERE AvailableCopies > 5;
GO

SELECT * FROM Books WHERE Title = '1984';
GO

SELECT * FROM Books
WHERE AvailableCopies > 5 AND PublishYear > 1950;
GO

SELECT * FROM Books
WHERE AvailableCopies > 7 OR PublishYear < 1950;
GO

SELECT * FROM Books
WHERE PublishYear BETWEEN 1900 AND 2000;
GO

SELECT * FROM Books
WHERE CategoryID IN (1, 3);
GO

SELECT * FROM Books WHERE Title LIKE 'H%';
GO

SELECT * FROM Books WHERE Title LIKE '%the%';
GO

-- 3. Sorting and limiting results
SELECT * FROM Books ORDER BY PublishYear ASC;
GO

SELECT * FROM Books ORDER BY PublishYear DESC;
GO

SELECT TOP 3 * FROM Books ORDER BY PublishYear DESC;
GO

-- 4. Aggregate functions
SELECT COUNT(*) AS TotalBooks FROM Books;
GO

SELECT SUM(AvailableCopies) AS TotalCopiesInLibrary FROM Books;
GO

SELECT AVG(AvailableCopies) AS AverageCopies FROM Books;
GO

SELECT MIN(AvailableCopies) AS MinimumCopies FROM Books;
GO

SELECT MAX(AvailableCopies) AS MaximumCopies FROM Books;
GO

-- 5. GROUP BY and HAVING
SELECT CategoryID, COUNT(*) AS BooksCount
FROM Books
GROUP BY CategoryID;
GO

SELECT CategoryID, SUM(AvailableCopies) AS TotalAvailableCopies
FROM Books
GROUP BY CategoryID;
GO

SELECT CategoryID, COUNT(*) AS BooksCount
FROM Books
GROUP BY CategoryID
HAVING COUNT(*) > 1;
GO

-- 6. INNER JOIN queries
SELECT Books.Title, Authors.AuthorName
FROM Books
INNER JOIN Authors ON Books.AuthorID = Authors.AuthorID;
GO

SELECT Books.Title, Categories.CategoryName
FROM Books
INNER JOIN Categories ON Books.CategoryID = Categories.CategoryID;
GO

SELECT Books.Title, Authors.AuthorName, Categories.CategoryName
FROM Books
INNER JOIN Authors ON Books.AuthorID = Authors.AuthorID
INNER JOIN Categories ON Books.CategoryID = Categories.CategoryID;
GO

-- 7. LEFT JOIN, RIGHT JOIN, and loan status
SELECT Members.FULLName, Loans.LoanID, Loans.BorrowDate, Loans.ReturnDate
FROM Members
LEFT JOIN Loans ON Members.MemberID = Loans.MemberID;
GO

SELECT Members.FULLName, Loans.LoanID, Loans.BorrowDate, Loans.ReturnDate
FROM Members
RIGHT JOIN Loans ON Members.MemberID = Loans.MemberID;
GO

SELECT Members.FULLName, Loans.LoanID, Loans.BorrowDate
FROM Members
INNER JOIN Loans ON Members.MemberID = Loans.MemberID
WHERE Loans.ReturnDate IS NULL;
GO

SELECT Members.FULLName, Loans.LoanID, Loans.BorrowDate, Loans.ReturnDate
FROM Members
INNER JOIN Loans ON Members.MemberID = Loans.MemberID
WHERE Loans.ReturnDate IS NOT NULL;
GO

-- 8. DISTINCT results
SELECT DISTINCT CategoryID FROM Books;
GO

SELECT DISTINCT CategoryID, PublishYear FROM Books;
GO

-- 9. Aliases and string functions
SELECT B.Title, A.AuthorName
FROM Books AS B
INNER JOIN Authors AS A ON B.AuthorID = A.AuthorID;
GO

SELECT B.Title AS BookName, A.AuthorName AS Writer
FROM Books AS B
INNER JOIN Authors AS A ON B.AuthorID = A.AuthorID;
GO

SELECT CONCAT(B.Title, ' - ', A.AuthorName) AS BookDetails
FROM Books AS B
INNER JOIN Authors AS A ON B.AuthorID = A.AuthorID;
GO

SELECT UPPER(AuthorName) AS UpperName, LOWER(AuthorName) AS LowerName
FROM Authors;
GO

SELECT AuthorName, LEN(AuthorName) AS NameLength
FROM Authors;
GO

-- 10. Date and time functions
SELECT GETDATE() AS CurrentDateTime;
GO

SELECT YEAR(GETDATE()) AS CurrentYear,
       MONTH(GETDATE()) AS CurrentMonth,
       DAY(GETDATE()) AS CurrentDay;
GO

SELECT GETDATE() AS CurrentDate,
       DATEADD(DAY, 7, GETDATE()) AS DateAfter7Days;
GO

SELECT GETDATE() AS CurrentDate,
       DATEADD(DAY, -7, GETDATE()) AS DateBefore7Days;
GO

SELECT LoanID, BorrowDate, ReturnDate,
       DATEDIFF(DAY, BorrowDate, ReturnDate) AS DaysBorrowed
FROM Loans
WHERE ReturnDate IS NOT NULL;
GO

SELECT GETDATE() AS FullDateTime,
       CAST(GETDATE() AS DATE) AS DateOnly;
GO

SELECT GETDATE() AS OriginalDate,
       CONVERT(VARCHAR(10), GETDATE(), 103) AS FormattedDate;
GO

-- 11. CASE expressions
SELECT Title, AvailableCopies,
       CASE
           WHEN AvailableCopies = 0 THEN 'Out of Stock'
           WHEN AvailableCopies <= 5 THEN 'Low Stock'
           ELSE 'Available'
       END AS StockStatus
FROM Books;
GO

SELECT Title, AvailableCopies,
       CASE
           WHEN AvailableCopies = 0 THEN 'Out of Stock'
           WHEN AvailableCopies <= 5 THEN 'Low Stock'
           ELSE 'Available'
       END AS StockStatus
FROM Books
ORDER BY CASE
             WHEN AvailableCopies = 0 THEN 1
             WHEN AvailableCopies <= 5 THEN 2
             ELSE 3
         END;
GO

-- 12. Subqueries and EXISTS
SELECT Title, AvailableCopies
FROM Books
WHERE AvailableCopies > (
    SELECT AVG(AvailableCopies)
    FROM Books
);
GO

SELECT Title, CategoryID
FROM Books
WHERE CategoryID IN (
    SELECT CategoryID
    FROM Categories
    WHERE CategoryName IN ('Fantasy', 'Science Fiction')
);
GO

SELECT M.FULLName
FROM Members AS M
WHERE EXISTS (
    SELECT 1
    FROM Loans AS L
    WHERE L.MemberID = M.MemberID
);
GO

SELECT M.FULLName
FROM Members AS M
WHERE NOT EXISTS (
    SELECT 1
    FROM Loans AS L
    WHERE L.MemberID = M.MemberID
);
GO

-- 13. Set operators
SELECT AuthorName AS PersonName FROM Authors
UNION
SELECT FULLName FROM Members;
GO

SELECT AuthorName AS PersonName FROM Authors
UNION ALL
SELECT FULLName FROM Members;
GO

SELECT AuthorName AS PersonName FROM Authors
INTERSECT
SELECT FULLName FROM Members;
GO

SELECT AuthorName AS PersonName FROM Authors
EXCEPT
SELECT FULLName FROM Members;
GO

-- 14. Correlated subquery
SELECT B.Title,
       (SELECT COUNT(*)
        FROM Loans AS L
        WHERE L.BookID = B.BookID) AS TotalLoans
FROM Books AS B;
GO

-- 15. Additional subqueries
SELECT Title, AvailableCopies
FROM Books
WHERE AvailableCopies < (
    SELECT AVG(AvailableCopies)
    FROM Books
);
GO

SELECT Title, AvailableCopies
FROM Books
WHERE CategoryID = (
    SELECT CategoryID
    FROM Categories
    WHERE CategoryName = 'Fantasy'
);
GO

-- 16. Category and member loan summaries
SELECT C.CategoryName, COUNT(B.BookID) AS TotalBooks
FROM Categories AS C
LEFT JOIN Books AS B ON C.CategoryID = B.CategoryID
GROUP BY C.CategoryID, C.CategoryName
ORDER BY TotalBooks DESC;
GO

SELECT M.FULLName, COUNT(L.LoanID) AS TotalLoans
FROM Members AS M
LEFT JOIN Loans AS L ON M.MemberID = L.MemberID
GROUP BY M.MemberID, M.FULLName
ORDER BY TotalLoans DESC;
GO

SELECT M.FULLName, COUNT(L.LoanID) AS TotalLoans
FROM Members AS M
INNER JOIN Loans AS L ON M.MemberID = L.MemberID
GROUP BY M.MemberID, M.FULLName
HAVING COUNT(L.LoanID) > 1
ORDER BY TotalLoans DESC;
GO

-- 17. Common table expressions (each CTE is its own batch)
;WITH BookLoans AS (
    SELECT B.BookID, B.Title, COUNT(L.LoanID) AS TotalLoans
    FROM Books AS B
    LEFT JOIN Loans AS L ON B.BookID = L.BookID
    GROUP BY B.BookID, B.Title
)
SELECT *
FROM BookLoans
WHERE TotalLoans > 1;
GO

;WITH BookLoans AS (
    SELECT B.BookID, B.Title, COUNT(L.LoanID) AS TotalLoans
    FROM Books AS B
    LEFT JOIN Loans AS L ON B.BookID = L.BookID
    GROUP BY B.BookID, B.Title
)
SELECT Title, TotalLoans,
       RANK() OVER (ORDER BY TotalLoans DESC) AS BookRank
FROM BookLoans;
GO

;WITH BookLoans AS (
    SELECT B.BookID, B.Title, COUNT(L.LoanID) AS TotalLoans
    FROM Books AS B
    LEFT JOIN Loans AS L ON B.BookID = L.BookID
    GROUP BY B.BookID, B.Title
)
SELECT Title, TotalLoans,
       ROW_NUMBER() OVER (ORDER BY TotalLoans DESC, Title ASC) AS RowNum
FROM BookLoans;
GO

;WITH BookLoans AS (
    SELECT B.BookID, B.Title, COUNT(L.LoanID) AS TotalLoans
    FROM Books AS B
    LEFT JOIN Loans AS L ON B.BookID = L.BookID
    GROUP BY B.BookID, B.Title
)
SELECT Title, TotalLoans,
       DENSE_RANK() OVER (ORDER BY TotalLoans DESC) AS DenseRank
FROM BookLoans;
GO
