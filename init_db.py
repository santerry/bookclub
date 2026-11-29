"""Create the database tables from schema.sql."""

import sqlite3

def main():
    """Create database.db using the statements in schema.sql."""
    con = sqlite3.connect("database.db")
    with open("schema.sql", encoding="utf-8") as schema:
        con.executescript(schema.read())
    con.close()
    print("Database initialized.")

if __name__ == "__main__":
    main()
