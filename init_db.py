import sqlite3

def main():
    con = sqlite3.connect("database.db")
    with open("schema.sql", encoding="utf-8") as schema:
        con.executescript(schema.read())
    con.close()
    print("Database initialized.")

if __name__ == "__main__":
    main()
