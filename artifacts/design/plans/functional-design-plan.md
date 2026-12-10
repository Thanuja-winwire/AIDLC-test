# Functional Design Plan: bookmark-manager

## Scope
Single unit `bookmark-manager`. Covers stories US-1 to US-8 (FR-1 to FR-12). Technology-agnostic business logic, rules, domain entities, and frontend components.

## Steps
- [ ] Step 1: Analyze unit context and stories
- [ ] Step 2: Answer clarifying questions below
- [ ] Step 3: Generate `functional-design/business-logic-model.md`
- [ ] Step 4: Generate `functional-design/business-rules.md`
- [ ] Step 5: Generate `functional-design/domain-entities.md`
- [ ] Step 6: Generate `functional-design/frontend-components.md`

## Questions

## Question 1
How should duplicate URLs be detected (the spec allows duplicates with a UI warning)?

A) Exact string match after trimming whitespace

B) Normalized match (lowercase host, strip trailing slash and fragment)

C) Other (please describe after [Answer]: tag below)

[Answer]: A) Exact string match after trimming whitespace

## Question 2
What are the tag rules (length, characters, limits)?

A) Max 30 chars, letters/digits/hyphen/underscore/space, stored lowercase, max 10 tags per bookmark

B) Max 50 chars, any printable characters except commas, stored lowercase, no limit on tags per bookmark

C) Other (please describe after [Answer]: tag below)

[Answer]: A) Max 30 chars, letters/digits/hyphen/underscore/space, stored lowercase, max 10 tags per bookmark

## Question 3
When a tag is no longer used by any bookmark, what should happen?

A) Delete the orphan tag automatically

B) Keep it (shows with count 0)

C) Other (please describe after [Answer]: tag below)

[Answer]: B) Keep it (shows with count 0)

## Question 4
How should the "search combined with filters" behave for multiple tag filters and search terms?

A) Single tag filter at a time; search text is treated as one substring; all filters combined with AND

B) Multiple tag filters allowed (AND); search text split into words, each word must match (AND)

C) Other (please describe after [Answer]: tag below)

[Answer]: A) Single tag filter at a time; search text is treated as one substring; all filters combined with AND

## Question 5
What should the frontend look and feel like (styling approach)?

A) Custom hand-written CSS with design tokens (CSS variables), card layout, sidebar for folders/tags, inline SVG icons

B) A CDN-hosted lightweight CSS framework (e.g. Bootstrap) plus a small custom stylesheet

C) Other (please describe after [Answer]: tag below)

[Answer]: A) Custom hand-written CSS with design tokens (CSS variables), card layout, sidebar for folders/tags, inline SVG icons
