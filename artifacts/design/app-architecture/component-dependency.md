# Component Dependencies

## Matrix (row depends on column)
| | Schemas | Services | Repositories | Database |
|---|---|---|---|---|
| Routers | yes | yes | no | no |
| Services | no | peers | yes | no |
| Repositories | no | no | no | yes |
| StaticFrontend | no | no | no | no (HTTP only) |

Rules: dependencies point downward only; routers never touch SQL; repositories hold all SQL.

## Data flow
```
Browser (JS) --HTTP/JSON--> Router --> Service --> Repository --> SQLite
```

## Data model (summary)
- folders(id, name UNIQUE COLLATE NOCASE, created_at)
- bookmarks(id, url, title, description, folder_id NULL FK ON DELETE SET NULL, is_favorite, created_at, updated_at)
- tags(id, name UNIQUE COLLATE NOCASE)
- bookmark_tags(bookmark_id FK ON DELETE CASCADE, tag_id FK, PK both)
Indexes: bookmarks(created_at), bookmarks(folder_id), bookmarks(is_favorite), bookmark_tags(tag_id).
