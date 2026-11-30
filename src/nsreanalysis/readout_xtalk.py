"""Pre-registered readout-crosstalk test (notes/06-preregistration-readout.md).

Frozen before use on data.

Model R: the qubits evolve without signalling, but the recorded bits are a
setting-independent stochastic function of the true outcomes (correlated
readout errors). Then Bob's recorded marginal is linear in the true joint
distribution,

    P(B_rec = +) = c0 + c1 zA + c2 zB + c3 <Z_A Z_B>,

and with true no-signalling (zB independent of a)

    dP*b = c1 (zA(0,b) - zA(1,b)) + c3 (E(0,b) - E(1,b)).

In the Bell test the correlation differences are of order 1 while Alice's
local marginal differences are of order 10^-3, so to that accuracy
dP*b is proportional to dE_B(b) = E(0,b) - E(1,b): the vector (dP*0, dP*1)
points along (dE_B(0), dE_B(1)). Likewise (dP0*, dP1*) points along
(dE_A(0), dE_A(1)) with dE_A(a) = E(a,0) - E(a,1).

Statistic per side: the component of the side's dP vector perpendicular to
its dE vector, r = (dP_0 dE_1 - dP_1 dE_0) / |dE|.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from . import stats

OFF_RESONANCE_MHZ = 30.0
LOCAL_COEFF = 0.05  # generous bound on |c1| (per unit of z)
EXCHANGE_ALLOWANCE = 4e-4  # largest |dP| seen in test b beyond 23 MHz (notes/03)
Z_STAT = 3.0
INFORMATIVE_Z = 5.0
MIN_DE_NORM = 0.5
READOUT_MIN = 0.8
SUPPORT_FRACTION = 0.8
REFUTE_FRACTION = 0.5
F_SUPPORT = 0.3
F_REFUTE = 0.6
MIN_SIDES = 3
C_BOUND = 0.05  # secondary (test c): generous bound on |c1|, |c3|


def setting_stats(counts: np.ndarray) -> dict[str, np.ndarray]:
    """``counts[..., i, k]`` -> E, zA, zB per setting (last axis = i = a + 2b)."""
    n = counts.sum(axis=-1)
    e = (counts[..., 0] - counts[..., 1] - counts[..., 2] + counts[..., 3]) / n
    za = (counts[..., 0] + counts[..., 1] - counts[..., 2] - counts[..., 3]) / n
    zb = (counts[..., 0] - counts[..., 1] + counts[..., 2] - counts[..., 3]) / n
    return {"E": e, "zA": za, "zB": zb}


def _s(a: int, b: int) -> int:
    return a + 2 * b


def side_vectors(counts: np.ndarray):
    """Return dict side -> (dP vector, dE vector, local-difference vector of the other party)."""
    dp, _ = stats.signalling(counts)
    st = setting_stats(counts)
    e, za, zb = st["E"], st["zA"], st["zB"]
    de_a = np.stack([e[..., _s(a, 0)] - e[..., _s(a, 1)] for a in (0, 1)], axis=-1)
    de_b = np.stack([e[..., _s(0, b)] - e[..., _s(1, b)] for b in (0, 1)], axis=-1)
    # local terms: for Alice's side, Bob's own-setting change of zB at fixed a; and vice versa
    loc_a = np.stack([zb[..., _s(a, 0)] - zb[..., _s(a, 1)] for a in (0, 1)], axis=-1)
    loc_b = np.stack([za[..., _s(0, b)] - za[..., _s(1, b)] for b in (0, 1)], axis=-1)
    return {
        "A": (dp[..., 0:2], de_a, loc_a),
        "B": (dp[..., 2:4], de_b, loc_b),
    }


def perp(dp: np.ndarray, de: np.ndarray) -> np.ndarray:
    return (dp[..., 0] * de[..., 1] - dp[..., 1] * de[..., 0]) / np.linalg.norm(de, axis=-1)


@dataclass
class SideResult:
    name: str
    side: str
    dp: np.ndarray
    se_dp: np.ndarray
    de: np.ndarray
    r: float
    se_r: float
    tolerance: float
    kappa: float
    informative: bool
    consistent: bool


def side_results(name: str, counts: np.ndarray, readout_ok: bool) -> list[SideResult]:
    """``counts``: (jobs, 4, 4) for one pair of test a."""
    pooled = counts.sum(axis=0)
    per_job = side_vectors(counts)
    tot = side_vectors(pooled)
    _, sig = stats.signalling(pooled)
    out = []
    for side, cols in (("A", slice(0, 2)), ("B", slice(2, 4))):
        dp, de, loc = tot[side]
        se_dp = np.maximum(
            per_job[side][0].std(axis=0, ddof=1) / np.sqrt(counts.shape[0]), sig[cols]
        )
        r = float(perp(dp, de))
        r_jobs = perp(per_job[side][0], per_job[side][1])
        floor = float(np.sqrt(de[1] ** 2 * se_dp[0] ** 2 + de[0] ** 2 * se_dp[1] ** 2))
        floor /= float(np.linalg.norm(de))
        se_r = max(float(r_jobs.std(ddof=1) / np.sqrt(counts.shape[0])), floor)
        tol = LOCAL_COEFF * float(np.abs(loc).max()) + EXCHANGE_ALLOWANCE
        informative = (
            readout_ok
            and float(np.max(np.abs(dp) / se_dp)) >= INFORMATIVE_Z
            and float(np.linalg.norm(de)) >= MIN_DE_NORM
        )
        kappa = float(dp @ de / (de @ de))
        out.append(
            SideResult(
                name,
                side,
                dp,
                se_dp,
                de,
                r,
                se_r,
                tol,
                kappa,
                informative,
                abs(r) <= tol + Z_STAT * se_r,
            )
        )
    return out


def verdict(sides: list[SideResult]) -> dict:
    inf = [s for s in sides if s.informative]
    out: dict = {"informative": [f"{s.name}:{s.side}" for s in inf], "n_informative": len(inf)}
    if len(inf) < MIN_SIDES:
        out["verdict"] = "not testable"
        return out
    frac = sum(s.consistent for s in inf) / len(inf)
    f = float(np.sqrt(sum(s.r**2 for s in inf) / sum(float(s.dp @ s.dp) for s in inf)))
    out.update(fraction_consistent=frac, off_direction_fraction=f)
    if frac < REFUTE_FRACTION or f > F_REFUTE:
        out["verdict"] = "refuted"
    elif frac >= SUPPORT_FRACTION and f <= F_SUPPORT:
        out["verdict"] = "supported"
    else:
        out["verdict"] = "partial"
    return out


def c_bound_z(counts: np.ndarray) -> float:
    """Secondary (test c): largest (|dP| - bound) / sigma over the four dP.

    Model R gives |dP| <= C_BOUND * (|dE| + |d local z|) entry by entry.
    A value >= INFORMATIVE_Z means model R cannot produce that pair's signal.
    """
    pooled = counts.sum(axis=0)
    tot = side_vectors(pooled)
    _, sig = stats.signalling(pooled)
    z = []
    for side, cols in (("A", slice(0, 2)), ("B", slice(2, 4))):
        dp, de, loc = tot[side]
        bound = C_BOUND * (np.abs(de) + np.abs(loc))
        z.extend(((np.abs(dp) - bound) / sig[cols]).tolist())
    return float(max(z))
