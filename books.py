"""Database functions for books and their classifications."""

import db

def get_book_count(search_query=None):
    """Count the books, optionally only those matching the search query."""
    if search_query:
        sql = "SELECT COUNT(*) FROM books WHERE title LIKE ? OR author LIKE ?"
        like = "%" + search_query + "%"
        return db.query(sql, [like, like])[0][0]
    return db.query("SELECT COUNT(*) FROM books")[0][0]

def get_books(search_query, page, page_size):
    """Return one page of books with their review statistics."""
    sql = """SELECT b.id,
                    b.title,
                    b.author,
                    (SELECT COUNT(*) FROM reviews WHERE book_id = b.id) review_count,
                    (SELECT ROUND(AVG(rating), 1) FROM reviews WHERE book_id = b.id) average
             FROM books b"""
    params = []
    if search_query:
        sql += " WHERE b.title LIKE ? OR b.author LIKE ?"
        like = "%" + search_query + "%"
        params = [like, like]
    sql += " ORDER BY b.id DESC LIMIT ? OFFSET ?"
    params += [page_size, page_size * (page - 1)]
    return db.query(sql, params)

def get_book(book_id):
    """Return one book with the name of the user who added it, or None."""
    sql = """SELECT b.id, b.title, b.author, b.description, b.user_id, u.username
             FROM books b
             LEFT JOIN users u ON u.id = b.user_id
             WHERE b.id = ?"""
    result = db.query(sql, [book_id])
    return result[0] if result else None

def add_book(title, author, description, user_id, class_ids):
    """Add a book with its classifications in one transaction and return its id."""
    sql = """INSERT INTO books (title, author, description, user_id)
             VALUES (?, ?, ?, ?)"""
    statements = [(sql, [title, author, description, user_id])]
    statements += class_statements(db.NEW_ID, class_ids)
    return db.execute_all(statements)

def update_book(book_id, title, author, description, class_ids):
    """Change a book's details and replace its classifications in one transaction."""
    sql = """UPDATE books SET title = ?, author = ?, description = ?
             WHERE id = ?"""
    statements = [(sql, [title, author, description, book_id]),
                  ("DELETE FROM book_classes WHERE book_id = ?", [book_id])]
    statements += class_statements(book_id, class_ids)
    db.execute_all(statements)

def remove_book(book_id):
    """Delete a book (its reviews and classifications are deleted with it)."""
    sql = "DELETE FROM books WHERE id = ?"
    db.execute(sql, [book_id])

def get_all_classes():
    """Return all available classes grouped by classification title."""
    sql = "SELECT id, title, value FROM classes ORDER BY id"
    classes = {}
    for row in db.query(sql):
        classes.setdefault(row["title"], []).append(row)
    return classes

def get_class_ids():
    """Return the set of valid class ids."""
    sql = "SELECT id FROM classes"
    return {row["id"] for row in db.query(sql)}

def get_book_classes(book_id):
    """Return a book's chosen class values grouped by classification title."""
    sql = """SELECT c.title, c.value
             FROM classes c, book_classes bc
             WHERE bc.class_id = c.id AND bc.book_id = ?
             ORDER BY c.id"""
    classes = {}
    for row in db.query(sql, [book_id]):
        classes.setdefault(row["title"], []).append(row["value"])
    return classes

def get_book_class_ids(book_id):
    """Return the ids of the classes chosen for a book."""
    sql = "SELECT class_id FROM book_classes WHERE book_id = ?"
    return [row["class_id"] for row in db.query(sql, [book_id])]

def class_statements(book_id, class_ids):
    """Return the statements that add the chosen classes for a book."""
    sql = "INSERT INTO book_classes (book_id, class_id) VALUES (?, ?)"
    return [(sql, [book_id, class_id]) for class_id in class_ids]
