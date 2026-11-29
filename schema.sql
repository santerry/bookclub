CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    username TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL
);

CREATE TABLE books (
    id INTEGER PRIMARY KEY,
    user_id INTEGER REFERENCES users,
    title TEXT NOT NULL,
    author TEXT NOT NULL,
    description TEXT
);

CREATE TABLE classes (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    value TEXT NOT NULL,
    UNIQUE (title, value)
);

CREATE TABLE book_classes (
    id INTEGER PRIMARY KEY,
    book_id INTEGER NOT NULL REFERENCES books ON DELETE CASCADE,
    class_id INTEGER NOT NULL REFERENCES classes,
    UNIQUE (book_id, class_id)
);

CREATE TABLE reviews (
    id INTEGER PRIMARY KEY,
    book_id INTEGER NOT NULL REFERENCES books ON DELETE CASCADE,
    user_id INTEGER NOT NULL REFERENCES users,
    rating INTEGER NOT NULL CHECK (rating BETWEEN 1 AND 5),
    content TEXT,
    sent_at TEXT NOT NULL
);

CREATE INDEX idx_user_books ON books (user_id);
CREATE INDEX idx_book_reviews ON reviews (book_id);
CREATE INDEX idx_user_reviews ON reviews (user_id);

INSERT INTO classes (title, value) VALUES ('Genre', 'Fiction');
INSERT INTO classes (title, value) VALUES ('Genre', 'Fantasy');
INSERT INTO classes (title, value) VALUES ('Genre', 'Science fiction');
INSERT INTO classes (title, value) VALUES ('Genre', 'Mystery and thriller');
INSERT INTO classes (title, value) VALUES ('Genre', 'Romance');
INSERT INTO classes (title, value) VALUES ('Genre', 'Non-fiction');
INSERT INTO classes (title, value) VALUES ('Genre', 'Biography');
INSERT INTO classes (title, value) VALUES ('Format', 'Paperback');
INSERT INTO classes (title, value) VALUES ('Format', 'Hardcover');
INSERT INTO classes (title, value) VALUES ('Format', 'E-book');
INSERT INTO classes (title, value) VALUES ('Format', 'Audiobook');
