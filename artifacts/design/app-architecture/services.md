# Services

| Service | Orchestrates | Transaction boundary | Errors raised |
|---|---|---|---|
| BookmarkService | BookmarkRepository, FolderRepository (folder check), TagService + TagRepository | One transaction per create/update (bookmark row + tag links) | NotFound (404), ValidationError (422) |
| FolderService | FolderRepository | One transaction; delete sets `folder_id` NULL via `ON DELETE SET NULL` | NotFound (404), Conflict (409) |
| TagService | TagRepository | Read-only counts; normalization is pure | none |

Error handling: domain exceptions are mapped to JSON `{detail}` responses by handlers in App. Unreferenced tags are left in place but only tags with count > 0 are returned by the tag list.
