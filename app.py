"""Bookclub web application: the page handlers."""

import math
import secrets
import markupsafe
from flask import (Flask, render_template, request, redirect, session, abort,
                   flash, url_for)
import config
import books
import reviews
import users

app = Flask(__name__)
app.secret_key = config.SECRET_KEY

@app.context_processor
def add_limits():
    """Make the input limits from config.py available in every template."""
    limits = {
        "username": config.USERNAME_MAX_LENGTH,
        "password_min": config.PASSWORD_MIN_LENGTH,
        "password": config.PASSWORD_MAX_LENGTH,
        "title": config.TITLE_MAX_LENGTH,
        "author": config.AUTHOR_MAX_LENGTH,
        "description": config.DESCRIPTION_MAX_LENGTH,
        "review": config.REVIEW_MAX_LENGTH,
        "search": config.SEARCH_MAX_LENGTH,
    }
    return {"limits": limits}

def require_login():
    """Stop the request with 403 unless a user is logged in."""
    if "user_id" not in session:
        abort(403)

def check_csrf():
    """Stop the request with 403 unless the form's CSRF token matches the session."""
    if "csrf_token" not in session:
        abort(403)
    if request.form.get("csrf_token") != session["csrf_token"]:
        abort(403)

def get_book_or_404(book_id):
    """Return the book, or stop the request with 404 if it does not exist."""
    book = books.get_book(book_id)
    if not book:
        abort(404)
    return book

def get_own_book(book_id):
    """Return the book if the logged-in user added it, otherwise stop with 403 or 404."""
    require_login()
    book = get_book_or_404(book_id)
    if book["user_id"] != session["user_id"]:
        abort(403)
    return book

def get_own_review(review_id):
    """Return the review if the logged-in user wrote it, otherwise stop with 403 or 404."""
    require_login()
    review = reviews.get_review(review_id)
    if not review:
        abort(404)
    if review["user_id"] != session["user_id"]:
        abort(403)
    return review

def get_selected_classes():
    """Read the chosen class ids from the form and check that they exist."""
    valid_ids = books.get_class_ids()
    selected = set()
    for value in request.form.getlist("classes"):
        if not value.isdecimal() or len(value) > 9 or int(value) not in valid_ids:
            abort(403)
        selected.add(int(value))
    return sorted(selected)

def get_book_input():
    """Read and validate the book form; return title, author, description and class ids."""
    title = request.form["title"].strip()
    author = request.form["author"].strip()
    description = request.form["description"].strip()
    selected = get_selected_classes()

    if (len(title) > config.TITLE_MAX_LENGTH
            or len(author) > config.AUTHOR_MAX_LENGTH
            or len(description) > config.DESCRIPTION_MAX_LENGTH):
        abort(403)

    return title, author, description, selected

def get_review_input():
    """Read and validate the rating and comment from the review form."""
    rating = request.form.get("rating", "")
    if not rating.isdecimal() or len(rating) > 1 or int(rating) not in range(1, 6):
        abort(403)

    content = request.form.get("content", "").strip()
    if len(content) > config.REVIEW_MAX_LENGTH:
        abort(403)

    return int(rating), content

@app.template_filter()
def show_lines(content):
    """Template filter: escape HTML and show line breaks as <br /> tags."""
    content = str(markupsafe.escape(content))
    content = content.replace("\n", "<br />")
    return markupsafe.Markup(content)

@app.route("/")
def index():
    """Show the paginated list of books and handle searching."""
    search_query = request.args.get("query")
    page = request.args.get("page", 1, type=int)
    page_size = config.PAGE_SIZE

    book_count = books.get_book_count(search_query)
    page_count = max(math.ceil(book_count / page_size), 1)

    if page < 1:
        return redirect(url_for("index", page=1, query=search_query))
    if page > page_count:
        return redirect(url_for("index", page=page_count, query=search_query))

    book_list = books.get_books(search_query, page, page_size)
    return render_template("index.html", books=book_list, query=search_query,
                           page=page, page_count=page_count)

@app.route("/books/<int:book_id>")
def show_book(book_id):
    """Show a book's page with its reviews."""
    book = get_book_or_404(book_id)
    classes = books.get_book_classes(book_id)
    book_reviews = reviews.get_reviews(book_id)
    stats = reviews.get_stats(book_id)
    own_review = None
    if "user_id" in session:
        own_review = reviews.get_user_review(book_id, session["user_id"])
    return render_template("show_book.html", book=book, classes=classes,
                           reviews=book_reviews, stats=stats, own_review=own_review)

@app.route("/users/<int:user_id>")
def show_user(user_id):
    """Show a user's page with statistics and their books."""
    user = users.get_user(user_id)
    if not user:
        abort(404)
    user_books = users.get_books(user_id)
    return render_template("user.html", user=user, books=user_books)

@app.route("/register", methods=["GET", "POST"])
def register():
    """Show the registration form and create a new account."""
    if request.method == "GET":
        return render_template("register.html", filled={})

    username = request.form["username"].strip()
    password = request.form["password"]
    password2 = request.form.get("password2", "")

    if (len(username) > config.USERNAME_MAX_LENGTH
            or len(password) > config.PASSWORD_MAX_LENGTH
            or len(password2) > config.PASSWORD_MAX_LENGTH):
        abort(403)

    if not username or not password.strip():
        flash("ERROR: username and password cannot be empty")
        return render_template("register.html", filled={"username": username})

    if len(password) < config.PASSWORD_MIN_LENGTH:
        flash("ERROR: the password must be at least "
              + str(config.PASSWORD_MIN_LENGTH) + " characters long")
        return render_template("register.html", filled={"username": username})

    if password != password2:
        flash("ERROR: the passwords do not match")
        return render_template("register.html", filled={"username": username})

    if users.create_user(username, password):
        flash("Account created, you can now log in")
        return redirect("/login")

    flash("ERROR: username is already taken")
    return render_template("register.html", filled={"username": username})

@app.route("/login", methods=["GET", "POST"])
def login():
    """Show the login form and log the user in."""
    if request.method == "GET":
        return render_template("login.html", filled={})

    username = request.form["username"].strip()
    password = request.form["password"]

    user_id = users.check_login(username, password)
    if user_id:
        session["user_id"] = user_id
        session["username"] = username
        session["csrf_token"] = secrets.token_hex(16)
        return redirect("/")

    flash("ERROR: wrong username or password")
    return render_template("login.html", filled={"username": username})

@app.route("/logout")
def logout():
    """Log the user out."""
    session.clear()
    return redirect("/")

@app.route("/books/new", methods=["GET", "POST"])
def new_book():
    """Show the form for adding a book and save the new book."""
    require_login()

    if request.method == "GET":
        all_classes = books.get_all_classes()
        return render_template("new_book.html", filled={},
                               all_classes=all_classes, selected=[])

    check_csrf()

    title, author, description, selected = get_book_input()

    if not title or not author:
        flash("ERROR: title and author are required")
        filled = {"title": title, "author": author, "description": description}
        all_classes = books.get_all_classes()
        return render_template("new_book.html", filled=filled,
                               all_classes=all_classes, selected=selected)

    user_id = session["user_id"]
    book_id = books.add_book(title, author, description, user_id, selected)
    flash("Book added")
    return redirect("/books/" + str(book_id))

@app.route("/books/<int:book_id>/edit", methods=["GET", "POST"])
def edit_book(book_id):
    """Show the form for editing a book and save the changes (owner only)."""
    book = get_own_book(book_id)

    if request.method == "GET":
        all_classes = books.get_all_classes()
        selected = books.get_book_class_ids(book_id)
        return render_template("edit_book.html", book=book,
                               all_classes=all_classes, selected=selected)

    check_csrf()

    title, author, description, selected = get_book_input()

    if not title or not author:
        flash("ERROR: title and author are required")
        filled = {"id": book_id, "title": title, "author": author,
                  "description": description}
        all_classes = books.get_all_classes()
        return render_template("edit_book.html", book=filled,
                               all_classes=all_classes, selected=selected)

    books.update_book(book_id, title, author, description, selected)
    flash("Book updated")
    return redirect("/books/" + str(book_id))

@app.route("/books/<int:book_id>/delete", methods=["GET", "POST"])
def delete_book(book_id):
    """Ask for confirmation and delete a book (owner only)."""
    book = get_own_book(book_id)

    if request.method == "GET":
        return render_template("remove_book.html", book=book)

    check_csrf()

    if "continue" in request.form:
        books.remove_book(book_id)
        flash("Book deleted")
    return redirect("/")

@app.route("/new_review", methods=["POST"])
def new_review():
    """Add a review to a book."""
    require_login()
    check_csrf()

    book_id = request.form.get("book_id", "")
    if not book_id.isdecimal() or len(book_id) > 9:
        abort(403)
    book_id = int(book_id)
    get_book_or_404(book_id)

    rating, content = get_review_input()

    if reviews.add_review(book_id, session["user_id"], rating, content):
        flash("Review added")
    else:
        flash("ERROR: you have already reviewed this book")
    return redirect("/books/" + str(book_id))

@app.route("/reviews/<int:review_id>/edit", methods=["GET", "POST"])
def edit_review(review_id):
    """Show the form for editing a review and save the changes (author only)."""
    review = get_own_review(review_id)

    if request.method == "GET":
        return render_template("edit_review.html", review=review)

    check_csrf()

    rating, content = get_review_input()

    if rating == review["rating"] and content == review["content"]:
        flash("No changes were made")
    else:
        reviews.update_review(review_id, rating, content)
        flash("Review updated")
    return redirect("/books/" + str(review["book_id"]))

@app.errorhandler(403)
def forbidden(_error):
    """Show a friendly page for 403 errors."""
    message = "You do not have permission to do that. You may need to log in."
    return render_template("error.html", title="Access denied", message=message), 403

@app.errorhandler(404)
def not_found(_error):
    """Show a friendly page for 404 errors."""
    message = "The page you are looking for does not exist. It may have been removed."
    return render_template("error.html", title="Page not found", message=message), 404
