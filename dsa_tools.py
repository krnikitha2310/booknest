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


if __name__ == "__main__":
    print("=== C1. Searching (ISBN list) ===")
    print(f"ISBN list: {ISBNS}")
    for target in ("ISBN-1008", "ISBN-2000"):
        print(f"linear_search(ISBNS, {target!r}) -> {linear_search(ISBNS, target)}")
    for target in ("ISBN-1008", "ISBN-2000"):
        index, steps = binary_search(ISBNS, target)
        print(f"binary_search(ISBNS, {target!r}) -> index {index}, steps {steps}")
