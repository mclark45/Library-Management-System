from database import Base
from sqlalchemy import String, Date, Table, Column, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import date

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