"""Scoring and ranking. Scores are derived on every read and never stored (BR-17)."""


def score_items(items) -> int:
    """score = sum(pro weights) - sum(con weights); empty -> 0 (BR-15)."""
    total = 0
    for it in items:
        total += it.weight if it.type == "pro" else -it.weight
    return total


def rank_scores(scores: dict[int, int]) -> dict[int, int]:
    """Competition ranking (BR-16): ties share a rank, e.g. 1, 1, 3."""
    ordered = sorted(scores.values(), reverse=True)
    return {oid: ordered.index(sc) + 1 for oid, sc in scores.items()}
