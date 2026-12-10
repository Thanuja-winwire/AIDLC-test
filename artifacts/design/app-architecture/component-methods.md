# Component Methods

## Routes (REST JSON)
| Method and path | Purpose | Component |
|---|---|---|
| GET /api/bookmarks?q=&folder_id=&unfiled=&tag=&favorite= | List (newest first), filters combine with AND | BookmarkRouter |
| POST /api/bookmarks | Create; response includes `duplicate: bool` | BookmarkRouter |
| GET /api/bookmarks/{id} | Fetch one | BookmarkRouter |
| PUT /api/bookmarks/{id} | Edit incl. folder_id and tags | BookmarkRouter |
| DELETE /api/bookmarks/{id} | Delete | BookmarkRouter |
| POST /api/bookmarks/{id}/favorite | Toggle favorite (body `{favorite: bool}`) | BookmarkRouter |
| GET /api/folders | List with bookmark counts | FolderRouter |
| POST /api/folders | Create | FolderRouter |
| PUT /api/folders/{id} | Rename | FolderRouter |
| DELETE /api/folders/{id} | Delete; bookmarks become unfiled | FolderRouter |
| GET /api/tags | Tags with usage counts | TagRouter |

## Services
- BookmarkService: `create(data) -> (Bookmark, duplicate)`, `update(id, data)`, `delete(id)`, `get(id)`, `list(filters)`, `set_favorite(id, value)`.
  Rules: URL must be http/https; title defaults to URL; folder_id must exist else 422; tags normalized and de-duplicated.
- FolderService: `list()`, `create(name)`, `rename(id, name)`, `delete(id)`. Rules: trimmed, non-empty, case-insensitive unique name else 409; missing id 404.
- TagService: `normalize(names) -> list[str]`, `list_with_counts()`.

## Repositories
- BookmarkRepository: `insert`, `update`, `delete`, `get`, `find(filters)`, `exists_url(url, exclude_id)`, `replace_tags(id, tag_ids)`.
  `find` builds a parameterized WHERE: `q` matches `LIKE %q%` (escaped) on title, url, description or any tag name; plus folder, unfiled, tag and favorite conditions; `ORDER BY created_at DESC, id DESC`.
- FolderRepository: `all_with_counts`, `get`, `insert`, `rename`, `delete`, `name_exists(name, exclude_id)`.
- TagRepository: `get_or_create(name)`, `all_with_counts`, `tags_for(bookmark_ids)`.
- Database: `get_connection()`, `init_schema()`.

## Frontend modules
`api.js` (fetch wrappers, error mapping), `store.js` (current filters, data), `views/sidebar.js`, `views/list.js`, `views/form.js`, `views/toast.js`, `main.js`. Text is rendered via `textContent` to avoid XSS.
