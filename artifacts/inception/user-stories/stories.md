# User Stories

Persona: **Sam, the Bookmark Owner** (see personas.md). Feature-based breakdown.

## US-1: Save a bookmark (FR-1)
As Sam, I want to save a link with an optional title and notes so that I can revisit it later.
- Given a valid http/https URL, when I save, then the bookmark appears at the top of the list, with the title defaulting to the URL if blank.
- Given an invalid or non-http(s) URL, when I save, then I see a validation error and nothing is saved.
- Given a URL that is already saved, when I save, then I see a duplicate warning but can still save it.

## US-2: Edit and delete bookmarks (FR-2, FR-3)
As Sam, I want to edit or delete a bookmark so that my collection stays accurate.
- Given an existing bookmark, when I edit its fields and save, then the list shows the updated values.
- Given an existing bookmark, when I confirm deletion, then it is removed from the list.
- Given several bookmarks, when I open the list, then they are ordered newest first.

## US-3: Manage folders (FR-4, FR-6)
As Sam, I want to create, rename and delete folders so that I can group related links.
- Given a new unique name, when I create a folder, then it appears in the folder list.
- Given a name that already exists, when I create or rename, then I see an error.
- Given a folder with bookmarks, when I delete it, then its bookmarks remain and become unfiled.

## US-4: File bookmarks into folders (FR-5, FR-7)
As Sam, I want to assign a bookmark to a folder and filter by folder so that I can browse by topic.
- Given a bookmark, when I choose a folder or none, then it is saved to that folder or left unfiled.
- Given a folder is selected, when the list loads, then only its bookmarks show.
- Given I select "Unfiled", then only bookmarks without a folder show.

## US-5: Tag bookmarks (FR-8)
As Sam, I want to add and remove multiple tags on a bookmark so that I can categorize across folders.
- Given a bookmark, when I add a new tag, then the tag is created on first use.
- Given tags "Python" and "python", then they are treated as the same tag.
- Given a tag on a bookmark, when I remove it, then it no longer appears on that bookmark.

## US-6: Browse by tag (FR-9)
As Sam, I want to see all tags with counts and filter by one so that I can find related links.
- Given tagged bookmarks, when I open the tag list, then each tag shows its usage count.
- Given I select a tag, then only bookmarks with that tag show.

## US-7: Mark favorites (FR-10)
As Sam, I want to toggle favorites and view only favorites so that I can reach important links quickly.
- Given a bookmark, when I toggle the star, then its favorite state flips and persists.
- Given I enable the favorites filter, then only favorites show.

## US-8: Search and combine filters (FR-11, FR-12)
As Sam, I want to search my links so that I can find one without browsing.
- Given a search term, when I search, then bookmarks whose title, URL, description or tags partially match (case-insensitive) are shown.
- Given an active folder, tag or favorites filter, when I search, then results satisfy both the search and the filters.
- Given no matches, then I see a clear empty state.

## FR Coverage
FR-1 US-1 | FR-2, FR-3 US-2 | FR-4, FR-6 US-3 | FR-5, FR-7 US-4 | FR-8 US-5 | FR-9 US-6 | FR-10 US-7 | FR-11, FR-12 US-8
