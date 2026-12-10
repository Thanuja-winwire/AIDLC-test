# Unit Dependencies

| Unit | Depends on | Depended on by |
|---|---|---|
| bookmark-manager | None (embedded SQLite, no external services) | None |

There is a single unit, so there are no inter-unit dependencies or shared contracts. Internal module dependencies: Search and filters use Bookmarks, Folders and Tags; the Web UI calls the REST API of the same unit.
