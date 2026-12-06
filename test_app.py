"""Automated tests for the Bookclub application.

Run with ./test.sh or with the command: python -m unittest -v
Every test uses its own empty database in a temporary folder, so the tests
never touch the real database.db.
"""

import os
import shutil
import sqlite3
import tempfile
import unittest

import app as bookclub
import books

PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
PASSWORD = "testpass1"


class BookclubTestCase(unittest.TestCase):
    """Base class with a fresh database and helper methods for every test."""

    def setUp(self):
        old_dir = os.getcwd()
        temp_dir = tempfile.mkdtemp()
        os.chdir(temp_dir)
        self.addCleanup(shutil.rmtree, temp_dir)
        self.addCleanup(os.chdir, old_dir)

        con = sqlite3.connect("database.db")
        with open(os.path.join(PROJECT_DIR, "schema.sql"), encoding="utf-8") as schema:
            con.executescript(schema.read())
        con.close()

        bookclub.app.config["TESTING"] = True
        self.client = bookclub.app.test_client()

    def new_client(self):
        """Return a second browser session for testing another user."""
        return bookclub.app.test_client()

    def register(self, username, client=None, password=PASSWORD):
        """Create an account and return the response."""
        client = client or self.client
        return client.post("/register", data={"username": username,
                                              "password": password,
                                              "password2": password})

    def login(self, username, client=None):
        """Create an account, log in and return the CSRF token of the session."""
        client = client or self.client
        self.register(username, client)
        client.post("/login", data={"username": username, "password": PASSWORD})
        with client.session_transaction() as session:
            return session["csrf_token"]

    def add_book(self, token, title="The Hobbit", classes=(), client=None):
        """Add a book through the form and return the response."""
        client = client or self.client
        return client.post("/books/new", data={"title": title,
                                               "author": "J. R. R. Tolkien",
                                               "description": "",
                                               "classes": list(classes),
                                               "csrf_token": token})

    def query(self, sql):
        """Run a SELECT in the test database and return the rows."""
        con = sqlite3.connect("database.db")
        rows = con.execute(sql).fetchall()
        con.close()
        return rows

    def page(self, url, client=None):
        """Return the HTML of a page."""
        client = client or self.client
        return client.get(url).get_data(as_text=True)


class UserTests(BookclubTestCase):
    """Registration, logging in and logging out."""

    def test_register_and_login(self):
        """A new user can register and log in."""
        response = self.register("alice")
        self.assertEqual(response.status_code, 302)
        response = self.client.post("/login", data={"username": "alice",
                                                    "password": PASSWORD})
        self.assertEqual(response.status_code, 302)
        self.assertIn("Log out (alice)", self.page("/"))

    def test_short_password_is_rejected(self):
        """A password shorter than 8 characters is not accepted."""
        html = self.register("alice", password="short").get_data(as_text=True)
        self.assertIn("at least 8 characters", html)
        self.assertEqual(self.query("SELECT id FROM users"), [])

    def test_passwords_must_match(self):
        """The password must be typed the same way twice."""
        response = self.client.post("/register", data={"username": "alice",
                                                       "password": PASSWORD,
                                                       "password2": "other1234"})
        self.assertIn("do not match", response.get_data(as_text=True))
        self.assertEqual(self.query("SELECT id FROM users"), [])

    def test_username_must_be_unique(self):
        """Two users cannot have the same username."""
        self.register("alice")
        html = self.register("alice").get_data(as_text=True)
        self.assertIn("already taken", html)
        self.assertEqual(self.query("SELECT COUNT(*) FROM users"), [(1,)])

    def test_wrong_password(self):
        """Logging in with a wrong password fails."""
        self.register("alice")
        response = self.client.post("/login", data={"username": "alice",
                                                    "password": "wrongpass"})
        self.assertIn("wrong username or password", response.get_data(as_text=True))

    def test_logout(self):
        """After logging out the user cannot add books."""
        self.login("alice")
        self.client.get("/logout")
        self.assertEqual(self.client.get("/books/new").status_code, 403)


class BookTests(BookclubTestCase):
    """Adding, editing and deleting books."""

    def test_add_book_with_classes(self):
        """An added book is shown with its classifications."""
        token = self.login("alice")
        response = self.add_book(token, classes=["2", "8"])
        self.assertEqual(response.status_code, 302)
        html = self.page("/books/1")
        self.assertIn("The Hobbit", html)
        self.assertIn("Fantasy", html)
        self.assertIn("Paperback", html)
        self.assertIn("The Hobbit", self.page("/"))

    def test_adding_requires_login(self):
        """A visitor who is not logged in cannot add books."""
        self.assertEqual(self.client.get("/books/new").status_code, 403)
        self.assertEqual(self.add_book("").status_code, 403)

    def test_adding_requires_csrf_token(self):
        """A form sent without the correct CSRF token is rejected."""
        self.login("alice")
        self.assertEqual(self.add_book("wrong-token").status_code, 403)
        self.assertEqual(self.query("SELECT id FROM books"), [])

    def test_blank_title_keeps_form_values(self):
        """A blank title shows an error and keeps the typed values."""
        token = self.login("alice")
        response = self.client.post("/books/new", data={"title": "   ",
                                                        "author": "Tolkien",
                                                        "description": "typed",
                                                        "classes": ["3"],
                                                        "csrf_token": token})
        html = response.get_data(as_text=True)
        self.assertIn("title and author are required", html)
        self.assertIn('value="Tolkien"', html)
        self.assertIn("typed</textarea>", html)
        self.assertIn('value="3" checked', html)
        self.assertEqual(self.query("SELECT id FROM books"), [])

    def test_invalid_input_is_rejected(self):
        """Too long titles and classes that do not exist are rejected."""
        token = self.login("alice")
        self.assertEqual(self.add_book(token, title="x" * 201).status_code, 403)
        self.assertEqual(self.add_book(token, classes=["999"]).status_code, 403)
        self.assertEqual(self.query("SELECT id FROM books"), [])

    def test_edit_book(self):
        """The owner can change a book's details and classifications."""
        token = self.login("alice")
        self.add_book(token, classes=["2"])
        self.client.post("/books/1/edit", data={"title": "New title",
                                                "author": "New author",
                                                "description": "",
                                                "classes": ["5"],
                                                "csrf_token": token})
        html = self.page("/books/1")
        self.assertIn("New title", html)
        self.assertIn("Romance", html)
        self.assertNotIn("Fantasy", html)

    def test_edit_with_blank_title_keeps_form_values(self):
        """A blank title in the edit form keeps the typed values and saves nothing."""
        token = self.login("alice")
        self.add_book(token)
        response = self.client.post("/books/1/edit", data={"title": " ",
                                                           "author": "Changed",
                                                           "description": "",
                                                           "classes": ["4"],
                                                           "csrf_token": token})
        html = response.get_data(as_text=True)
        self.assertIn("title and author are required", html)
        self.assertIn('value="Changed"', html)
        self.assertIn('value="4" checked', html)
        self.assertEqual(self.query("SELECT title FROM books"), [("The Hobbit",)])

    def test_other_user_cannot_edit_or_delete(self):
        """Only the user who added a book can edit or delete it."""
        token = self.login("alice")
        self.add_book(token)
        bob = self.new_client()
        bob_token = self.login("bob", bob)
        self.assertEqual(bob.get("/books/1/edit").status_code, 403)
        response = bob.post("/books/1/delete", data={"continue": "1",
                                                     "csrf_token": bob_token})
        self.assertEqual(response.status_code, 403)
        self.assertEqual(self.query("SELECT id FROM books"), [(1,)])

    def test_delete_book_with_reviews(self):
        """Deleting a book also deletes its reviews and classifications."""
        token = self.login("alice")
        self.add_book(token, classes=["1"])
        bob = self.new_client()
        bob_token = self.login("bob", bob)
        bob.post("/new_review", data={"book_id": "1", "rating": "4",
                                      "content": "", "csrf_token": bob_token})
        self.client.post("/books/1/delete", data={"continue": "1", "csrf_token": token})
        self.assertEqual(self.query("SELECT id FROM books"), [])
        self.assertEqual(self.query("SELECT id FROM reviews"), [])
        self.assertEqual(self.query("SELECT id FROM book_classes"), [])
        self.assertEqual(self.client.get("/books/1").status_code, 404)

    def test_failed_save_saves_nothing(self):
        """If saving a classification fails, the book is not saved either."""
        self.register("alice")
        with bookclub.app.app_context():
            with self.assertRaises(sqlite3.IntegrityError):
                books.add_book("Broken", "Author", "", 1, [2, 999])
        self.assertEqual(self.query("SELECT id FROM books"), [])
        self.assertEqual(self.query("SELECT id FROM book_classes"), [])

    def test_failed_update_changes_nothing(self):
        """If saving a classification fails during an edit, nothing is changed."""
        token = self.login("alice")
        self.add_book(token, classes=["2"])
        with bookclub.app.app_context():
            with self.assertRaises(sqlite3.IntegrityError):
                books.update_book(1, "Changed", "Changed", "", [3, 999])
        self.assertEqual(self.query("SELECT title FROM books"), [("The Hobbit",)])
        self.assertEqual(self.query("SELECT class_id FROM book_classes"), [(2,)])


class BrowsingTests(BookclubTestCase):
    """Front page, search, pagination, user pages and error pages."""

    def test_search(self):
        """Search finds books by title and author."""
        token = self.login("alice")
        self.add_book(token, title="The Hobbit")
        self.add_book(token, title="Dune")
        html = self.page("/?query=hobbit")
        self.assertIn("The Hobbit", html)
        self.assertNotIn("Dune", html)
        self.assertIn("Dune", self.page("/?query=tolkien"))
        self.assertIn("No results", self.page("/?query=nothing"))

    def test_pagination(self):
        """The front page shows 10 books per page."""
        token = self.login("alice")
        for i in range(12):
            self.add_book(token, title=f"Book {i}")
        first = self.page("/")
        self.assertIn("Page 1/2", first)
        self.assertIn("Book 11", first)
        self.assertNotIn("Book 1<", first)
        self.assertIn("Book 0", self.page("/?page=2"))
        self.assertEqual(self.client.get("/?page=99").status_code, 302)

    def test_user_page(self):
        """The user page shows statistics and the user's books."""
        token = self.login("alice")
        self.add_book(token)
        html = self.page("/users/1")
        self.assertIn("User alice", html)
        self.assertIn("Books added: 1", html)
        self.assertIn("The Hobbit", html)

    def test_browsing_without_login(self):
        """Visitors can browse books without logging in."""
        token = self.login("alice")
        self.add_book(token)
        visitor = self.new_client()
        self.assertIn("The Hobbit", self.page("/", visitor))
        self.assertEqual(visitor.get("/books/1").status_code, 200)

    def test_html_is_escaped_and_line_breaks_shown(self):
        """User text cannot inject HTML, and line breaks become <br /> tags."""
        token = self.login("alice")
        self.client.post("/books/new", data={"title": "<b>Bold</b>",
                                             "author": "A",
                                             "description": "one\ntwo",
                                             "csrf_token": token})
        html = self.page("/books/1")
        self.assertIn("&lt;b&gt;Bold&lt;/b&gt;", html)
        self.assertNotIn("<b>Bold</b>", html)
        self.assertIn("one<br />two", html)

    def test_missing_pages_give_404(self):
        """Pages that do not exist give a friendly 404 page."""
        for url in ["/books/999", "/users/999", "/nothing"]:
            response = self.client.get(url)
            self.assertEqual(response.status_code, 404)
            self.assertIn("Page not found", response.get_data(as_text=True))


class ReviewTests(BookclubTestCase):
    """Writing and editing reviews."""

    def setUp(self):
        super().setUp()
        owner_token = self.login("alice")
        self.add_book(owner_token)
        self.reviewer = self.new_client()
        self.token = self.login("bob", self.reviewer)

    def review(self, rating, content="", book_id="1"):
        """Send a review as bob and return the response."""
        return self.reviewer.post("/new_review", data={"book_id": book_id,
                                                       "rating": rating,
                                                       "content": content,
                                                       "csrf_token": self.token})

    def test_add_review_and_average(self):
        """A review and the average rating are shown on the book page."""
        self.review("4", "Great <i>book</i>\nSecond line")
        html = self.page("/books/1")
        self.assertIn("4/5", html)
        self.assertIn("Great &lt;i&gt;book&lt;/i&gt;<br />Second line", html)
        self.assertNotIn("<i>book</i>", html)
        self.assertIn("Average rating: 4.0 / 5", html)

    def test_only_one_review_per_book(self):
        """A user can review a book only once."""
        self.review("4")
        response = self.review("2")
        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.query("SELECT rating FROM reviews"), [(4,)])

    def test_invalid_reviews_are_rejected(self):
        """Ratings outside 1-5, too long comments and missing books are rejected."""
        self.assertEqual(self.review("6").status_code, 403)
        self.assertEqual(self.review("0").status_code, 403)
        self.assertEqual(self.review("3", "x" * 2001).status_code, 403)
        self.assertEqual(self.review("3", book_id="999").status_code, 404)
        self.assertEqual(self.query("SELECT id FROM reviews"), [])

    def test_edit_review(self):
        """The writer can edit a review, and the edit time is shown."""
        self.review("4", "First")
        self.reviewer.post("/reviews/1/edit", data={"rating": "2",
                                                   "content": "Changed my mind",
                                                   "csrf_token": self.token})
        html = self.page("/books/1")
        self.assertIn("Changed my mind", html)
        self.assertIn("edited", html)

    def test_other_user_cannot_edit_review(self):
        """Only the writer of a review can edit it."""
        self.review("4")
        self.assertEqual(self.client.get("/reviews/1/edit").status_code, 403)


if __name__ == "__main__":
    unittest.main()
