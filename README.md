# Book Catalogue

A FastAPI + SQLite service for managing a library's books.

## Setup
```
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
npm install                 # only needed to run the web interface tests
```

## Run
```
uvicorn app.main:app --reload --port 8000
```
The database file is `books.db` in this folder; set `BOOKS_DB` to use another path.

## Web interface
Open `http://localhost:8000/` once the server is running. The page (`app/static/index.html`, `styles.css`, `app.js`) lets you search, add, edit and delete books, and borrow or return them. It needs the `/api/books` endpoints below.

## Test
```
pytest          # API tests
npm test        # web interface tests (vitest + jsdom)
```

## Endpoints
Book = `{id, title, author, genre, publication_date, borrowed, availability, borrower_name, due_date}`. Dates are ISO `YYYY-MM-DD`. Errors are `{detail}`.

| Method | Path | Body | Result |
|---|---|---|---|
| GET | `/api/books` | | 200 list of books |
| POST | `/api/books` | `{title, author, genre, publication_date}` | 201 book, 422 on invalid input |
| GET | `/api/books/{id}` | | 200 book, 404 |
| PUT | `/api/books/{id}` | `{title, author, genre, publication_date}` | 200 book, 404, 422 |
| DELETE | `/api/books/{id}` | | 204, 404 |

Validation: all four fields are required; text is trimmed; title and author up to 200 characters, genre up to 100.
