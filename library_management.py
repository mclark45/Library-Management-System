from database import engine, Base
from seed import seed_database
import models
from crud import (add_book, add_member, search_books, list_books, find_books_by_author, checkout_book, return_book, current_borrowings, overdue_books)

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


if __name__ == "__main__":
    Base.metadata.create_all(engine)
    print("\nTables created successfully!")
    seed_database()
    menu()
