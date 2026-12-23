"""BookNest Library System - Part C: Data Structures & Algorithms.

Every function states its time and space complexity (n = number of items).
"""

import time
from collections import deque
from functools import lru_cache

# Test data: the same 10 books as the database, each book as a dictionary.
BOOKS = [
    {"isbn": "ISBN-1001", "title": "Python Crash Path", "author": "R. Menon", "genre": "Programming", "price": 550},
    {"isbn": "ISBN-1002", "title": "Data Stories", "author": "A. Iyer", "genre": "Data", "price": 420},
    {"isbn": "ISBN-1003", "title": "The Silent River", "author": "K. Das", "genre": "Fiction", "price": 350},
    {"isbn": "ISBN-1004", "title": "Learning SQL Fast", "author": "R. Menon", "genre": "Programming", "price": 480},
    {"isbn": "ISBN-1005", "title": "Monsoon Letters", "author": "S. Rao", "genre": "Fiction", "price": 299},
    {"isbn": "ISBN-1006", "title": "Algorithms Made Easy", "author": "P. Nair", "genre": "Programming", "price": 650},
    {"isbn": "ISBN-1007", "title": "Never Odd or Even", "author": "T. Bose", "genre": "Fiction", "price": 380},
    {"isbn": "ISBN-1008", "title": "Cloud Basics", "author": "A. Iyer", "genre": "Data", "price": 520},
    {"isbn": "ISBN-1009", "title": "Python for Data", "author": "M. Khan", "genre": "Data", "price": 600},
    {"isbn": "ISBN-1010", "title": "Hill Station Tales", "author": "K. Das", "genre": "Fiction", "price": 310},
]

ISBNS = [book["isbn"] for book in BOOKS]

# Test data for C7: a nested dict of shelf sections and book counts.
SHELF = {"Fiction": {"Novels": 12, "Short stories": 5},
         "Tech": {"Python": 8, "Data": {"SQL": 4, "Cloud": 3}},
         "Magazines": 6}


# ---------------------------------------------------------------------------
# C1. Searching
# ---------------------------------------------------------------------------

def linear_search(items, target):
    """Return the index of target in items, or -1 if it is not there.

    Checks each item in turn from the start.
    Time O(n): may have to look at every item. Space O(1).
    """
    for index, item in enumerate(items):
        if item == target:
            return index
    return -1


def binary_search(sorted_items, target):
    """Return (index, steps) for target in sorted_items; index is -1 if not found.

    Each step compares the middle item and throws away the half that
    cannot contain target. steps counts how many middle items were compared.
    Time O(log n): the search range halves every step. Space O(1).
    """
    low, high = 0, len(sorted_items) - 1
    steps = 0
    while low <= high:
        mid = (low + high) // 2
        steps += 1
        if sorted_items[mid] == target:
            return mid, steps
        if sorted_items[mid] < target:
            low = mid + 1
        else:
            high = mid - 1
    return -1, steps


# ---------------------------------------------------------------------------
# C2. Sorting
# ---------------------------------------------------------------------------

def insertion_sort(items, show_passes=False):
    """Return a new list with items in ascending order (insertion sort).

    Pass i takes items[i] (the key) and shifts every larger item in the
    sorted left part one place right, then drops the key into the gap.
    With show_passes=True it prints the list after every pass.
    Time O(n^2) worst/average (each key may shift past all earlier items),
    O(n) if already sorted. Space O(n) for the copy (the sort itself is in place).
    """
    result = list(items)
    for i in range(1, len(result)):
        key = result[i]
        j = i - 1
        while j >= 0 and result[j] > key:
            result[j + 1] = result[j]
            j -= 1
        result[j + 1] = key
        if show_passes:
            print(f"  pass {i} (key {key}): {result}")
    return result


def sort_books_by_genre_then_price(books):
    """Return books ordered by genre A to Z, then price highest first.

    The key is a tuple: genre ascending, then -price so that higher
    prices come first within a genre.
    Time O(n log n) (Timsort). Space O(n) for the new list.
    """
    return sorted(books, key=lambda book: (book["genre"], -book["price"]))


# ---------------------------------------------------------------------------
# C3. Strings + two pointers
# ---------------------------------------------------------------------------

def is_palindrome_title(title):
    """Return True if title reads the same both ways, ignoring case,
    spaces and punctuation.

    Two pointers start at each end and move inwards, skipping anything
    that is not a letter or digit; the string is never reversed or copied.
    Time O(n): each character is visited at most once. Space O(1).
    """
    left, right = 0, len(title) - 1
    while left < right:
        if not title[left].isalnum():
            left += 1
        elif not title[right].isalnum():
            right -= 1
        elif title[left].lower() != title[right].lower():
            return False
        else:
            left += 1
            right -= 1
    return True


# ---------------------------------------------------------------------------
# C4. Hashing
# ---------------------------------------------------------------------------

def genre_frequency(books):
    """Return a dict of genre -> number of books in that genre.

    Time O(n): one pass, each dict update is O(1) on average.
    Space O(g) for g distinct genres.
    """
    counts = {}
    for book in books:
        counts[book["genre"]] = counts.get(book["genre"], 0) + 1
    return counts


def find_duplicates(isbns):
    """Return the set of ISBNs that appear more than once.

    A 'seen' set remembers every ISBN met so far; meeting one again
    means it is a duplicate.
    Time O(n): one pass, set lookup/insert is O(1) on average. Space O(n).
    """
    seen = set()
    duplicates = set()
    for isbn in isbns:
        if isbn in seen:
            duplicates.add(isbn)
        else:
            seen.add(isbn)
    return duplicates


def two_sum_budget(books, budget):
    """Return (title1, title2) for any two books whose prices add up exactly
    to budget, or None. One pass over the books.

    For each book, the price still needed is budget - price. A dict of
    price -> title for the books already seen answers "have I seen that
    price?" in O(1).
    Time O(n): one pass with O(1) average lookups. Space O(n) for the dict.
    """
    seen = {}
    for book in books:
        needed = budget - book["price"]
        if needed in seen:
            return seen[needed], book["title"]
        seen[book["price"]] = book["title"]
    return None


def group_by_author(books):
    """Return a dict of author -> list of their titles (in list order).

    Time O(n): one pass, O(1) average dict operations. Space O(n).
    """
    groups = {}
    for book in books:
        groups.setdefault(book["author"], []).append(book["title"])
    return groups


# ---------------------------------------------------------------------------
# C5. Stack and queue
# ---------------------------------------------------------------------------

class UndoStack:
    """Last in, first out: the librarian's most recent action is undone first.

    Built on a Python list; the end of the list is the top of the stack.
    """

    def __init__(self):
        self._items = []

    def push(self, action):
        """Add action on top. Time O(1) amortised. Space O(1)."""
        self._items.append(action)

    def pop(self):
        """Remove and return the top action. Time O(1). Space O(1)."""
        if self.is_empty():
            raise IndexError("UndoStack is empty: nothing to undo")
        return self._items.pop()

    def peek(self):
        """Return the top action without removing it. Time O(1). Space O(1)."""
        if self.is_empty():
            raise IndexError("UndoStack is empty: nothing to peek at")
        return self._items[-1]

    def is_empty(self):
        """Time O(1). Space O(1)."""
        return len(self._items) == 0


class Waitlist:
    """First in, first out: members are served in the order they reserved.

    Built on collections.deque, which adds and removes at both ends in O(1).
    """

    def __init__(self):
        self._members = deque()

    def join(self, member):
        """Add member to the back of the queue. Time O(1). Space O(1)."""
        self._members.append(member)

    def next_member(self):
        """Remove and return the member at the front. Time O(1). Space O(1)."""
        if not self._members:
            raise IndexError("Waitlist is empty: no member is waiting")
        return self._members.popleft()

    def length(self):
        """Number of members waiting. Time O(1). Space O(1)."""
        return len(self._members)


# ---------------------------------------------------------------------------
# C6. Linked list
# ---------------------------------------------------------------------------

class Node:
    """One loan in the history, plus a link to the next node."""

    def __init__(self, data):
        self.data = data
        self.next = None


class LoanHistory:
    """A member's loans in the order they happened, as a singly linked list.

    Only the head is stored (no tail pointer).
    """

    def __init__(self):
        self.head = None

    def append(self, data):
        """Add a loan at the end.

        With no tail pointer, it must walk from the head to the last node.
        Time O(n). Space O(1) (one new node).
        """
        new_node = Node(data)
        if self.head is None:
            self.head = new_node
            return
        current = self.head
        while current.next is not None:
            current = current.next
        current.next = new_node

    def to_list(self):
        """Return the loans as a Python list by traversing from the head.

        Time O(n). Space O(n) for the returned list.
        """
        items = []
        current = self.head
        while current is not None:
            items.append(current.data)
            current = current.next
        return items

    def count(self):
        """Return the number of loans by traversing the list.

        Time O(n). Space O(1).
        """
        total = 0
        current = self.head
        while current is not None:
            total += 1
            current = current.next
        return total


# ---------------------------------------------------------------------------
# C7. Recursion
# ---------------------------------------------------------------------------

def sum_of_digits(n):
    """Return the sum of the digits of a non-negative integer n.

    Time O(d) for d digits (one call per digit). Space O(d) call stack.
    """
    if n < 10:                              # base case: a single digit
        return n
    return n % 10 + sum_of_digits(n // 10)  # recursive case: last digit + the rest


def count_books(shelf):
    """Return the total number of books in a nested dict of sections.

    A value is either a number of books or another dict of sub-sections.
    Time O(s) for s sections and sub-sections in total.
    Space O(depth) call stack.
    """
    total = 0
    for value in shelf.values():
        if isinstance(value, dict):
            total += count_books(value)     # recursive case: a sub-section
        else:
            total += value                  # base case: a plain count of books
    return total


def fib(n):
    """Return the nth Fibonacci number (fib(0) = 0, fib(1) = 1), naively.

    Time O(2^n): each call makes two more calls. Space O(n) call stack.
    """
    if n < 2:                               # base case: fib(0) = 0, fib(1) = 1
        return n
    return fib(n - 1) + fib(n - 2)          # recursive case


@lru_cache(maxsize=None)
def fib_memo(n):
    """Return the nth Fibonacci number, remembering every answer (memoisation).

    Each fib_memo(k) is computed once, then read from the cache.
    Time O(n). Space O(n) for the cache and call stack.
    """
    if n < 2:                               # base case
        return n
    return fib_memo(n - 1) + fib_memo(n - 2)  # recursive case


if __name__ == "__main__":
    print("=== C1. Searching (ISBN list) ===")
    print(f"ISBN list: {ISBNS}")
    for target in ("ISBN-1008", "ISBN-2000"):
        print(f"linear_search(ISBNS, {target!r}) -> {linear_search(ISBNS, target)}")
    for target in ("ISBN-1008", "ISBN-2000"):
        index, steps = binary_search(ISBNS, target)
        print(f"binary_search(ISBNS, {target!r}) -> index {index}, steps {steps}")

    print("\n=== C2. Sorting ===")
    numbers = [7, 3, 9, 1, 5]
    print(f"(a) insertion_sort({numbers}), list after every pass:")
    sorted_numbers = insertion_sort(numbers, show_passes=True)
    print(f"  result: {sorted_numbers}")
    hand_trace_result = [1, 3, 5, 7, 9]
    print(f"  matches the hand trace -> {sorted_numbers == hand_trace_result}")
    print(f"  original list unchanged -> {numbers}")
    print("(c) sort_books_by_genre_then_price(BOOKS):")
    for book in sort_books_by_genre_then_price(BOOKS):
        print(f"  {book['genre']:<12} {book['price']:>4}  {book['title']}")

    print("\n=== C3. Strings + two pointers ===")
    for title in ("Never Odd or Even", "Monsoon Letters", "Step on no pets!"):
        print(f"is_palindrome_title({title!r}) -> {is_palindrome_title(title)}")

    print("\n=== C4. Hashing ===")
    print(f"(a) genre_frequency(BOOKS) -> {genre_frequency(BOOKS)}")
    isbns_with_repeats = ISBNS + ["ISBN-1003", "ISBN-1008", "ISBN-1003"]
    print(f"(b) find_duplicates(ISBNS) -> {find_duplicates(ISBNS)}")
    print(f"    find_duplicates(ISBNS + ['ISBN-1003', 'ISBN-1008', 'ISBN-1003']) -> "
          f"{sorted(find_duplicates(isbns_with_repeats))}")
    for budget in (900, 1000, 100):
        print(f"(c) two_sum_budget(BOOKS, {budget}) -> {two_sum_budget(BOOKS, budget)}")
    print("(d) group_by_author(BOOKS):")
    for author, titles in group_by_author(BOOKS).items():
        print(f"    {author}: {titles}")

    print("\n=== C5. Stack and queue ===")
    undo = UndoStack()
    print(f"UndoStack: is_empty() -> {undo.is_empty()}")
    for action in ("borrow M101 ISBN-1001", "borrow M101 ISBN-1003", "return M101 ISBN-1005"):
        undo.push(action)
        print(f"  push({action!r})")
    print(f"  peek() -> {undo.peek()!r}")
    while not undo.is_empty():
        print(f"  pop() -> {undo.pop()!r}")
    print(f"  is_empty() -> {undo.is_empty()}")
    try:
        undo.pop()
    except IndexError as error:
        print(f"  pop() on empty -> IndexError: {error}")
    try:
        undo.peek()
    except IndexError as error:
        print(f"  peek() on empty -> IndexError: {error}")

    waitlist = Waitlist()
    print("Waitlist for ISBN-1005 Monsoon Letters:")
    for member_id in ("M104", "M106", "M102"):
        waitlist.join(member_id)
        print(f"  join({member_id!r}) -> length {waitlist.length()}")
    while waitlist.length() > 0:
        print(f"  next_member() -> {waitlist.next_member()!r}, length {waitlist.length()}")
    try:
        waitlist.next_member()
    except IndexError as error:
        print(f"  next_member() on empty -> IndexError: {error}")

    print("\n=== C6. Linked list ===")
    history = LoanHistory()
    print(f"LoanHistory for M101 Anitha R: count() -> {history.count()}, to_list() -> {history.to_list()}")
    for loan in (("L01", "Python Crash Path"), ("L02", "The Silent River"),
                 ("L03", "Algorithms Made Easy"), ("L12", "Python for Data")):
        history.append(loan)
        print(f"  append({loan}) -> count {history.count()}")
    print(f"  to_list() -> {history.to_list()}")
    print(f"  count() -> {history.count()}")

    print("\n=== C7. Recursion ===")
    print(f"(a) sum_of_digits(2026) -> {sum_of_digits(2026)}")
    print(f"(b) count_books(SHELF) -> {count_books(SHELF)}")
    print(f"(c) fib(n) for n = 0..10 -> {[fib(n) for n in range(11)]}")
    start = time.perf_counter()
    naive_result = fib(35)
    naive_seconds = time.perf_counter() - start
    start = time.perf_counter()
    memo_result = fib_memo(35)
    memo_seconds = time.perf_counter() - start
    print(f"    naive fib(35)    -> {naive_result} in {naive_seconds:.3f} s")
    print(f"    fib_memo(35)     -> {memo_result} in {memo_seconds:.6f} s")
