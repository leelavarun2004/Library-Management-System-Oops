import json
from datetime import date, timedelta
from pathlib import Path

from book import Book
from member import Member
from loan import Loan


DATA_FILE = Path(__file__).with_name("data.json")


class LibraryManagementSystem:
    def __init__(self):
        self.books = []
        self.members = []
        self.loans = []
        self.load_data()

    def load_data(self):
        """Load books, members and loans from the local JSON file."""
        try:
            if DATA_FILE.exists():
                with DATA_FILE.open("r", encoding="utf-8") as file:
                    data = json.load(file)
                self.books = [Book.from_dict(item) for item in data.get("books", [])]
                self.members = [Member.from_dict(item) for item in data.get("members", [])]
                self.loans = [Loan.from_dict(item) for item in data.get("loans", [])]
        except (OSError, json.JSONDecodeError, KeyError, TypeError) as error:
            print(f"Error loading data: {error}")
            self.books, self.members, self.loans = [], [], []

    def save_data(self):
        """Save all current data to the local JSON file."""
        data = {
            "books": [book.to_dict() for book in self.books],
            "members": [member.to_dict() for member in self.members],
            "loans": [loan.to_dict() for loan in self.loans]
        }
        try:
            with DATA_FILE.open("w", encoding="utf-8") as file:
                json.dump(data, file, indent=4)
        except OSError as error:
            print(f"Error saving data: {error}")

    def list_books(self):
        if not self.books:
            print("No books available.")
            return
        for book in self.books:
            book.display()

    def search_books(self):
        keyword = input("Enter ISBN or keyword (title, author or genre): ").strip().lower()
        if not keyword:
            print("Search input cannot be empty.")
            return
        matches = [
            book for book in self.books
            if keyword == book.isbn.lower()
            or keyword in book.title.lower()
            or keyword in book.author.lower()
            or keyword in book.genre.lower()
        ]
        if matches:
            for book in matches:
                book.display()
        else:
            print("No matching books found.")

    def add_book(self):
        title = input("Enter book title: ").strip()
        author = input("Enter author: ").strip()
        genre = input("Enter genre: ").strip()
        isbn = input("Enter ISBN: ").strip()

        if not all((title, author, genre, isbn)):
            print("All book fields are required.")
            return
        if any(book.isbn.lower() == isbn.lower() for book in self.books):
            print("A book with this ISBN already exists.")
            return

        self.books.append(Book(title, author, genre, isbn))
        self.save_data()
        print("Book added successfully.")

    def borrow_book(self):
        isbn = input("Enter ISBN: ").strip()
        if not isbn:
            print("ISBN cannot be empty.")
            return

        book = next((item for item in self.books if item.isbn.lower() == isbn.lower()), None)
        if book is None:
            print("Book not found.")
            return
        if any(loan.book_isbn.lower() == isbn.lower() for loan in self.loans):
            print("Book is currently borrowed.")
            return

        email = input("Enter member email: ").strip().lower()
        if not email:
            print("Member email cannot be empty.")
            return
        member = next((item for item in self.members if item.email == email), None)
        if member is None:
            name = input("Enter member name: ").strip()
            if not name:
                print("Member name cannot be empty.")
                return
            member = Member(name, email)
            self.members.append(member)

        # The PRD does not specify a loan duration; this implementation uses 14 days.
        due_date = (date.today() + timedelta(days=14)).isoformat()
        self.loans.append(Loan(isbn, email, due_date))
        self.save_data()
        print(f"Book borrowed successfully. Due date: {due_date}")

    def return_book(self):
        isbn = input("Enter ISBN: ").strip()
        if not isbn:
            print("ISBN cannot be empty.")
            return
        loan = next((item for item in self.loans if item.book_isbn.lower() == isbn.lower()), None)
        if loan is None:
            print("This book is not currently borrowed.")
            return
        self.loans.remove(loan)
        self.save_data()
        print("Book returned successfully.")

    def view_borrowing_history(self):
        email = input("Enter member email: ").strip().lower()
        if not email:
            print("Member email cannot be empty.")
            return
        history = [loan for loan in self.loans if loan.member_email == email]
        if not history:
            print("No current borrowing history found.")
            return
        for loan in history:
            status = "OVERDUE" if loan.is_overdue() else "Borrowed"
            print(f"ISBN: {loan.book_isbn} | Due date: {loan.due_date} | Status: {status}")

    def show_overdue_books(self):
        overdue = [loan for loan in self.loans if loan.is_overdue()]
        if not overdue:
            print("No overdue books.")
            return
        for loan in overdue:
            print(
                f"ISBN: {loan.book_isbn} | Member: {loan.member_email} "
                f"| Due date: {loan.due_date}"
            )

    def run(self):
        while True:
            print("\n===== LIBRARY MANAGEMENT SYSTEM =====")
            print("1. List books")
            print("2. Search books")
            print("3. Borrow book")
            print("4. Return book")
            print("5. View borrowing history")
            print("6. Exit")

            choice = input("Enter your choice: ").strip()
            if choice == "1":
                self.list_books()
            elif choice == "2":
                self.search_books()
            elif choice == "3":
                self.borrow_book()
            elif choice == "4":
                self.return_book()
            elif choice == "5":
                self.view_borrowing_history()
            elif choice == "6":
                print("Thank you for using Library Management System.")
                break
            else:
                print("Invalid choice. Please enter a number from 1 to 6.")


if __name__ == "__main__":
    LibraryManagementSystem().run()
