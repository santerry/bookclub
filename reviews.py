import sqlite3
import db

def add_review(book_id, user_id, rating, content):
    sql = """INSERT INTO reviews (book_id, user_id, rating, content, sent_at)
             VALUES (?, ?, ?, ?, datetime('now'))"""
    try:
        db.execute(sql, [book_id, user_id, rating, content])
    except sqlite3.IntegrityError:
        return False
    return True

def get_review(review_id):
    sql = "SELECT id, book_id, user_id, rating, content FROM reviews WHERE id = ?"
    result = db.query(sql, [review_id])
    return result[0] if result else None

def get_user_review(book_id, user_id):
    sql = "SELECT id FROM reviews WHERE book_id = ? AND user_id = ?"
    result = db.query(sql, [book_id, user_id])
    return result[0] if result else None

def get_reviews(book_id):
    sql = """SELECT r.id, r.rating, r.content, r.sent_at, r.edited_at,
                    r.user_id, u.username
             FROM reviews r, users u
             WHERE r.user_id = u.id AND r.book_id = ?
             ORDER BY r.id DESC"""
    return db.query(sql, [book_id])

def update_review(review_id, rating, content):
    sql = """UPDATE reviews
             SET rating = ?, content = ?, edited_at = datetime('now')
             WHERE id = ?"""
    db.execute(sql, [rating, content, review_id])

def get_stats(book_id):
    sql = """SELECT COUNT(*) count, ROUND(AVG(rating), 1) average
             FROM reviews
             WHERE book_id = ?"""
    return db.query(sql, [book_id])[0]
