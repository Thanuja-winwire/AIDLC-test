# Business Logic Model: bookmark-manager

Technology-agnostic flows. Covers US-1..US-8 (FR-1..FR-12).

## 1. Create Bookmark (FR-1, FR-8)
1. Trim url, title, description. Validate url (BR-B1). Title empty -> title = url.
2. Validate folder_id if provided (must exist) (BR-F4).
3. Normalize and validate tags (BR-T1..T4); dedupe.
4. Check duplicate: any existing bookmark with identical trimmed url -> `duplicate_warning = true` plus ids of matches. Creation still succeeds (BR-B4).
5. Persist bookmark (favorite = false, created_at = updated_at = now); create missing tags; link tags.
6. Return the bookmark with folder and tags, and the duplicate warning.

## 2. Update Bookmark (FR-2, FR-5, FR-8)
1. Bookmark must exist, otherwise not-found.
2. Apply the same validation as create to supplied fields. Tag list, when supplied, replaces the full set. folder_id may be null (unfile).
3. Set updated_at = now. Duplicate check excludes the bookmark itself.

## 3. Delete Bookmark (FR-2)
Remove the bookmark and its tag links. Tags remain even with count 0 (BR-T5).

## 4. List / Search Bookmarks (FR-3, 7, 9, 10, 11, 12)
Inputs (all optional): `q`, `folder` (id or `unfiled`), `tag` (single), `favorites` (bool).
1. Start with all bookmarks.
2. folder: id -> folder_id equals it; `unfiled` -> folder_id is null. Unknown folder id -> empty result.
3. tag: normalize (lowercase, trim); keep bookmarks linked to that tag.
4. favorites = true: keep favorites only.
5. q: trim; if non-empty, treat the whole string as one substring, case-insensitive, with wildcard characters treated literally. Keep bookmarks where title, url, description or any tag name contains it (BR-S1).
6. All filters combine with AND. Sort created_at descending, id descending as tie-break (BR-B5).

## 5. Toggle Favorite (FR-10)
Flip the favorite flag. Idempotent set is also accepted (explicit true/false). Does not change updated_at.

## 6. Folder Operations (FR-4..FR-7)
- Create: trim name, validate (BR-F1), reject case-insensitive duplicates (conflict).
- Rename: same validation; renaming to its own name is allowed.
- Delete: set folder_id = null on all its bookmarks, then delete the folder (BR-F3). Return the number of bookmarks unfiled.
- List: every folder with bookmark count, name ascending, plus the count of unfiled bookmarks.

## 7. Tag Listing (FR-9)
Return all tags with usage count, name ascending, including tags with count 0 (BR-T5).

## 8. Error Model
- validation_error: invalid input, with a field-level message.
- not_found: unknown bookmark or folder.
- conflict: duplicate folder name.
