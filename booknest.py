"""BookNest Library System - Part B: Python + OOP model."""

from abc import ABC, abstractmethod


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

    def describe(self):
        return (
            f"[{type(self).__name__}] {self.member_id} | {self.name} | "
            f"{self.email} | holding {len(self.__loans)}/{self.borrow_limit}"
        )
