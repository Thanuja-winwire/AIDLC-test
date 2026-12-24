# Story Generation Plan (Version 2)

Covers the combined requirement (v1 FR-1 to FR-9 plus versioning FR-10 to FR-17). Source: `specs-2.md`.

## Decisions carried from earlier versions
| Topic | Decision |
|---|---|
| Persona | Single persona, Dana the Decision Maker |
| Approach | Feature-based, one story per requirement group |
| Format | "As Dana, I want... so that..." with Given/When/Then criteria |
| Heading format | `## US-n Title (FR ids)` |

## Execution Checklist
- [ ] Carry forward US-1 to US-9; update US-2 for the version-aware delete confirmation
- [ ] Add US-10 Automatic versioning (FR-10, FR-13, FR-17)
- [ ] Add US-11 Version history and attribution (FR-11, FR-14)
- [ ] Add US-12 Compare versions (FR-12)
- [ ] Add US-13 Restore a version (FR-15)
- [ ] Add US-14 Deleting a decision removes history (FR-16)
- [ ] Write stories-2.md and personas-2.md (persona review)
- [ ] Verify INVEST and acceptance criteria, coverage of FR-1 to FR-17

## New Questions

## Question 1
How granular should the new versioning stories be?

A) One story per capability: automatic versioning, history, compare, restore, deletion (5 stories)

B) One combined versioning story

C) Other (please describe after [Answer]: tag below)

[Answer]: A) One story per capability: automatic versioning, history, compare, restore, deletion (5 stories)

## Question 2
How should the restore acceptance criteria treat a restore of the current version?

A) Restore is disabled for the current version

B) Restore is allowed and creates a new identical version

C) Other (please describe after [Answer]: tag below)

[Answer]: A) Restore is disabled for the current version
