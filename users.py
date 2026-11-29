"""Database functions for users and logging in."""

import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
import db

def create_user(username, password):
    """Add a user with a hashed password; return False if the name is taken."""
    password_hash = generate_password_hash(password)
    try:
        sql = "INSERT INTO users (username, password_hash) VALUES (?, ?)"
        db.execute(sql, [username, password_hash])
    except sqlite3.IntegrityError:
        return False
    return True

def check_login(username, password):
    """Return the user's id if the username and password are correct, else None."""
    sql = "SELECT id, password_hash FROM users WHERE username = ?"
    result = db.query(sql, [username])
    if not result:
        return None
    user = result[0]
    if check_password_hash(user["password_hash"], password):
        return user["id"]
    return None

def get_user(user_id):
    """Return a user's name and statistics, or None if the user does not exist."""
    sql = """SELECT id,
                    username,
                    (SELECT COUNT(*) FROM books WHERE user_id = users.id) book_count,
                    (SELECT COUNT(*) FROM reviews WHERE user_id = users.id) review_count
             FROM users
             WHERE id = ?"""
    result = db.query(sql, [user_id])
    return result[0] if result else None

def get_books(user_id):
    """Return the books added by the user, newest first."""
    sql = """SELECT id, title, author
             FROM books
             WHERE user_id = ?
             ORDER BY id DESC"""
    return db.query(sql, [user_id])
