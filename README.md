Library Management System

Overview
A command-line Library Management System built with Python, SQLite, and SQLAlchemy 2.0. The application allows users to manage books, authors, members, and borrowing records through an interactive menu interface.

Features
Add books, authors, and members
Search books by title
Find books by author
Check out books
Return books
View active borrowings
View overdue books
Update member email addresses
Remove books and members with validation checks
Seed database with sample data

Project Structure

library-management-system/
│
├── database.py
├── models.py
├── crud.py
├── seed.py
├── cli.py
├── README.md
└── library_management.db

Entity Relationship Diagram (ERD)

## Authors

id
name
bio

 
many-to-many

 
Authors <----> Books

 
Books

---

id
title
isbn
year_published
available_copies

 
one-to-many

 
Books ----> Borrowings <---- Members

 
Borrowings

---

id
book_id
member_id
checkout_date
return_date

 
Members

---

id
name
email
membership_date
