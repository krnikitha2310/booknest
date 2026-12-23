"""BookNest Library System - Part B: Python + OOP model."""

from abc import ABC, abstractmethod
from functools import wraps


# ---------------------------------------------------------------------------
# Exceptions: one base class, with specific errors that inherit from it.
# ---------------------------------------------------------------------------

class LibraryError(Exception):
    """Base class for every BookNest error."""


class BookUnavailableError(LibraryError):
    """Raised when no copy of a book is free to borrow."""


class BorrowLimitError(LibraryError):
    """Raised when a member already holds their maximum number of books."""


class MemberNotFoundError(LibraryError):
    """Raised when a member id is not registered with the library."""


class Book:
    """A book title in the library, with a number of physical copies."""

    # Class attribute: shared by every Book, counts all Book objects created.
    total_books = 0

    def __init__(self, isbn, title, author, genre, price, copies=1):
        # Public instance attributes: each Book object has its own values.
        self.isbn = isbn
        self.title = title
        self.author = author
        self.genre = genre
        self.price = price
        # Protected (single underscore): internal detail, not for outside code.
        self._copies = copies
        self._available = copies
        # Update the class attribute through the class, not through self.
        Book.total_books += 1

    @property
    def available(self):
        return self._available

    @available.setter
    def available(self, value):
        if value < 0 or value > self._copies:
            raise ValueError(
                f"available must be between 0 and {self._copies} "
                f"for '{self.title}', got {value}"
            )
        self._available = value

    def describe(self):
        return (
            f"[Book] {self.isbn} | {self.title} by {self.author} | "
            f"{self.genre} | Rs.{self.price} | "
            f"available {self.available}/{self._copies}"
        )


class Member(ABC):
    """Abstract library member. Student and staff members inherit from it."""

    def __init__(self, member_id, name, email):
        self.member_id = member_id
        self.name = name
        self.email = email
        # Private (double underscore): name-mangled to _Member__loans.
        self.__loans = []

    @property
    def loans(self):
        """Borrowed books, returned as a copy so callers cannot change the list."""
        return list(self.__loans)

    @property
    @abstractmethod
    def borrow_limit(self):
        """Maximum number of books this member may hold at once."""

    @abstractmethod
    def fine_per_day(self):
        """Fine in rupees for each day a book is returned late."""

    def borrow(self, book):
        """Take one copy of book. Raises BorrowLimitError or BookUnavailableError."""
        if len(self.__loans) >= self.borrow_limit:
            raise BorrowLimitError(
                f"{self.name} has reached the limit of {self.borrow_limit} books"
            )
        if book.available == 0:
            raise BookUnavailableError(f"No copy of '{book.title}' is available")
        book.available -= 1
        self.__loans.append(book)

    def return_book(self, book, days_late=0):
        """Give back one copy of book and return the fine for days_late."""
        if book not in self.__loans:
            raise LibraryError(f"{self.name} has not borrowed '{book.title}'")
        self.__loans.remove(book)
        book.available += 1
        return days_late * self.fine_per_day()

    def describe(self):
        return (
            f"[{type(self).__name__}] {self.member_id} | {self.name} | "
            f"{self.email} | holding {len(self.__loans)}/{self.borrow_limit}"
        )


class StudentMember(Member):
    """A student: may hold 3 books, fined Rs.5 per day late."""

    @property
    def borrow_limit(self):
        return 3

    def fine_per_day(self):
        return 5


class StaffMember(Member):
    """A staff member: may hold 5 books, fined Rs.2 per day late."""

    @property
    def borrow_limit(self):
        return 5

    def fine_per_day(self):
        return 2

    def describe(self):
        # Override: reuse the parent's text through super(), then add to it.
        return f"{super().describe()} | staff rate Rs.{self.fine_per_day()}/day"


def print_report(items):
    """Print describe() for any objects that have it (duck typing).

    It does not check types: books and members both work because each
    has a describe() method.
    """
    for item in items:
        print(item.describe())


def log_action(func):
    """Decorator: print "[LOG] <function name> called" before running func."""
    @wraps(func)
    def wrapper(*args, **kwargs):
        print(f"[LOG] {func.__name__} called")
        return func(*args, **kwargs)
    return wrapper


class Library:
    """The library: books by isbn, members by id, and a running total of fines."""

    def __init__(self):
        self.books = {}        # isbn -> Book
        self.members = {}      # member_id -> Member
        self.total_fines = 0

    def add_books(self, *books):
        """Add any number of Book objects."""
        for book in books:
            self.books[book.isbn] = book

    def add_member(self, member, **details):
        """Register a member and set any extra details (e.g. city) as attributes."""
        for key, value in details.items():
            setattr(member, key, value)
        self.members[member.member_id] = member

    def _find_member(self, member_id):
        if member_id not in self.members:
            raise MemberNotFoundError(f"No member with id {member_id}")
        return self.members[member_id]

    @log_action
    def borrow(self, member_id, isbn):
        member = self._find_member(member_id)
        member.borrow(self.books[isbn])

    @log_action
    def give_back(self, member_id, isbn, days_late=0):
        member = self._find_member(member_id)
        fine = member.return_book(self.books[isbn], days_late)
        self.total_fines += fine
        return fine

    def genre_titles(self):
        """Map each genre to the titles in it (dict comprehension over a set of genres)."""
        genres = {book.genre for book in self.books.values()}
        return {
            genre: [b.title for b in self.books.values() if b.genre == genre]
            for genre in sorted(genres)
        }

    def books_on_loan(self):
        """Generator: yield (member name, title) for every book currently borrowed."""
        for member in self.members.values():
            for book in member.loans:
                yield member.name, book.title


def main():
    library = Library()
    library.add_books(
        Book("ISBN-1001", "Python Crash Path", "R. Menon", "Programming", 550, 2),
        Book("ISBN-1002", "Data Stories", "A. Iyer", "Data", 420, 1),
        Book("ISBN-1003", "The Silent River", "K. Das", "Fiction", 350, 3),
        Book("ISBN-1004", "Learning SQL Fast", "R. Menon", "Programming", 480, 2),
        Book("ISBN-1005", "Monsoon Letters", "S. Rao", "Fiction", 299, 1),
    )
    library.add_member(StudentMember("M101", "Anitha R", "anitha@example.com"), city="Chennai")
    library.add_member(StaffMember("M102", "Bharath K", "bharath@example.com"), city="Madurai")

    print("=== Validation test: available = 2 on a book with 0 copies ===")
    test_book = Book("ISBN-0000", "Validation Test Book", "N. One", "Test", 100, 0)
    try:
        test_book.available = 2
    except ValueError as error:
        print(f"Handled ValueError: {error}")

    actions = [
        ("borrow", "M101", "ISBN-1001"), ("borrow", "M101", "ISBN-1005"),
        ("borrow", "M102", "ISBN-1005"), ("borrow", "M101", "ISBN-1003"),
        ("borrow", "M101", "ISBN-1004"), ("borrow", "M999", "ISBN-1002"),
        ("return", "M101", "ISBN-1005", 4), ("borrow", "M102", "ISBN-1005"),
        ("return", "M102", "ISBN-1005", 3),
    ]

    print("\n=== Processing actions ===")
    failed = 0
    for number, action in enumerate(actions, start=1):
        kind, member_id, isbn, *rest = action     # tuple unpacking
        days_late = rest[0] if rest else 0
        try:
            if kind == "borrow":
                library.borrow(member_id, isbn)
                print(f"OK: {member_id} borrowed {isbn}")
            else:
                fine = library.give_back(member_id, isbn, days_late)
                print(f"OK: {member_id} returned {isbn}, {days_late} days late, fine Rs.{fine}")
        except LibraryError as error:
            failed += 1
            print(f"FAILED ({type(error).__name__}): {error}")
        finally:
            print(f"  -- action {number}/{len(actions)} processed")
    print(f"Failed actions: {failed}")

    print("\n=== Books report ===")
    print_report(library.books.values())
    print("\n=== Members report ===")
    print_report(library.members.values())

    print("\n=== Books on loan ===")
    for member_name, title in library.books_on_loan():
        print(f"{member_name}: {title}")

    print("\n=== Titles by genre ===")
    for genre, titles in library.genre_titles().items():
        print(f"{genre}: {', '.join(titles)}")

    print("\n=== Books under Rs.400 (filter + lambda) ===")
    for book in filter(lambda b: b.price < 400, library.books.values()):
        print(f"{book.title}: Rs.{book.price}")

    print("\n=== Prices with 10% GST (map + lambda) ===")
    with_gst = map(lambda b: (b.title, b.price * 1.10), library.books.values())
    for title, price in with_gst:
        print(f"{title}: Rs.{price:.2f}")

    print(f"\nTotal fines: Rs.{library.total_fines}")
    print(f"Total Book objects created: {Book.total_books}")


if __name__ == "__main__":
    main()
