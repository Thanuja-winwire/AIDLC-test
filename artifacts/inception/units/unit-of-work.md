# Units of Work

## Unit 1: bookmark-manager (single unit)
A single deployable service: a Python REST API with SQLite persistence that also serves a responsive web frontend.

### Logical modules
| Module | Responsibility |
|---|---|
| Bookmarks | Create, edit, delete, list (newest first), favorites, duplicate warning |
| Folders | Create, rename, delete (bookmarks become unfiled), unique names |
| Tags | Case-insensitive tags, created on first use, usage counts |
| Search and filters | Partial case-insensitive search over title, URL, description and tags, combined with folder, tag and favorites filters |
| Web UI | Responsive frontend served by the same process |

### Code organization (greenfield)
Everything lives in one project under `code/`: backend application package, static frontend assets served by the backend, and a `tests/` directory. One manifest and one run command.
