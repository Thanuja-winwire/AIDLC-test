# User Stories

Persona: Dana, the Decision Maker. Approach: feature-based, one story per FR.

## US-1 Accounts (FR-1)
As Dana, I want to register, log in and log out so that my decisions are private to me.
- Given I am a new visitor, When I register with email and password, Then an account is created and I am logged in.
- Given I am logged in, When I view the decision list, Then I see only my own decisions.
- Given I enter wrong credentials, When I log in, Then I see a clear error and no access.

## US-2 Record decision (FR-2)
As Dana, I want to create, edit and delete a decision with title and context so that I capture what I am deciding.
- Given I am logged in, When I submit a title and context, Then a Draft decision is created with today's date.
- Given a decision exists, When I edit or delete it, Then the change is saved or the decision is removed after confirmation.
- Given I submit an empty title, When I save, Then validation blocks it.

## US-3 Options (FR-3)
As Dana, I want to add, edit and remove options so that I can list the alternatives.
- Given a Draft decision, When I add an option, Then it appears in the option list.
- Given an option exists, When I edit or remove it, Then the list updates.
- Given fewer than 2 options, When I try to finalize, Then I am told at least 2 are required.

## US-4 Pros and cons (FR-4)
As Dana, I want to add pros and cons with weights to each option so that I capture what matters.
- Given an option, When I add a pro or con with text and weight 1-5, Then it is saved.
- Given I enter a weight outside 1-5 or non-integer, When I save, Then validation rejects it.
- Given an item exists, When I edit or delete it, Then the option updates.

## US-5 Scoring (FR-5)
As Dana, I want option scores calculated automatically so that I see which option leads.
- Given an option with pros and cons, When items change, Then score = sum of pro weights minus sum of con weights updates live.
- Given multiple options, When I view them, Then they are ranked by score, highest first.

## US-6 Compare (FR-6)
As Dana, I want a side-by-side comparison so that I can weigh options at a glance.
- Given a decision with options, When I open compare, Then each option's pros, cons and score are shown side by side.

## US-7 Save final decision (FR-7)
As Dana, I want to choose a final option with a rationale so that I record what I decided and why.
- Given a Draft decision with 2 or more options, When I select one and optionally add a rationale, Then the decision becomes Decided with a decision date.
- Given a Decided decision, When I view it, Then the chosen option and rationale are shown.

## US-8 Review outcomes (FR-8)
As Dana, I want to record the actual outcome and a rating later so that I learn from my decisions.
- Given a Decided decision, When I add an outcome note and a good/neutral/bad rating, Then it is saved with a reviewed date and the status becomes Reviewed.
- Given a recorded outcome, When I edit it, Then the changes are saved.

## US-9 History (FR-9)
As Dana, I want to list, filter and search my decisions so that I can find past ones.
- Given I have decisions, When I filter by Draft, Decided or Reviewed, Then only matching decisions are listed.
- Given I type part of a title, When I search, Then matching decisions are listed.
- Given I have none, When I open the list, Then a helpful empty state is shown.

## Coverage
FR-1 to FR-9 map to US-1 to US-9. All stories use persona Dana.
