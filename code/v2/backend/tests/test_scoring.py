from types import SimpleNamespace as NS

from app.scoring import rank_scores, score_items


def it(type_, weight):
    return NS(type=type_, weight=weight)


def test_empty_scores_zero():
    assert score_items([]) == 0


def test_pros_minus_cons():
    assert score_items([it("pro", 5), it("pro", 2), it("con", 3)]) == 4


def test_negative_score():
    assert score_items([it("con", 4)]) == -4


def test_competition_ranking_ties():
    ranks = rank_scores({1: 5, 2: 5, 3: 1})
    assert ranks == {1: 1, 2: 1, 3: 3}


def test_rank_single():
    assert rank_scores({7: 0}) == {7: 1}
