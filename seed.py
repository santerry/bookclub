"""Fill the database with a large amount of test data.

Warning: this deletes all existing users, books and reviews.
"""
import random
import sqlite3

USER_COUNT = 1000
BOOK_COUNT = 10 ** 5
REVIEW_COUNT = 10 ** 6

def main():
    """Delete the existing data and create the test data."""
    con = sqlite3.connect("database.db")

    con.execute("DELETE FROM reviews")
    con.execute("DELETE FROM book_classes")
    con.execute("DELETE FROM books")
    con.execute("DELETE FROM users")

    class_ids = [row[0] for row in con.execute("SELECT id FROM classes")]

    users = [("user" + str(i), "seed") for i in range(1, USER_COUNT + 1)]
    con.executemany("INSERT INTO users (username, password_hash) VALUES (?, ?)", users)

    books = []
    book_classes = []
    for i in range(1, BOOK_COUNT + 1):
        author = "author" + str(random.randint(1, 5000))
        user_id = random.randint(1, USER_COUNT)
        books.append(("book" + str(i), author, "description" + str(i), user_id))
        for class_id in random.sample(class_ids, random.randint(1, 3)):
            book_classes.append((i, class_id))
    con.executemany(
        "INSERT INTO books (title, author, description, user_id) VALUES (?, ?, ?, ?)",
        books)
    con.executemany("INSERT INTO book_classes (book_id, class_id) VALUES (?, ?)",
                    book_classes)

    pairs = set()
    while len(pairs) < REVIEW_COUNT:
        pairs.add((random.randint(1, BOOK_COUNT), random.randint(1, USER_COUNT)))
    reviews = []
    for i, (book_id, user_id) in enumerate(pairs, 1):
        reviews.append((book_id, user_id, random.randint(1, 5), "review" + str(i)))
    con.executemany("""INSERT INTO reviews (book_id, user_id, rating, content, sent_at)
                       VALUES (?, ?, ?, ?, datetime('now'))""", reviews)

    con.commit()
    con.close()
    print("Test data created")

if __name__ == "__main__":
    main()
