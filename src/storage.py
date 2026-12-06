# This is where all the code that can be seperated from the main ui code is so any refactoring of the main code wont casue me to need to redo the ui code
from contextlib import closing
from pathlib import Path
import sqlite3
import httpx
import json

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATABASE_PATH = PROJECT_ROOT / "shelfie.db"
SCHEMA_PATH = PROJECT_ROOT / "schema.sql"


def connect_database(database_path: str | Path = DATABASE_PATH) -> sqlite3.Connection:
    """Connect to the SQLite3 database.

    Args:
        database_path: The full path to the database file.

    Returns:
        The connection to the database
    """
    connection = sqlite3.connect(database_path)
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_database(database_path: str | Path = DATABASE_PATH) -> None:
    """Create the SQLite database and apply the schema if it is empty.

    Args:
        database_path: The full path to the database file.

    Raises:
        sqlite3.Error: If applying the schema fails. The transaction is
            rolled back before the error is re-raised.
    """
    schema = SCHEMA_PATH.read_text(encoding="utf-8")
    database_path = Path(database_path)
    database_path.parent.mkdir(parents=True, exist_ok=True)

    with closing(connect_database(database_path)) as connection:
        has_tables = connection.execute(
            "SELECT EXISTS ("
            "SELECT 1 FROM sqlite_master "
            "WHERE type = 'table' AND name NOT LIKE 'sqlite_%'"
            ")"
        ).fetchone()[0]
        if not has_tables:
            try:
                connection.executescript(f"BEGIN;\n{schema}\nCOMMIT;")
            except sqlite3.Error:
                connection.rollback()
                raise


def add_book(
    title: str,
    *,
    creator: str | None = None,
    year: int | None = None,
    cover_url: str | None = None,
    status: str = "owned",
    rating: int | None = None,
    notes: str | None = None,
    isbn: str | None = None,
    details: dict[str, object] | None = None,
    database_path: str | Path = DATABASE_PATH,
) -> int:
    """Insert a book into ``item`` and return its generated ID.

    All media types use the shared columns in ``item``. For another type,
    follow this insert pattern with its ``media_type`` and put type-specific
    fields in ``details`` (for example, ``{"pages": 320, "publisher":
    "Example Press"}`` for a book or ``{"runtime_min": 112}`` for a movie).

    The ISBN is stored in ``external_id`` with ``external_source`` set to
    ``"openlibrary"``. ``details`` is serialized as JSON into the matching
    column; pass an empty dictionary or omit it when there is no extra data.

    Example:
        book_id = add_book(
            "The Hobbit",
            creator="J. R. R. Tolkien",
            year=1937,
            isbn="9780547928227",
            details={"pages": 320, "publisher": "Mariner Books"},
        )

    Args:
        title: Required book title (stored in ``item.title``).
        creator: Author (stored in the shared ``item.creator`` column).
        year: Publication year.
        cover_url: URL of the book cover.
        status: One of ``owned``, ``wishlist``, ``in_progress``, or
            ``completed``.
        rating: Optional rating from 1 to 10.
        notes: Optional free-form notes.
        isbn: Optional ISBN, stored as the Open Library external identifier.
        details: Optional JSON-serializable book-specific metadata.
        database_path: SQLite database file to insert into.

    Returns:
        The new row's ``item.id``.

    Raises:
        sqlite3.Error: If the insert violates a database constraint or fails.
        TypeError: If ``details`` contains values that cannot be serialized
            as JSON.
    """
    details_json = json.dumps(details if details is not None else {})
    external_source = "openlibrary" if isbn is not None else None

    with closing(connect_database(database_path)) as connection:
        with connection:
            cursor = connection.execute(
                """
                INSERT INTO item (
                    media_type, title, creator, year, cover_url, status,
                    rating, notes, external_source, external_id, details
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    "book",
                    title,
                    creator,
                    year,
                    cover_url,
                    status,
                    rating,
                    notes,
                    external_source,
                    isbn,
                    details_json,
                ),
            )
            if cursor.lastrowid is None:
                raise sqlite3.DatabaseError("Book insert did not return an item ID")
            return cursor.lastrowid


def get_items(
    item_type: str | None = None,
    item_id: int | None = None,
    limit: int | None = None,
    *,
    database_path: str | Path = DATABASE_PATH,
) -> list[dict[str, object]]:
    """Look up items by type or ID, or list items up to a limit.

    Filters can be combined. With no filters, all items are returned in
    ascending ID order. ``details`` is decoded from its JSON text into a
    Python value.

    Examples:
        books = get_items(item_type="book")
        one_item = get_items(item_id=1)
        first_ten = get_items(limit=10)
        first_ten_books = get_items(item_type="book", limit=10)

    Args:
        item_type: Optional media type: ``book``, ``movie``, ``music``, or
            ``game``.
        item_id: Optional ID of a specific item.
        limit: Optional maximum number of items to return. Must be
            non-negative.
        database_path: SQLite database file to search.

    Returns:
        Matching item rows as dictionaries. Each dictionary contains the
        columns from ``item``, with ``details`` decoded from JSON. An ID that
        does not exist returns an empty list.

    Raises:
        ValueError: If ``item_type`` is not supported or ``limit`` is
            negative.
        sqlite3.Error: If the database query fails.
        json.JSONDecodeError: If an item's ``details`` column is not valid
            JSON.
    """
    supported_types = {"book", "movie", "music", "game"}
    if item_type is not None and item_type not in supported_types:
        raise ValueError(f"Unsupported item type: {item_type}")
    if limit is not None and limit < 0:
        raise ValueError("limit must be non-negative")

    conditions: list[str] = []
    parameters: list[str | int] = []
    if item_type is not None:
        conditions.append("media_type = ?")
        parameters.append(item_type)
    if item_id is not None:
        conditions.append("id = ?")
        parameters.append(item_id)

    query = "SELECT * FROM item"
    if conditions:
        query += " WHERE " + " AND ".join(conditions)
    query += " ORDER BY id ASC"
    if limit is not None:
        query += " LIMIT ?"
        parameters.append(limit)

    with closing(connect_database(database_path)) as connection:
        connection.row_factory = sqlite3.Row
        rows = connection.execute(query, parameters).fetchall()

    items: list[dict[str, object]] = []
    for row in rows:
        item = {column: row[column] for column in row.keys()}
        item["details"] = json.loads(item["details"])
        items.append(item)
    return items


def search_by_isbn(isbn: str):
    """Search Open Library for a book by ISBN

    Args:
        isbn: The ISBN of the book to look up.

    Returns:
        The full JSON responce from the Open Library search API

    Raises:
        httpx.HTTPStatusError: If the API returns an error status
    """
    # TODO: parse the responce to pull out the title and author
    url = f"https://openlibrary.org/search.json?limit=100&isbn={isbn}"
    headers = {"accept": "*/*"}
    ol = httpx.get(url, headers=headers)
    ol.raise_for_status()
    return ol.json()


def search_by_book_title(title: str):
    """Search Open Library for a book by title

    Args:
        title: The title of the book to look up.

    Returns:
    The full JSON responce from the Open Library search API

    Raises:
        httpx.HTTPStatusError: If the API returns an error status
    """
    ctitle = title.replace(" ", "%20")
    url = f"https://openlibrary.org/search.json?limit=100&title={ctitle}"
    headers = {"accept": "*/*"}
    ol = httpx.get(url, headers=headers)
    ol.raise_for_status
    return ol.json


# isbn = input("What ISBN do you want to lookup: ")
# books(isbn)
