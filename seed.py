from sqlalchemy.orm import Session
from datetime import date, timedelta
from database import engine
from models import (Book, Author, Member, Borrowing)
from crud import (add_book, add_author, add_member)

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