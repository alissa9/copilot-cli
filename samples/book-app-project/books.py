"""Data model and persistence layer for the Book Collection app.

Provides the ``Book`` dataclass and ``BookCollection`` class for managing
a personal book collection stored as JSON on disk.

Usage example::

    from books import BookCollection

    collection = BookCollection()          # loads data.json automatically
    collection.add_book("Dune", "Frank Herbert", 1965)
    collection.mark_as_read("Dune")
    books = collection.list_books()
    collection.remove_book("Dune")

Gotchas / Limitations:
    - ``DATA_FILE`` is resolved relative to the current working directory,
      not the module's location. Run the app from the project root to avoid
      reading/writing the wrong file.
    - Duplicate titles are allowed; only the first match is returned by
      ``find_book_by_title``, making any duplicates unreachable.
    - ``save_books()`` writes directly to disk and is not atomic; a crash
      mid-write can corrupt ``data.json``.
"""

import json
import datetime
from dataclasses import dataclass, asdict
from typing import List, Optional

DATA_FILE = "data.json"


@dataclass
class Book:
    """Represents a single book in the collection.

    Attributes:
        title: The book's title.
        author: The book's author. May be an empty string if unknown.
        year: Publication year. Use ``0`` to indicate an unknown year.
        read: Whether the book has been marked as read. Defaults to ``False``.
    """

    title: str
    author: str
    year: int
    read: bool = False


class BookCollection:
    """Manages a collection of books with JSON-backed persistence.

    On instantiation, the collection is loaded from ``DATA_FILE``. Every
    mutating method (``add_book``, ``remove_book``, ``mark_as_read``)
    automatically saves the collection back to disk.

    Example::

        collection = BookCollection()
        collection.add_book("1984", "George Orwell", 1949)
        print(collection.list_books())
    """

    def __init__(self):
        self.books: List[Book] = []
        self.load_books()

    def load_books(self):
        """Load books from ``DATA_FILE`` into memory.

        Silently starts with an empty collection if the file does not exist.
        Prints a warning and starts empty if the file is present but corrupt.
        """
        try:
            with open(DATA_FILE, "r") as f:
                data = json.load(f)
                self.books = [Book(**b) for b in data]
        except FileNotFoundError:
            self.books = []
        except json.JSONDecodeError:
            print("Warning: data.json is corrupted. Starting with empty collection.")
            self.books = []

    def save_books(self):
        """Persist the current in-memory collection to ``DATA_FILE`` as JSON."""
        with open(DATA_FILE, "w") as f:
            json.dump([asdict(b) for b in self.books], f, indent=2)

    def add_book(self, title: str, author: str, year: int) -> Book:
        """Create a new book and append it to the collection.

        Args:
            title: The book's title.
            author: The book's author.
            year: Publication year. Pass ``0`` to indicate an unknown year.
                  Any other value must be between 1 and the current calendar year.

        Returns:
            The newly created ``Book`` instance.

        Raises:
            ValueError: If ``year`` is non-zero and outside the range 1–current year.

        Example::

            book = collection.add_book("Dune", "Frank Herbert", 1965)
            book = collection.add_book("Unknown Year", "Someone", 0)  # year unknown
        """
        if year != 0:
            current_year = datetime.date.today().year
            if year < 1 or year > current_year:
                raise ValueError(f"Year must be between 1 and {current_year}, or leave blank for unknown.")
        book = Book(title=title, author=author, year=year)
        self.books.append(book)
        self.save_books()
        return book

    def list_books(self) -> List[Book]:
        """Return all books in the collection.

        Returns:
            A list of all ``Book`` objects. Returns an empty list if the
            collection is empty.
        """
        return self.books

    def find_book_by_title(self, title: str) -> Optional[Book]:
        """Look up a book by its title (case-insensitive).

        Args:
            title: The title to search for.

        Returns:
            The first matching ``Book``, or ``None`` if not found.

        Note:
            If duplicate titles exist, only the first match is returned.
        """
        for book in self.books:
            if book.title.lower() == title.lower():
                return book
        return None

    def mark_as_read(self, title: str) -> bool:
        """Mark a book as read by title (case-insensitive).

        Args:
            title: The title of the book to mark as read.

        Returns:
            ``True`` if the book was found and updated, ``False`` otherwise.

        Example::

            success = collection.mark_as_read("Dune")
            if not success:
                print("Book not found.")
        """
        book = self.find_book_by_title(title)
        if book:
            book.read = True
            self.save_books()
            return True
        return False

    def remove_book(self, title: str) -> bool:
        """Remove a book from the collection by title (case-insensitive).

        Args:
            title: The title of the book to remove.

        Returns:
            ``True`` if the book was found and removed, ``False`` otherwise.

        Example::

            removed = collection.remove_book("Dune")
        """
        book = self.find_book_by_title(title)
        if book:
            self.books.remove(book)
            self.save_books()
            return True
        return False

    def find_by_author(self, author: str) -> List[Book]:
        """Return all books by a given author (case-insensitive).

        Args:
            author: The author name to search for.

        Returns:
            A list of matching ``Book`` objects. Returns an empty list if
            no books by that author are found.

        Example::

            tolkien_books = collection.find_by_author("J.R.R. Tolkien")
        """
        return [b for b in self.books if b.author.lower() == author.lower()]
