"""Application settings. Replace SECRET_KEY with a random value before public use."""

SECRET_KEY = "a8f5f167f44f4964e6c998dee827110c"

# Input limits, used both in the forms (templates) and in the server-side checks.
USERNAME_MAX_LENGTH = 50
PASSWORD_MIN_LENGTH = 8
PASSWORD_MAX_LENGTH = 100
TITLE_MAX_LENGTH = 200
AUTHOR_MAX_LENGTH = 200
DESCRIPTION_MAX_LENGTH = 5000
REVIEW_MAX_LENGTH = 2000
SEARCH_MAX_LENGTH = 100

# Number of books shown on one page of the front page list.
PAGE_SIZE = 10
