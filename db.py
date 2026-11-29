"""Helper functions for using the SQLite database."""

import sqlite3
from flask import g

def get_connection():
    """Open a connection that enforces foreign keys and returns named columns."""
    con = sqlite3.connect("database.db")
    con.execute("PRAGMA foreign_keys = ON")
    con.row_factory = sqlite3.Row
    return con

def execute(sql, params=()):
    """Run a statement that changes the database and remember the new row id."""
    con = get_connection()
    try:
        result = con.execute(sql, params)
        con.commit()
        g.last_insert_id = result.lastrowid
    finally:
        con.close()

def last_insert_id():
    """Return the id of the row added by the latest execute call."""
    return g.last_insert_id

def query(sql, params=()):
    """Run a SELECT statement and return all result rows."""
    con = get_connection()
    result = con.execute(sql, params).fetchall()
    con.close()
    return result
