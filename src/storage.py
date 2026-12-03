# This is where all the code that can be seperated from the main ui code is so any refactoring of the main code wont casue me to need to redo the ui code
from contextlib import closing
from pathlib import Path
import sqlite3
import httpx


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATABASE_PATH = PROJECT_ROOT / "shelfie.db"
SCHEMA_PATH = PROJECT_ROOT / "schema.sql"


def connect_database(database_path: str | Path = DATABASE_PATH) -> sqlite3.Connection:
    connection = sqlite3.connect(database_path)
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_database(database_path: str | Path = DATABASE_PATH) -> None:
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


def books(isbn):
    url = f'https://openlibrary.org/search.json?limit=100&isbn={isbn}'
    headers = {'accept': '*/*'}
    ol = httpx.get(url, headers=headers)
    print(ol.json())
