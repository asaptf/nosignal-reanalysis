"""Pre-registered mirror test (notes/02-preregistration.md). Frozen before use on data.

Prediction for the idle tests (b, c), from any excitation-conserving,
phase-covariant coupling between Alice's and Bob's qubits:

    D1 = dP0* - dP*1 = 0,    D2 = dP1* - dP*0 = 0.
"""

from __future__ import annotations

import csv
from collections import deque
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from . import stats

J_BOUND_MHZ = 4.0
ETA = 0.10  # relative tolerance (model sweep: 99th percentile 0.33 at small signal, covered by
KAPPA = 2.0  # the absolute term KAPPA * (J_BOUND / detuning)^2; sweep needed 1.44)
Z_STAT = 3.0
INFORMATIVE_Z = 5.0
SUPPORT_FRACTION = 0.8
REFUTE_FRACTION = 0.5
SLOPE_SUPPORT = (0.85, 1.15)
SLOPE_REFUTE = (0.5, 1.5)
MIN_INFORMATIVE = 3
READOUT_MIN = 0.8  # pairs with a worse readout factor on A or B are not used


@dataclass
class Calibration:
    freq_mhz: dict[int, float]
    readout_r: dict[int, float]
    """1 - P(read 0 | prep 1) - P(read 1 | prep 0)."""
    edges: dict[int, set[int]]

    @classmethod
    def from_csv(cls, path: Path) -> Calibration:
        freq, r, edges = {}, {}, {}
        with path.open(newline="") as fh:
            for row in csv.DictReader(fh):
                q = int(row["Qubit"])
                freq[q] = float(row["Frequency (GHz)"]) * 1e3
                r[q] = 1 - float(row["Prob meas0 prep1 "]) - float(row["Prob meas1 prep0 "])
                edges.setdefault(q, set())
                for item in row["ECR error "].split(";"):
                    if "_" in item:
                        x, y = item.split(":")[0].split("_")
                        edges.setdefault(int(x), set()).add(int(y))
                        edges.setdefault(int(y), set()).add(int(x))
        return cls(freq, r, edges)

    def path(self, a: int, b: int) -> list[int]:
        prev = {a: None}
        queue = deque([a])
        while queue:
            x = queue.popleft()
            if x == b:
                break
            for y in sorted(self.edges.get(x, ())):
                if y not in prev:
                    prev[y] = x
                    queue.append(y)
        out, x = [], b
        while x is not None:
            out.append(x)
            x = prev[x]
        return out[::-1]


@dataclass
class PairResult:
    name: str
    dp: np.ndarray
    se_dp: np.ndarray
    d: np.ndarray
    se_d: np.ndarray
    m: np.ndarray
    se_m: np.ndarray
    mediator_detuning_mhz: float
    tolerance: float
    informative: bool
    consistent: bool
    anti: np.ndarray
    """dP0* + dP*1 and dP1* + dP*0: zero for the reciprocal drive-crosstalk alternative."""


def pair_result(
    name: str, counts: np.ndarray, qa: int, qb: int, cal: Calibration, mediators: list[int]
) -> PairResult:
    """``counts``: (jobs, 4 settings, 4 outcomes) for one pair."""
    corr = np.array([1 / cal.readout_r[qa]] * 2 + [1 / cal.readout_r[qb]] * 2)
    per_job, binom = stats.signalling(counts)
    per_job = per_job * corr
    pooled, sig_pooled = stats.signalling(counts.sum(axis=0))
    pooled = pooled * corr
    sig_pooled = sig_pooled * corr
    n_jobs = counts.shape[0]

    def se(x: np.ndarray, floor: np.ndarray) -> np.ndarray:
        return np.maximum(x.std(axis=0, ddof=1) / np.sqrt(n_jobs), floor)

    lin_d = np.array([[1, 0, 0, -1], [0, 1, -1, 0]], dtype=float)
    lin_m = np.abs(lin_d) / 2
    lin_anti = np.abs(lin_d)
    floor_d = np.sqrt(lin_d**2 @ sig_pooled**2)
    d, m, anti = lin_d @ pooled, lin_m @ pooled, lin_anti @ pooled
    se_d = se(per_job @ lin_d.T, floor_d)
    se_m = se(per_job @ lin_m.T, floor_d / 2)
    se_dp = se(per_job, sig_pooled)
    det = min(abs(cal.freq_mhz[s] - cal.freq_mhz[x]) for s in mediators for x in (qa, qb))
    tol = ETA * np.abs(pooled).max() + KAPPA * (J_BOUND_MHZ / det) ** 2
    # select on the size of the signalling itself, never on its mirror structure:
    # selecting on m would drop anti-mirror pairs and bias the test toward the prediction
    readout_ok = min(cal.readout_r[qa], cal.readout_r[qb]) >= READOUT_MIN
    informative = readout_ok and bool(np.max(np.abs(pooled) / se_dp) >= INFORMATIVE_Z)
    consistent = bool(np.all(np.abs(d) <= tol + Z_STAT * se_d))
    return PairResult(
        name, pooled, se_dp, d, se_d, m, se_m, det, float(tol), informative, consistent, anti
    )


def slope(results: list[PairResult]) -> tuple[float, tuple[float, float]]:
    """Least squares through the origin of (dP*1, dP*0) on (dP0*, dP1*), jackknife over pairs."""

    def fit(rs: list[PairResult]) -> float:
        x = np.concatenate([[r.dp[0], r.dp[1]] for r in rs])
        y = np.concatenate([[r.dp[3], r.dp[2]] for r in rs])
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
    out: dict = {"informative": [r.name for r in inf], "n_informative": len(inf)}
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
