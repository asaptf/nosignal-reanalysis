"""No-signalling and CHSH statistics, as defined in arXiv:2409.11348 Eqs. (4)-(7).

``counts[..., i, k]`` with setting ``i = a + 2 b`` and outcome ``k`` in the
order (++), (+-), (-+), (--) for (A, B).

    dP_a* = P_{a0}(+*) - P_{a1}(+*)   Alice's marginal as Bob changes setting
    dP_*b = P_{0b}(*+) - P_{1b}(*+)   Bob's marginal as Alice changes setting
"""

from __future__ import annotations

import numpy as np


def setting(a: int, b: int) -> int:
    return a + 2 * b


def marginals(counts: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return ``(P(+*), P(*+), n)`` with shape ``(..., 4)`` per setting."""
    n = counts.sum(axis=-1)
    pa = (counts[..., 0] + counts[..., 1]) / n
    pb = (counts[..., 0] + counts[..., 2]) / n
    return pa, pb, n


def signalling(counts: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Return ``(dP, sigma)``, each ``(..., 4)`` in the order dP0*, dP1*, dP*0, dP*1.

    ``sigma`` is the binomial error the authors use: trials independent,
    no allowance for drift between jobs.
    """
    pa, pb, n = marginals(counts)
    s = setting
    pairs = [
        (pa, s(0, 0), s(0, 1)),
        (pa, s(1, 0), s(1, 1)),
        (pb, s(0, 0), s(1, 0)),
        (pb, s(0, 1), s(1, 1)),
    ]
    dp = np.stack([p[..., x] - p[..., y] for p, x, y in pairs], axis=-1)
    var = np.stack(
        [
            p[..., x] * (1 - p[..., x]) / n[..., x] + p[..., y] * (1 - p[..., y]) / n[..., y]
            for p, x, y in pairs
        ],
        axis=-1,
    )
    return dp, np.sqrt(var)


def chsh(counts: np.ndarray) -> np.ndarray:
    """E00 - E10 - E01 - E11 with E_ab = <AB>; the authors' sign convention."""
    n = counts.sum(axis=-1)
    e = (counts[..., 0] - counts[..., 1] - counts[..., 2] + counts[..., 3]) / n
    s = setting
    return e[..., s(0, 0)] - e[..., s(1, 0)] - e[..., s(0, 1)] - e[..., s(1, 1)]
