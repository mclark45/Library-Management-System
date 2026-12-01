from sqlalchemy import create_engine, String, Date, Table, Column, ForeignKey
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, Session, relationship
from datetime import date, timedelta

engine = create_engine(
    "sqlite:///library_management.db",
    echo=False
)

class Base(DeclarativeBase):
    pass

book_authors = Table(
    "book_authors",
    Base.metadata,
    Column("book_id", ForeignKey("books.id"), primary_key=True),
    Column("author_id", ForeignKey("authors.id"), primary_key=True)
)

class Book(Base):
    __tablename__ = "books"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(100), nullable=False)
    isbn: Mapped[str] = mapped_column(String(20), unique=True, nullable=False)
    year_published: Mapped[int] = mapped_column(nullable=False)
    available_copies: Mapped[int] = mapped_column(nullable=False)
    authors: Mapped[list["Author"]] = relationship(secondary=book_authors, back_populates="books")
    borrowings: Mapped[list["Borrowing"]] = relationship(back_populates="book")

    def __repr__(self):
        return f"Book(id={self.id}, title={self.title}, isbn={self.isbn})"

class Author(Base):
    __tablename__ = "authors"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    bio: Mapped[str | None] = mapped_column(String(500), nullable=True)
    books: Mapped[list["Book"]] = relationship(secondary=book_authors, back_populates="authors")

    def __repr__(self):
        return f"Author(id={self.id}, name={self.name})"

class Member(Base):
    __tablename__ = "members"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str] = mapped_column(String(150), unique=True, nullable=False)
    membership_date: Mapped[date] = mapped_column(Date, nullable=False)
    borrowings: Mapped[list["Borrowing"]] = relationship(back_populates="member")

    def __repr__(self):
        return f"Member(id={self.id}, name={self.name}, email={self.email})"

class Borrowing(Base):
    __tablename__ = "borrowings"

    id: Mapped[int] = mapped_column(primary_key=True)
    book_id: Mapped[int] = mapped_column(ForeignKey("books.id"), nullable=False)
    member_id: Mapped[int] = mapped_column(ForeignKey("members.id"), nullable=False)
    checkout_date: Mapped[date] = mapped_column(Date, nullable=False)
    return_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    book: Mapped["Book"] = relationship(back_populates="borrowings")
    member: Mapped["Member"] = relationship(back_populates="borrowings")

    def __repr__(self):
        return f"Borrowing(id={self.id}, book_id={self.book_id}, member_id={self.member_id})"

Base.metadata.create_all(engine)

print("\nTables created successfully!")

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

def menu():
    """
    Display the library management menu and handle
    user interactions until the user chooses to exit.

    Options include adding books and members,
    searching books, checking out and returning books,
    viewing borrowings, and listing overdue books.

    Returns:
        None
    """
    while True:

        print("\n📚 Library Management System")
        print("1. Add a book")
        print("2. Add a member")
        print("3. Search books")
        print("4. Check out a book")
        print("5. Return a book")
        print("6. View member's borrowings")
        print("7. View overdue books")
        print("8. Exit")

        choice = input("\nChoose an option: ")

        if choice == "1":

            title = input("Title: ")
            isbn = input("ISBN: ")
            year = int(input("Year Published: "))
            copies = int(input("Available Copies: "))

            add_book(
                title,
                isbn,
                year,
                copies
            )

        elif choice == "2":

            name = input("Member Name: ")
            email = input("Email: ")

            add_member(
                name,
                email
            )

        elif choice == "3":

            while True:

                print("\n📚 Search Books")
                print("1. List all books")
                print("2. Search books by title")
                print("3. Find books by author")
                print("4. Back")

                search_choice = input(
                    "Choose an option: "
                )

                if search_choice == "1":

                    list_books()

                elif search_choice == "2":

                    title = input(
                        "Enter title: "
                    )

                    search_books(title)

                elif search_choice == "3":

                    author_name = input(
                        "Enter author name: "
                    )

                    find_books_by_author(
                        author_name
                    )

                elif search_choice == "4":

                    break

                else:

                    print("Invalid option.")

        elif choice == "4":

            book_id = int(
                input("Book ID: ")
            )

            member_id = int(
                input("Member ID: ")
            )

            checkout_book(
                book_id,
                member_id
            )

        elif choice == "5":

            borrowing_id = int(
                input("Borrowing ID: ")
            )

            return_book(
                borrowing_id
            )

        elif choice == "6":

            member_id = int(
                input("Member ID: ")
            )

            current_borrowings(
                member_id
            )

        elif choice == "7":

            overdue_books()

        elif choice == "8":

            print("Goodbye!")
            break

        else:

            print("Invalid option.")

def seed_database():
    """
    Populate the database with sample data for testing.

    Creates:
        - 3 authors
        - 5 books
        - 4 members
        - 6 borrowing records

    Returns:
        None
    """

    with Session(engine) as session:

        if session.query(Book).first():
            print("Database already seeded.")
            return

    # Authors
    add_author(
        "George Orwell",
        "English novelist and essayist."
    )

    add_author(
        "J.K. Rowling",
        "British author."
    )

    add_author(
        "Mark Lutz",
        "Python author and educator."
    )

    # Books
    add_book(
        "1984",
        "9780451524935",
        1949,
        4
    )

    add_book(
        "Animal Farm",
        "9780451526342",
        1945,
        3
    )

    add_book(
        "Harry Potter",
        "9780747532743",
        1997,
        2
    )

    add_book(
        "Learning Python",
        "9781449355739",
        2013,
        5
    )

    add_book(
        "Programming Python",
        "9780596158101",
        2010,
        2
    )

    # Members
    add_member(
        "John Smith",
        "john@example.com"
    )

    add_member(
        "Jane Doe",
        "jane@example.com"
    )

    add_member(
        "Michael Brown",
        "michael@example.com"
    )

    add_member(
        "Sarah Johnson",
        "sarah@example.com"
    )

    with Session(engine) as session:

        # Link authors to books
        author1 = (
            session.query(Author)
            .filter_by(name="George Orwell")
            .first()
        )

        author2 = (
            session.query(Author)
            .filter_by(name="J.K. Rowling")
            .first()
        )

        author3 = (
            session.query(Author)
            .filter_by(name="Mark Lutz")
            .first()
        )

        book1 = (
            session.query(Book)
            .filter_by(title="1984")
            .first()
        )

        book2 = (
            session.query(Book)
            .filter_by(title="Animal Farm")
            .first()
        )

        book3 = (
            session.query(Book)
            .filter_by(title="Harry Potter")
            .first()
        )

        book4 = (
            session.query(Book)
            .filter_by(title="Learning Python")
            .first()
        )

        book5 = (
            session.query(Book)
            .filter_by(title="Programming Python")
            .first()
        )

        book1.authors.append(author1)
        book2.authors.append(author1)
        book3.authors.append(author2)
        book4.authors.append(author3)
        book5.authors.append(author3)

        session.commit()

        member1 = session.query(Member).filter_by(
            email="john@example.com"
        ).first()

        member2 = session.query(Member).filter_by(
            email="jane@example.com"
        ).first()

        member3 = session.query(Member).filter_by(
            email="michael@example.com"
        ).first()

        member4 = session.query(Member).filter_by(
            email="sarah@example.com"
        ).first()

        borrowings = [
            Borrowing(
                book=book1,
                member=member1,
                checkout_date=date.today() - timedelta(days=5),
                return_date=None
            ),
            Borrowing(
                book=book2,
                member=member1,
                checkout_date=date.today() - timedelta(days=20),
                return_date=None
            ),
            Borrowing(
                book=book3,
                member=member2,
                checkout_date=date.today() - timedelta(days=10),
                return_date=date.today() - timedelta(days=2)
            ),
            Borrowing(
                book=book4,
                member=member3,
                checkout_date=date.today() - timedelta(days=15),
                return_date=None
            ),
            Borrowing(
                book=book5,
                member=member4,
                checkout_date=date.today() - timedelta(days=7),
                return_date=date.today() - timedelta(days=1)
            ),
            Borrowing(
                book=book1,
                member=member2,
                checkout_date=date.today() - timedelta(days=25),
                return_date=None
            )
        ]

        session.add_all(borrowings)
        session.commit()

        print("Database seeded successfully.")

if __name__ == "__main__":
    seed_database()
    menu()