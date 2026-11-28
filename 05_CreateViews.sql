-- Run this script while connected to LibraryManagementDB.
-- It creates the two views referenced by the Tkinter GUI.

CREATE OR ALTER VIEW dbo.vw_LoanDetails
AS
    SELECT
        L.LoanID,
        L.BookID,
        B.Title,
        L.MemberID,
        M.FullName AS MemberName,
        M.Email AS MemberEmail,
        L.LibrarianID,
        LB.FullName AS LibrarianName,
        L.BorrowDate,
        L.DueDate,
        L.ReturnDate,
        CASE
            WHEN L.ReturnDate IS NULL AND L.DueDate < CONVERT(date, GETUTCDATE()) THEN N'Overdue'
            WHEN L.ReturnDate IS NULL THEN N'Active'
            ELSE N'Returned'
        END AS LoanStatus,
        CASE
            WHEN L.ReturnDate IS NULL AND L.DueDate < CONVERT(date, GETUTCDATE())
                THEN DATEDIFF(day, L.DueDate, CONVERT(date, GETUTCDATE()))
            ELSE 0
        END AS DaysOverdue
    FROM dbo.Loans AS L
    INNER JOIN dbo.Books AS B ON B.BookID = L.BookID
    INNER JOIN dbo.Members AS M ON M.MemberID = L.MemberID
    INNER JOIN dbo.Librarians AS LB ON LB.LibrarianID = L.LibrarianID;
GO

CREATE OR ALTER VIEW dbo.vw_LoanSummary
AS
    SELECT
        COUNT_BIG(*) AS TotalLoans,
        COALESCE(SUM(CASE WHEN ReturnDate IS NULL THEN 1 ELSE 0 END), 0) AS ActiveLoans,
        COALESCE(SUM(CASE WHEN ReturnDate IS NOT NULL THEN 1 ELSE 0 END), 0) AS ReturnedLoans,
        COALESCE(SUM(CASE WHEN ReturnDate IS NULL AND DueDate < CONVERT(date, GETUTCDATE()) THEN 1 ELSE 0 END), 0) AS OverdueLoans
    FROM dbo.Loans;
GO

PRINT 'GUI loan views created successfully.';
GO
