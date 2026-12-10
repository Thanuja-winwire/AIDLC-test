# Business Rules: bookmark-manager

## Bookmarks
- BR-B1: URL is required, trimmed, scheme must be http or https, must have a host, max 2048 chars.
- BR-B2: Title is optional, trimmed, max 200 chars; empty -> defaults to the URL.
- BR-B3: Description is optional, max 2000 chars.
- BR-B4: Duplicate URL = exact string match after trimming. Duplicates are allowed; the response carries a warning and the UI shows it.
- BR-B5: Lists are ordered newest first (created_at desc, id desc).
- BR-B6: A bookmark has at most one folder (nullable).

## Folders
- BR-F1: Name is trimmed, 1-50 chars.
- BR-F2: Names are unique, compared case-insensitively.
- BR-F3: Deleting a folder unfiles its bookmarks; bookmarks are never deleted by it.
- BR-F4: Assigning a non-existent folder is a validation error.
- BR-F5: Folders are flat.

## Tags
- BR-T1: Trimmed and stored lowercase.
- BR-T2: 1-30 chars; allowed: letters, digits, hyphen, underscore, space.
- BR-T3: At most 10 distinct tags per bookmark; duplicates after normalization are collapsed.
- BR-T4: Tags are created on first use.
- BR-T5: Tags are kept when unused (count 0); they are not auto-deleted.
- BR-T6: Tag filter accepts a single tag at a time.

## Search and Filters
- BR-S1: Search text is one case-insensitive substring over title, URL, description and tag names. `%`, `_` and escape characters are matched literally.
- BR-S2: Search, folder, tag and favorites filters combine with AND.
- BR-S3: Empty or whitespace-only search is ignored.

## Favorites
- BR-V1: Favorite is a boolean, default false.

## Security and Display
- BR-X1: All user text is treated as data: parameterized queries only, and rendered as text, never as HTML (NFR-4).
- BR-X2: Link URLs open with `rel="noopener noreferrer"` in a new tab.
