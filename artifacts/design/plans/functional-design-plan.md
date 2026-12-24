# Functional Design Plan: decision-journal (single unit)

## Scope
Detailed business logic, domain entities and business rules for US-1 to US-9 (FR-1 to FR-9), building on the approved application architecture. Technology-agnostic. A frontend components document is included because the unit has a web UI.

## Steps
- [ ] Analyze unit context and story map
- [ ] Resolve the questions below
- [ ] Generate `functional-design/domain-entities.md`
- [ ] Generate `functional-design/business-rules.md`
- [ ] Generate `functional-design/business-logic-model.md`
- [ ] Generate `functional-design/frontend-components.md`

## Questions

## Question 1
What happens to a Decided decision when the user edits its options or pros/cons afterwards?

A) Locked: options and pros/cons cannot change once Decided

B) Editable, and scores are recomputed; the final choice stays unchanged

C) Editable, but the user must first reopen the decision to Draft

X) Other (please describe after [Answer]: tag below)

[Answer]: A) Locked: options and pros/cons cannot change once Decided

## Question 2
What should happen when a user deletes an option that is the final choice, or deletes a decision that has an outcome?

A) Block deleting the chosen option; allow deleting a decision with a confirmation dialog

B) Allow both with a confirmation, clearing the final choice and outcome

C) Never hard delete; archive instead

X) Other (please describe after [Answer]: tag below)

[Answer]: A) Block deleting the chosen option; allow deleting a decision with a confirmation dialog

## Question 3
How should ties in option scores and the final choice be handled?

A) Ties share the same rank; the user may choose any option, including one that does not have the top score

B) Ties are broken by creation order; the user may choose any option

C) The user may only choose a top-scoring option

X) Other (please describe after [Answer]: tag below)

[Answer]: A) Ties share the same rank; the user may choose any option, including one that does not have the top score

## Question 4
What validation limits should apply to text fields?

A) Title up to 200 characters, description up to 5,000, pro/con text up to 300, rationale and outcome note up to 2,000

B) Only require non-empty values, with no length limits

X) Other (please describe after [Answer]: tag below)

[Answer]: A) Title up to 200 characters, description up to 5,000, pro/con text up to 300, rationale and outcome note up to 2,000

## Question 5
Which password and registration rules should apply?

A) Unique email; password at least 8 characters

B) Unique email; password at least 12 characters with mixed character types

C) Unique email; no password rules beyond non-empty

X) Other (please describe after [Answer]: tag below)

[Answer]: A) Unique email; password at least 8 characters

## Question 6
Can the outcome rating be changed back to "not reviewed" after it is saved?

A) No, it can be edited but not removed

B) Yes, the outcome can be cleared, which returns the decision to Decided

X) Other (please describe after [Answer]: tag below)

[Answer]: A) No, it can be edited but not removed
