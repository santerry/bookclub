"""Database functions for book reviews."""

import sqlite3
import db

def add_review(book_id, user_id, rating, content):
    """Add a review; return False if the user has already reviewed the book."""
    sql = """INSERT INTO reviews (book_id, user_id, rating, content, sent_at)
             VALUES (?, ?, ?, ?, datetime('now', 'localtime'))"""
    try:
        db.execute(sql, [book_id, user_id, rating, content])
    except sqlite3.IntegrityError:
        return False
    return True

def get_review(review_id):
    """Return one review, or None if it does not exist."""
    sql = "SELECT id, book_id, user_id, rating, content FROM reviews WHERE id = ?"
    result = db.query(sql, [review_id])
    return result[0] if result else None

def get_user_review(book_id, user_id):
    """Return the user's review of a book, or None."""
    sql = "SELECT id FROM reviews WHERE book_id = ? AND user_id = ?"
    result = db.query(sql, [book_id, user_id])
    return result[0] if result else None

def get_reviews(book_id):
    """Return all reviews of a book, newest first."""
    sql = """SELECT r.id, r.rating, r.content, r.sent_at, r.edited_at,
                    r.user_id, u.username
             FROM reviews r, users u
             WHERE r.user_id = u.id AND r.book_id = ?
             ORDER BY r.id DESC"""
    return db.query(sql, [book_id])

def update_review(review_id, rating, content):
    """Change a review's rating and comment and record the edit time."""
    sql = """UPDATE reviews
             SET rating = ?, content = ?, edited_at = datetime('now', 'localtime')
             WHERE id = ?"""
    db.execute(sql, [rating, content, review_id])

def get_stats(book_id):
    """Return the number of reviews of a book and the average rating."""
    sql = """SELECT COUNT(*) count, ROUND(AVG(rating), 1) average
             FROM reviews
             WHERE book_id = ?"""
    return db.query(sql, [book_id])[0]
