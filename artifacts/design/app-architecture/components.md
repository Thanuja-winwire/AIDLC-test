# Components: Bookmark Manager

Style: three-layer backend (routers -> services -> repositories) over plain `sqlite3`, plus a vanilla JS frontend served as static files by the same process.

| Component | Layer | Responsibility | Covers |
|---|---|---|---|
| BookmarkRouter | API | HTTP endpoints for bookmarks, favorite toggle, listing/search | FR-1,2,3,10,11,12 |
| FolderRouter | API | HTTP endpoints for folders | FR-4,5,6,7 |
| TagRouter | API | Tag list with counts | FR-9 |
| Schemas | API | Pydantic request/response models, URL and name validation | FR-1, NFR-4 |
| BookmarkService | Service | Bookmark rules: URL validation, title default, duplicate warning, tag normalization, folder existence | FR-1,2,3,5,8,10 |
| FolderService | Service | Unique names, rename, delete leaves bookmarks unfiled | FR-4,5,6 |
| TagService | Service | Tag normalization (trim, lowercase), usage counts | FR-8,9 |
| BookmarkRepository | Repository | SQL for bookmarks, bookmark_tags, dynamic filtered query with `LIKE` search | FR-1-3,7,9-12 |
| FolderRepository | Repository | SQL for folders | FR-4-6 |
| TagRepository | Repository | SQL for tags and counts | FR-8,9 |
| Database | Infrastructure | Connection per request, schema init, foreign keys on | NFR-2 |
| StaticFrontend | UI | `index.html`, CSS, ES modules: api client, state/store, views (sidebar, list, bookmark form, toasts) | NFR-5 |
| App | Infrastructure | FastAPI app factory, router wiring, error handlers, static mount, localhost binding | NFR-1 |
