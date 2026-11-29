import numpy as np

from nsreanalysis import stats


def counts_from_probs(pa: list[float], pb: list[float], n: int = 1_000_000) -> np.ndarray:
    """Independent A and B with P(+) given per setting i = a + 2b."""
    c = np.zeros((4, 4))
    for i in range(4):
        a, b = pa[i], pb[i]
        c[i] = n * np.array([a * b, a * (1 - b), (1 - a) * b, (1 - a) * (1 - b)])
    return c.round().astype(np.int64)


def test_signalling_follows_the_paper_definition():
    # Alice's P(+) depends on Bob's setting b only; Bob's on Alice's setting a only.
    pa = [0.50, 0.52, 0.47, 0.50]  # i = a + 2b: (a,b) = (0,0) (1,0) (0,1) (1,1)
    pb = [0.60, 0.55, 0.61, 0.56]
    dp, sig = stats.signalling(counts_from_probs(pa, pb))
    expected = [0.50 - 0.47, 0.52 - 0.50, 0.60 - 0.55, 0.61 - 0.56]
    np.testing.assert_allclose(dp, expected, atol=1e-6)
    assert np.all(sig > 0)


def test_no_signalling_gives_zero():
    dp, _ = stats.signalling(counts_from_probs([0.5, 0.3, 0.5, 0.3], [0.7, 0.7, 0.4, 0.4]))
    np.testing.assert_allclose(dp, 0, atol=1e-6)


def test_chsh_of_independent_unbiased_outcomes_is_zero():
    assert abs(stats.chsh(counts_from_probs([0.5] * 4, [0.5] * 4))) < 1e-9
