"""BookNest Library System - Part C: Data Structures & Algorithms.

Every function states its time and space complexity (n = number of items).
"""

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
