"""Pre-registered conservation test for test a (notes/04-preregistration-test-a.md).

Frozen before use on data. Prediction from any excitation-conserving coupling
acting after the measurement pulses, for any two-qubit input state:

    K = dP0* - dP1* + dP*0 - dP*1 = 0

(the interaction contrast of Alice's plus Bob's shift in P(+), which
conservation reduces to purely local terms). Secondary, first order and
ideal Bell phase only: L = dP0* - dP*0 + c (dP1* - dP*1) = 0, c = 3 - 2 sqrt 2.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from . import stats
from .mirror import Calibration

J_BOUND_MHZ = 4.0
ETA = 0.10
KAPPA = 3.0  # model sweep (500 draws) needed 1.78 at ETA = 0.1
Z_STAT = 3.0
INFORMATIVE_Z = 5.0
READOUT_MIN = 0.8
SUPPORT_FRACTION = 0.8
REFUTE_FRACTION = 0.5
SLOPE_SUPPORT = (0.85, 1.15)
SLOPE_REFUTE = (0.5, 1.5)
MIN_INFORMATIVE = 3
C_SECONDARY = 3 - 2 * np.sqrt(2)

V_K = np.array([1.0, -1.0, 1.0, -1.0])
V_L = np.array([1.0, C_SECONDARY, -1.0, -C_SECONDARY])


@dataclass
class PairResult:
    name: str
    dp: np.ndarray
    se_dp: np.ndarray
    k: float
    se_k: float
    l_secondary: float
    se_l: float
    mediator_detuning_mhz: float
    tolerance: float
    toothless: bool
    informative: bool
    consistent: bool


def pair_result(
    name: str, counts: np.ndarray, qa: int, qb: int, cal: Calibration, mediators: list[int]
) -> PairResult:
    """``counts``: (jobs, 4 settings, 4 outcomes) for one pair."""
    corr = np.array([1 / cal.readout_r[qa]] * 2 + [1 / cal.readout_r[qb]] * 2)
    per_job, _ = stats.signalling(counts)
    per_job = per_job * corr
    pooled, sig = stats.signalling(counts.sum(axis=0))
    pooled, sig = pooled * corr, sig * corr
    n_jobs = counts.shape[0]

    def se(x: np.ndarray, floor):
        return np.maximum(x.std(axis=0, ddof=1) / np.sqrt(n_jobs), floor)

    se_dp = se(per_job, sig)
    k = float(V_K @ pooled)
    se_k = float(se(per_job @ V_K, np.sqrt(V_K**2 @ sig**2)))
    l_sec = float(V_L @ pooled)
    se_l = float(se(per_job @ V_L, np.sqrt(V_L**2 @ sig**2)))
    det = min(abs(cal.freq_mhz[s] - cal.freq_mhz[x]) for s in mediators for x in (qa, qb))
    peak = float(np.abs(pooled).max())
    tol = ETA * peak + KAPPA * (J_BOUND_MHZ / det) ** 2
    readout_ok = min(cal.readout_r[qa], cal.readout_r[qb]) >= READOUT_MIN
    informative = readout_ok and bool(np.max(np.abs(pooled) / se_dp) >= INFORMATIVE_Z)
    consistent = abs(k) <= tol + Z_STAT * se_k
    return PairResult(
        name, pooled, se_dp, k, se_k, l_sec, se_l, det, tol, tol >= peak, informative, consistent
    )


def slope(results: list[PairResult]) -> tuple[float, tuple[float, float]]:
    """(dP1* + dP*1) on (dP0* + dP*0), least squares through the origin, jackknife over pairs."""

    def fit(rs):
        x = np.array([r.dp[0] + r.dp[2] for r in rs])
        y = np.array([r.dp[1] + r.dp[3] for r in rs])
        return float(x @ y / (x @ x))

    k = fit(results)
    n = len(results)
    if n < 2:
        return k, (float("nan"), float("nan"))
    jk = np.array([fit(results[:i] + results[i + 1 :]) for i in range(n)])
    se_k = float(np.sqrt((n - 1) / n * np.sum((jk - jk.mean()) ** 2)))
    return k, (k - 2 * se_k, k + 2 * se_k)


def verdict(results: list[PairResult]) -> dict:
    inf = [r for r in results if r.informative]
    out: dict = {
        "informative": [r.name for r in inf],
        "n_informative": len(inf),
        "n_toothless": sum(r.toothless for r in inf),
    }
    if len(inf) < MIN_INFORMATIVE:
        out["verdict"] = "not testable"
        return out
    frac = sum(r.consistent for r in inf) / len(inf)
    k, (lo, hi) = slope(inf)
    out.update(fraction_consistent=frac, slope=k, slope_ci=(lo, hi))
    if frac < REFUTE_FRACTION or not (SLOPE_REFUTE[0] <= k <= SLOPE_REFUTE[1]):
        out["verdict"] = "refuted"
    elif frac >= SUPPORT_FRACTION and SLOPE_SUPPORT[0] <= k <= SLOPE_SUPPORT[1]:
        out["verdict"] = "supported"
    else:
        out["verdict"] = "partial"
    return out
