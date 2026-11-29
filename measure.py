"""Measure page load times, with and without the database indexes.

Run seed.py first. The indexes are dropped for the second measurement and
created again afterwards.
"""
import sqlite3
import time

from app import app

PAGES = ["/", "/?page=5000", "/?query=book500", "/books/500", "/users/500"]
REPEAT = 3

def get_index_statements():
    """Read the CREATE INDEX statements from schema.sql."""
    with open("schema.sql", encoding="utf-8") as schema:
        return [line.strip() for line in schema if line.startswith("CREATE INDEX")]

def drop_indexes():
    """Drop the indexes that schema.sql creates."""
    con = sqlite3.connect("database.db")
    for statement in get_index_statements():
        con.execute("DROP INDEX IF EXISTS " + statement.split()[2])
    con.commit()
    con.close()

def create_indexes():
    """Create the indexes from schema.sql again."""
    con = sqlite3.connect("database.db")
    for statement in get_index_statements():
        con.execute(statement)
    con.commit()
    con.close()

def measure(title):
    """Print the average load time of each page."""
    client = app.test_client()
    print(title)
    for page in PAGES:
        start = time.time()
        for _ in range(REPEAT):
            response = client.get(page)
        elapsed = (time.time() - start) / REPEAT
        print(f"  {page:<20} {response.status_code}  {elapsed:.3f} s")

def main():
    """Measure with indexes, then without them, and restore the indexes."""
    measure("With indexes:")
    drop_indexes()
    try:
        measure("Without indexes:")
    finally:
        create_indexes()

if __name__ == "__main__":
    main()
