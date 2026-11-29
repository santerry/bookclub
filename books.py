import db

def get_books(search_query=None):
    if search_query:
        sql = """SELECT id, title, author, description, user_id
                 FROM books
                 WHERE title LIKE ? OR author LIKE ?
                 ORDER BY id DESC"""
        like = "%" + search_query + "%"
        return db.query(sql, [like, like])
    sql = "SELECT id, title, author, description, user_id FROM books ORDER BY id DESC"
    return db.query(sql)

def get_book(book_id):
    sql = """SELECT b.id, b.title, b.author, b.description, b.user_id, u.username
             FROM books b
             LEFT JOIN users u ON u.id = b.user_id
             WHERE b.id = ?"""
    result = db.query(sql, [book_id])
    return result[0] if result else None

def add_book(title, author, description, user_id):
    sql = """INSERT INTO books (title, author, description, user_id)
             VALUES (?, ?, ?, ?)"""
    db.execute(sql, [title, author, description, user_id])
    return db.last_insert_id()

def update_book(book_id, title, author, description):
    sql = """UPDATE books SET title = ?, author = ?, description = ?
             WHERE id = ?"""
    db.execute(sql, [title, author, description, book_id])

def remove_book(book_id):
    sql = "DELETE FROM books WHERE id = ?"
    db.execute(sql, [book_id])
