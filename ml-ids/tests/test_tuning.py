from src.tuning import DEFAULTS, SEARCH_SPACE, candidates


def test_defaults_are_candidate_zero_and_candidates_are_in_the_space():
    cands = candidates()
    assert cands[0] == DEFAULTS
    for c in cands[1:]:
        assert set(c) == set(SEARCH_SPACE)
        assert all(c[k] in SEARCH_SPACE[k] for k in c)


def test_candidates_are_reproducible():
    assert candidates() == candidates()
