# Specification: Bookmark Manager

## 1. Overview
A single-user web application for saving website links, organizing them into folders, tagging them, searching them, and marking favorites. Data is stored locally on the server.

## 2. Decisions (from clarifying questions)
- App type: browser-based web app, single user, no login; data stored on the server (SQLite).
- Stack: Python backend (FastAPI or Flask), simple web frontend, SQLite.
- Organization: each bookmark belongs to at most one folder; bookmarks can have multiple tags; folders are flat (no nesting).

## 3. Functional Requirements
### Bookmarks
- FR-1: Create a bookmark with URL (required, validated as http/https), title (optional, defaults to URL), description/notes (optional).
- FR-2: Edit and delete bookmarks.
- FR-3: List bookmarks with the newest first.
### Folders
- FR-4: Create, rename, delete folders (flat). Folder names are unique.
- FR-5: Assign a bookmark to one folder, or leave it unfiled. Move between folders.
- FR-6: Deleting a folder leaves its bookmarks unfiled (not deleted).
- FR-7: Filter the list by folder, including an "Unfiled" view.
### Tags
- FR-8: Add and remove multiple tags per bookmark. Tags are case-insensitive and are created on first use.
- FR-9: Filter by tag; show the list of tags with usage counts.
### Favorites
- FR-10: Toggle favorite on a bookmark; filter to show favorites only.
### Search
- FR-11: Free-text search across title, URL, description and tags (case-insensitive, partial match).
- FR-12: Search combines with the folder, tag and favorites filters.

## 4. Non-Functional Requirements
- NFR-1: Local single-user use; no authentication. Bind to localhost by default.
- NFR-2: Persistence in SQLite; data survives restarts.
- NFR-3: Search and list responses under 300 ms for up to ~10,000 bookmarks.
- NFR-4: Input validation and escaping to prevent XSS and SQL injection (parameterized queries).
- NFR-5: Responsive, clean UI that works on desktop and mobile widths, with designed empty, loading and error states.
- NFR-6: Provides a REST JSON API consumed by the frontend; automated tests for the API.

## 5. Out of Scope
- User accounts, sharing, nested folders, browser extension, import/export, automatic page title fetching, link health checks.

## 6. Assumptions
- Duplicate URLs are permitted, with a warning shown in the UI.
- A single deployable unit (backend serving the frontend's static files).
