"""BookNest Library System - Part B: Python + OOP model."""

from abc import ABC, abstractmethod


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
