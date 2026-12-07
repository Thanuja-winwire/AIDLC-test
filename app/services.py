"""Book Service: business logic between the API and the repository."""
from app import models
from app.schemas import BookIn, BookOut


class NotFound(Exception):
    """Raised when a book id does not exist."""

    def __init__(self, book_id: int):
        super().__init__(f"Book {book_id} not found")
        self.book_id = book_id


def _to_out(row: dict) -> BookOut:
    return BookOut(
        **row,
        availability="Borrowed" if row["borrowed"] else "Available",
    )


def _data(payload: BookIn) -> dict:
    return {
        "title": payload.title,
        "author": payload.author,
        "genre": payload.genre,
        "publication_date": payload.publication_date.isoformat(),
    }


def list_books() -> list[BookOut]:
    return [_to_out(r) for r in models.list_books()]


def get_book(book_id: int) -> BookOut:
    row = models.get_book(book_id)
    if row is None:
        raise NotFound(book_id)
    return _to_out(row)


def add_book(payload: BookIn) -> BookOut:
    return _to_out(models.create_book(_data(payload)))


def edit_book(book_id: int, payload: BookIn) -> BookOut:
    row = models.update_book(book_id, _data(payload))
    if row is None:
        raise NotFound(book_id)
    return _to_out(row)


def remove_book(book_id: int) -> None:
    if not models.delete_book(book_id):
        raise NotFound(book_id)
