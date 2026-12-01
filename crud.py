from sqlalchemy.orm import Session
from datetime import date, timedelta
from sqlalchemy.orm import Session
from database import engine
from models import (Book, Author, Member, Borrowing)

def exists(session, model, field_name, value):
    """
    Check whether a record exists in a table.

    Args:
        session: Active SQLAlchemy session.
        model: SQLAlchemy model class.
        field_name: Column name to search by.
        value: Value to search for.

    Returns:
        The matching object if found, otherwise None.
    """
    return (session.query(model).filter_by(**{field_name: value}).first())

def add_book(title, isbn, year_published, available_copies):
        """
        Add a new book to the database.

        Args:
            title: Title of the book.
            isbn: Unique ISBN of the book.
            year_published: Year the book was published.
            available_copies: Number of copies available to borrow.

        Returns:
            None
        """
        with Session(engine) as session:

            existing = exists(session, Book, "isbn", isbn)

            if existing:
                print(f"Book already exists: {title}")
                return

            book = Book(
                title=title,
                isbn=isbn,
                year_published=year_published,
                available_copies=available_copies
            )

            session.add(book)
            session.commit()

            print(f"Added book: {title}")

def add_author(name, bio):
    with Session(engine) as session:

        author = Author(
            name=name,
            bio=bio
        )

        session.add(author)
        session.commit()

        print(f"Added author: {name}")

def add_member(name, email):
    """
    Add a new member to the database.

    Args:
        name: Member's name.
        email: Unique email address.

    Returns:
        None
    """
    with Session(engine) as session:
        existing = exists(session, Member, "email", email)

        if existing:
            print(f"Member already exists: {email}")
            return

        member = Member(
            name=name,
            email=email,
            membership_date=date.today()
        )

        session.add(member)
        session.commit()

        print(f"Added member: {name}")

def checkout_book(book_id, member_id):
    """
    Check out a book to a member.

    Args:
        book_id: ID of the book being borrowed.
        member_id: ID of the member borrowing the book.

    Returns:
        None
    """
    with Session(engine) as session:

        book = session.get(Book, book_id)

        if not book:
            print("Book not found.")
            return

        member = session.get(Member, member_id)

        if not member:
            print("Member not found.")
            return

        if book.available_copies <= 0:
            print("No copies available.")
            return

        borrowing = Borrowing(
            book_id=book_id,
            member_id=member_id,
            checkout_date=date.today(),
            return_date=None
        )

        book.available_copies -= 1

        session.add(borrowing)
        session.commit()

        print(f"{member.name} checked out {book.title}.")

def list_books():
    """
    List all books in the library.
    """

    with Session(engine) as session:

        books = session.query(Book).all()

        if not books:
            print("No books found.")
            return

        for book in books:
            print(book)

def search_books(title):
    """
    Search for books containing a title.
    """

    with Session(engine) as session:
        books = (session.query(Book).filter(Book.title.ilike(f"%{title}%")).all())

        if not books:
            print("No books found.")
            return

        for book in books:
            print(book)

def find_books_by_author(author_name):
    """
    Find all books written by an author.
    """

    with Session(engine) as session:
        author = (session.query(Author).filter_by(name=author_name).first())

        if not author:
            print("Author not found.")
            return

        print(f"\nBooks by {author.name}:")

        for book in author.books:
            print(book.title)

def current_borrowings(member_id):
    """
    List a member's active borrowings.
    """

    with Session(engine) as session:

        borrowings = (session.query(Borrowing).filter(Borrowing.member_id == member_id, Borrowing.return_date.is_(None)).all())

        if not borrowings:
            print("No active borrowings.")
            return

        for borrowing in borrowings:
            print(
                f"{borrowing.book.title} "
                f"(Checked out: {borrowing.checkout_date})"
            )


def overdue_books():
    """
    List books overdue by more than 14 days.
    """

    with Session(engine) as session:

        cutoff = date.today() - timedelta(days=14)

        borrowings = (session.query(Borrowing).filter(Borrowing.return_date.is_(None), Borrowing.checkout_date < cutoff).all())

        if not borrowings:
            print("No overdue books.")
            return

        for borrowing in borrowings:
            print(
                f"{borrowing.book.title} - "
                f"{borrowing.member.name}"
            )

def return_book(borrowing_id):
    """
    Return a checked-out book.

    Args:
        borrowing_id: ID of the borrowing record.

    Returns:
        None
    """

    with Session(engine) as session:

        borrowing = session.get(Borrowing, borrowing_id)

        if not borrowing:
            print("Borrowing record not found.")
            return

        if borrowing.return_date:
            print("Book already returned.")
            return

        borrowing.return_date = date.today()

        borrowing.book.available_copies += 1

        session.commit()

        print(
            f"{borrowing.book.title} returned successfully."
        )

def update_member_email(member_id, new_email):
    """
    Update a member's email address.

    Args:
        member_id: ID of the member.
        new_email: New email address.

    Returns:
        None
    """

    with Session(engine) as session:

        member = session.get(Member, member_id)

        if not member:
            print("Member not found.")
            return

        existing = exists(session, Member, "email", new_email)

        if existing:
            print("Email already in use.")
            return

        member.email = new_email

        session.commit()

        print(
            f"Updated email for {member.name}."
        )

def remove_book(book_id):
    """
    Remove a book if it has no active borrowings.

    Args:
        book_id: ID of the book.

    Returns:
        None
    """

    with Session(engine) as session:

        book = session.get(Book, book_id)

        if not book:
            print("Book not found.")
            return

        active_borrowing = (session.query(Borrowing).filter(Borrowing.book_id == book_id, Borrowing.return_date.is_(None)).first())

        if active_borrowing:
            print("Cannot remove book: currently borrowed.")
            return

        session.delete(book)
        session.commit()

        print(f"Removed book: {book.title}")

def remove_member(member_id):
    """
    Remove a member if they have no active borrowings.

    Args:
        member_id: ID of the member.

    Returns:
        None
    """

    with Session(engine) as session:

        member = session.get(Member, member_id)

        if not member:
            print("Member not found.")
            return

        active_borrowing = (session.query(Borrowing).filter(Borrowing.member_id == member_id, Borrowing.return_date.is_(None)).first())

        if active_borrowing:
            print(
                "Cannot remove member: active borrowings exist."
            )
            return

        session.delete(member)
        session.commit()

        print(f"Removed member: {member.name}")