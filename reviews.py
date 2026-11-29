import db

def add_review(book_id, user_id, rating, content):
    sql = """INSERT INTO reviews (book_id, user_id, rating, content, sent_at)
             VALUES (?, ?, ?, ?, datetime('now'))"""
    db.execute(sql, [book_id, user_id, rating, content])

def get_reviews(book_id):
    sql = """SELECT r.id, r.rating, r.content, r.sent_at, r.user_id, u.username
             FROM reviews r, users u
             WHERE r.user_id = u.id AND r.book_id = ?
             ORDER BY r.id DESC"""
    return db.query(sql, [book_id])

def get_stats(book_id):
    sql = """SELECT COUNT(*) count, ROUND(AVG(rating), 1) average
             FROM reviews
             WHERE book_id = ?"""
    return db.query(sql, [book_id])[0]
