# Unit Dependency Matrix (Version 2)

| Unit | Depends on | Depended on by |
|---|---|---|
| decision-journal | None (self-contained; owns its database) | None |

There are no inter-unit dependencies. Internal module order: auth, then decisions, then options, then scoring and outcomes, then versioning, then version-history/diff and restore. Versioning depends on decisions, options and outcomes (it snapshots them); decisions, options and outcomes call versioning on significant changes within the same transaction.
