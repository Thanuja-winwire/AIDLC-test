# Domain Entities: bookmark-manager

## Bookmark
| Field | Type | Notes |
|---|---|---|
| id | integer | identity |
| url | text | required, http/https, max 2048 |
| title | text | max 200, defaults to url |
| description | text | optional, max 2000 |
| is_favorite | boolean | default false |
| folder_id | integer or null | reference to Folder |
| created_at, updated_at | timestamp (UTC) | |

## Folder
| Field | Type | Notes |
|---|---|---|
| id | integer | identity |
| name | text | 1-50, unique case-insensitively |
| created_at | timestamp | |

Derived: bookmark_count.

## Tag
| Field | Type | Notes |
|---|---|---|
| id | integer | identity |
| name | text | lowercase, 1-30, unique |

Derived: usage_count.

## BookmarkTag (association)
bookmark_id, tag_id; unique pair. Removed when the bookmark is deleted.

## Relationships
- Folder 1 --- 0..* Bookmark (optional; deleting a folder sets bookmark.folder_id to null).
- Bookmark *** --- *** Tag, via BookmarkTag.

## Value Objects
- BookmarkFilter: q, folder (id or "unfiled"), tag, favorites.
- DuplicateWarning: flag plus ids of existing bookmarks with the same URL.
