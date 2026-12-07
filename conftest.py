"""Pytest bootstrap: make `app` importable and keep import-time DB out of the code root."""
import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
os.environ.setdefault("BOOKS_DB", os.path.join(tempfile.gettempdir(), "books-import-test.db"))
