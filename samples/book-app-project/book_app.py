import sys
from books import BookCollection


# Global collection instance
collection = BookCollection()


def show_books(books):
    """Display books in a user-friendly format."""
    if not books:
        print("No books found.")
        return

    print("\nYour Book Collection:\n")

    for index, book in enumerate(books, start=1):
        status = "✓" if book.read else " "
        year_display = str(book.year) if book.year != 0 else "Unknown"
        print(f"{index}. [{status}] {book.title} by {book.author} ({year_display})")

    print()


def handle_list():
    books = collection.list_books()
    show_books(books)


def _prompt_year() -> int:
    """Prompt the user for a publication year, re-prompting on invalid input.

    Returns 0 if the user leaves the field blank (unknown year).
    """
    import datetime
    current_year = datetime.date.today().year
    while True:
        year_str = input(f"Year (1–{current_year}, or leave blank for unknown): ").strip()
        if not year_str:
            return 0
        try:
            year = int(year_str)
        except ValueError:
            print(f"  Invalid input. Please enter a number between 1 and {current_year}, or press Enter to skip.")
            continue
        if year < 1 or year > current_year:
            print(f"  Year must be between 1 and {current_year}. Try again.")
            continue
        return year


def handle_add():
    print("\nAdd a New Book\n")

    title = input("Title: ").strip()
    author = input("Author: ").strip()
    year = _prompt_year()

    try:
        collection.add_book(title, author, year)
        print("\nBook added successfully.\n")
    except ValueError as e:
        print(f"\nError: {e}\n")


def handle_remove():
    print("\nRemove a Book\n")

    title = input("Enter the title of the book to remove: ").strip()
    collection.remove_book(title)

    print("\nBook removed if it existed.\n")


def handle_find():
    print("\nFind Books by Author\n")

    author = input("Author name: ").strip()
    books = collection.find_by_author(author)

    show_books(books)


def show_help():
    print("""
Book Collection Helper

Commands:
  list     - Show all books
  add      - Add a new book
  remove   - Remove a book by title
  find     - Find books by author
  help     - Show this help message
""")


def main():
    if len(sys.argv) < 2:
        show_help()
        return

    command = sys.argv[1].lower()

    if command == "list":
        handle_list()
    elif command == "add":
        handle_add()
    elif command == "remove":
        handle_remove()
    elif command == "find":
        handle_find()
    elif command == "help":
        show_help()
    else:
        print("Unknown command.\n")
        show_help()


if __name__ == "__main__":
    main()
