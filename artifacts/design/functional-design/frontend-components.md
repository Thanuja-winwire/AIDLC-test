# Frontend Components: bookmark-manager

Vanilla HTML/CSS/ES modules. Custom CSS with design tokens (CSS variables), card layout, sidebar, inline SVG icons.

## Layout
- Header: app name, search input, "Add bookmark" primary button.
- Sidebar (collapses to a drawer on mobile): views (All, Favorites, Unfiled), Folders with counts and add/rename/delete, Tags with counts.
- Main: active filter summary chips with clear, then the bookmark card list.

## Components
| Component | Responsibility |
|---|---|
| SearchBar | Debounced input; sets `q`; clear button |
| Sidebar | Navigation by view, folder or tag; highlights the active one |
| FolderList | Lists folders; inline create, rename, and delete with confirm |
| TagList | Tags with counts; click filters (single tag) |
| FilterChips | Shows active filters, each removable |
| BookmarkCard | Title link, domain, description, folder badge, tag pills, favorite star, edit/delete |
| BookmarkForm (modal) | Create/edit: URL, title, description, folder select, tag input with chips; inline validation errors |
| DuplicateNotice | Warning banner after save when `duplicate_warning` is true |
| ConfirmDialog | Delete bookmark or folder |
| Toast | Success and error feedback |
| EmptyState | No bookmarks yet (call to action); no results for the filters (clear filters) |
| LoadingState | Skeleton cards while fetching |
| ErrorState | Failed load with retry |

## State
Single store: `filters {q, folder, tag, favorites}`, `bookmarks`, `folders`, `tags`, `status`. Any filter change refetches the list; mutations refresh the lists and sidebar counts.

## Design Tokens
Colors: primary accent, neutral scale, semantic success/warning/danger/info. Type scale for headings, body, and small text. Spacing scale 4/8/12/16/24/32. Radii, shadows for card elevation. Visible hover, focus and disabled states; filled primary versus outlined secondary versus danger buttons.

## Safety and Accessibility
Render user text with `textContent`. External links use `rel="noopener noreferrer"`. Buttons have labels, modals trap focus, and the favorite star uses `aria-pressed`.
