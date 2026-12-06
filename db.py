"""Helper functions for using the SQLite database."""

import sqlite3
from flask import g

# Placeholder for execute_all: replaced with the id of the row added by the first statement.
NEW_ID = object()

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

def execute_all(statements):
    """Run several statements in one transaction: either all are saved or none.

    statements is a list of (sql, params) pairs. If params contain NEW_ID, it is
    replaced with the id of the row added by the first statement, which is also
    returned.
    """
    con = get_connection()
    try:
        first_sql, first_params = statements[0]
        new_id = con.execute(first_sql, first_params).lastrowid
        for sql, params in statements[1:]:
            params = [new_id if param is NEW_ID else param for param in params]
            con.execute(sql, params)
        con.commit()
    finally:
        con.close()
    return new_id

def last_insert_id():
    """Return the id of the row added by the latest execute call."""
    return g.last_insert_id

def query(sql, params=()):
    """Run a SELECT statement and return all result rows."""
    con = get_connection()
    result = con.execute(sql, params).fetchall()
    con.close()
    return result
