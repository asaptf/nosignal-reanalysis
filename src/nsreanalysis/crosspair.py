"""Cross-pair signalling in the 2024 idle runs (notes/13-preregistration-crosspair.md).

In each circuit of a run, every pair gets its own independently shuffled
setting. A qubit X of one pair and a qubit Y of another pair, measured in the
same circuits, therefore form an extra "pair" with independent settings. Row
k of a job file is circuit k // n_pairs, pair k % n_pairs, so the settings of
all pairs in a circuit are known.

Setting phases: Alice-role qubits use alpha = 0, pi/2 and Bob-role qubits
beta = -pi/4, +pi/4; both step by +pi/2 from setting 0 to 1. With
d(x, y) = theta_X(x) - theta_Y(y) = const + (x - y) pi/2, any
excitation-conserving, phase-covariant coupling gives (as in notes/02)

    dX(0) = dY(1),   dX(1) = dY(0),

where dX(x) = P_X(+ | x, y=0) - P_X(+ | x, y=1) and
dY(y) = P_Y(+ | x=0, y) - P_Y(+ | x=1, y).

This module defines candidates from topology and calibration only, and the
frozen statistics. Nothing here is run on real data before the
pre-registration is committed and published.
"""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from . import data
from .mirror import Calibration

K0_KHZ = 28.0  # median R*|Delta| of the 31 informative test-b pairs (notes/12)
LOG_SCATTER = 0.2  # rms of log10 R about the 1/Delta law in test b (notes/12)
READOUT_MIN = 0.0  # no exclusion: marginals are divided by the readout factor instead
EXCLUDE_GROUPS = {("kyoto", "b", 12)}  # qubit identity in doubt (notes/01)
SHOTS = {"kyoto": 20000, "brisbane": 20000, "sherbrooke": 20000, "kyiv": 7500}

# Decision constants (frozen with notes/13)
PRIMARY_EXPECTED_Z = 3.0  # distance-2 pairs where the law predicts R >= 3 sigma_R
CONTROL_EXPECTED_Z = 2.5  # distance-2 pairs where it predicts R < 2.5 sigma_R
DETECT_Z = 3.0  # R >= 3 sigma_R counts as detected (amplitude test)
SIGNAL_Z = 4.0  # some |d_k| >= 4 SE: pair enters the mirror test / control count
MIRROR_ETA = 0.15
MIRROR_Z = 3.0
AMP_SUPPORT, AMP_REFUTE = 0.3, 0.6  # |median log10(R_obs / R_pred)|
DETECT_SUPPORT, DETECT_REFUTE = 7, 5  # of the primary pairs (9 expected)
MIRROR_SUPPORT_FRACTION, MIRROR_REFUTE_FRACTION = 0.8, 0.5
SLOPE_SUPPORT, SLOPE_REFUTE = (0.7, 1.3), (0.3, 1.7)
CONTROL_MAX_SIGNALS = 1


@dataclass(frozen=True)
class Candidate:
    device: str
    test: str
    x: int
    y: int
    gx: int
    gy: int
    role_x: str
    role_y: str
    mediator: int | None
    detuning_mhz: float
    distance: int

    @property
    def name(self) -> str:
        return f"{self.device}/{self.test}:{self.x}-{self.y}"

    @property
    def r_pred(self) -> float:
        return K0_KHZ * 1e-3 / abs(self.detuning_mhz)


def active_qubits(run_pairs: list[tuple[int, ...]], test: str) -> dict[int, tuple[int, str]]:
    """qubit -> (group index, role) for the qubits that receive setting pulses."""
    out = {}
    for g, p in enumerate(run_pairs):
        a, b = (p[0], p[2]) if test == "b" else (p[0], p[1])
        out[a] = (g, "A")
        out[b] = (g, "B")
    return out


def candidates(device: str, test: str, pairs: list[tuple[int, ...]], cal: Calibration):
    act = active_qubits(pairs, test)
    qs = sorted(act)
    out = []
    for i, x in enumerate(qs):
        for y in qs[i + 1 :]:
            gx, rx = act[x]
            gy, ry = act[y]
            if gx == gy:
                continue
            if (device, test, gx) in EXCLUDE_GROUPS or (device, test, gy) in EXCLUDE_GROUPS:
                continue
            path = cal.path(x, y)
            dist = len(path) - 1
            if dist not in (1, 2):
                continue
            med = path[1] if dist == 2 else None
            if med is not None and med in act:
                continue  # mediator is itself pulsed in this run
            if min(cal.readout_r[x], cal.readout_r[y]) < READOUT_MIN:
                continue
            out.append(
                Candidate(
                    device,
                    test,
                    x,
                    y,
                    gx,
                    gy,
                    rx,
                    ry,
                    med,
                    cal.freq_mhz[x] - cal.freq_mhz[y],
                    dist,
                )
            )
    return out


def load_cross_counts(folder: Path, n_pairs: int, gx: int, rx: str, gy: int, ry: str):
    """Counts (jobs, 2 x-settings, 2 y-settings, 2 qubits, 2 = [n_plus, n]).

    x-setting is X's own setting bit (a if X is Alice in its pair, b if Bob);
    likewise y. Qubit 0 is X, qubit 1 is Y.
    """
    files = data.job_files(folder)
    out = np.zeros((len(files), 2, 2, 2, 2), dtype=np.int64)

    def own(i: int, role: str) -> int:
        return i % 2 if role == "A" else i // 2

    def plus(row: dict, role: str) -> tuple[int, int]:
        # outcome order (A,B) per data.OUTCOMES: "00" (++), "10" (+-), "01" (-+), "11" (--)
        n00, n10, n01, n11 = (int(row[o]) for o in data.OUTCOMES)
        n = n00 + n10 + n01 + n11
        return (n00 + n10, n) if role == "A" else (n00 + n01, n)

    for j, f in enumerate(files):
        with f.open(newline="") as fh:
            rows = list(csv.DictReader(fh))
        by_circuit: dict[int, dict[int, dict]] = {}
        for r in rows:
            k = int(r[""])
            by_circuit.setdefault(k // n_pairs, {})[k % n_pairs] = r
        for circ in by_circuit.values():
            if gx not in circ or gy not in circ:
                continue
            rx_row, ry_row = circ[gx], circ[gy]
            xs, ys = own(int(rx_row["i"]), rx), own(int(ry_row["i"]), ry)
            px, nx = plus(rx_row, rx)
            py, ny = plus(ry_row, ry)
            out[j, xs, ys, 0] += (px, nx)
            out[j, xs, ys, 1] += (py, ny)
    return out


def contrasts(c: np.ndarray) -> np.ndarray:
    """(..., 2, 2, 2, 2) counts -> (..., 4) = dX(0), dX(1), dY(0), dY(1)."""
    p = c[..., 0] / c[..., 1]
    px, py = p[..., 0], p[..., 1]
    return np.stack(
        [
            px[..., 0, 0] - px[..., 0, 1],
            px[..., 1, 0] - px[..., 1, 1],
            py[..., 0, 0] - py[..., 1, 0],
            py[..., 0, 1] - py[..., 1, 1],
        ],
        axis=-1,
    )


def binomial_se(c: np.ndarray) -> np.ndarray:
    p = c[..., 0] / c[..., 1]
    v = p * (1 - p) / c[..., 1]
    vx, vy = v[..., 0], v[..., 1]
    return np.sqrt(
        np.stack(
            [
                vx[..., 0, 0] + vx[..., 0, 1],
                vx[..., 1, 0] + vx[..., 1, 1],
                vy[..., 0, 0] + vy[..., 1, 0],
                vy[..., 0, 1] + vy[..., 1, 1],
            ],
            axis=-1,
        )
    )


@dataclass
class Result:
    cand: Candidate
    d: np.ndarray
    se: np.ndarray
    readout: tuple[float, float]

    @property
    def m(self) -> np.ndarray:
        return np.array([(self.d[0] + self.d[3]) / 2, (self.d[1] + self.d[2]) / 2])

    @property
    def r(self) -> float:
        return float(np.hypot(*self.m))

    @property
    def se_r(self) -> float:
        return float(np.sqrt(np.mean(self.se**2)) / np.sqrt(2))

    @property
    def residual(self) -> np.ndarray:
        return np.array([self.d[0] - self.d[3], self.d[1] - self.d[2]])

    @property
    def se_residual(self) -> np.ndarray:
        return np.array([np.hypot(self.se[0], self.se[3]), np.hypot(self.se[1], self.se[2])])


def analyse(c: np.ndarray, cand: Candidate, rx: float, ry: float) -> Result:
    corr = np.array([1 / rx, 1 / rx, 1 / ry, 1 / ry])
    per_job = contrasts(c) * corr
    pooled = contrasts(c.sum(axis=0)) * corr
    floor = binomial_se(c.sum(axis=0)) * corr
    se = np.maximum(per_job.std(axis=0, ddof=1) / np.sqrt(c.shape[0]), floor)
    return Result(cand, pooled, se, (rx, ry))


def expected_sigma_r(jobs: int, shots: int, r_min: float) -> float:
    """sigma of R expected from shot noise alone (P(+) near 1/2), before any outcome is read.

    Each of the four (x, y) setting combinations gets on average jobs * 25 circuits.
    A contrast has variance 2 * 0.25 / n; R averages two contrasts.
    """
    n = jobs * 25 * shots
    return float(np.sqrt(2 * 0.25 / n) / r_min / np.sqrt(2))


def classify(cand: Candidate, sigma_r_expected: float) -> str:
    if cand.distance == 1:
        return "adjacent"
    z = cand.r_pred / sigma_r_expected
    if z >= PRIMARY_EXPECTED_Z:
        return "primary"
    if z < CONTROL_EXPECTED_Z:
        return "control"
    return "between"


def amplitude_verdict(results: list[Result]) -> dict:
    q = [float(np.log10(max(r.r, 1e-12) / r.cand.r_pred)) for r in results]
    detected = sum(r.r >= DETECT_Z * r.se_r for r in results)
    med = float(np.median(q)) if q else float("nan")
    out = {"n": len(results), "detected": detected, "median_log10_ratio": med, "log10_ratios": q}
    if not results:
        out["verdict"] = "not testable"
    elif abs(med) > AMP_REFUTE or detected < DETECT_REFUTE:
        out["verdict"] = "refuted"
    elif abs(med) <= AMP_SUPPORT and detected >= DETECT_SUPPORT:
        out["verdict"] = "supported"
    else:
        out["verdict"] = "partial"
    return out


def mirror_verdict(results: list[Result]) -> dict:
    sel = [r for r in results if np.max(np.abs(r.d) / r.se) >= SIGNAL_Z]
    out: dict = {"n": len(sel), "pairs": [r.cand.name for r in sel]}
    if len(sel) < 3:
        out["verdict"] = "not testable"
        return out
    cons = [
        bool(
            np.all(np.abs(r.residual) <= MIRROR_ETA * np.abs(r.d).max() + MIRROR_Z * r.se_residual)
        )
        for r in sel
    ]
    x = np.concatenate([[r.d[0], r.d[1]] for r in sel])
    y = np.concatenate([[r.d[3], r.d[2]] for r in sel])
    slope = float(x @ y / (x @ x))
    frac = sum(cons) / len(sel)
    out.update(fraction_consistent=frac, slope=slope, consistent=cons)
    if frac < MIRROR_REFUTE_FRACTION or not (SLOPE_REFUTE[0] <= slope <= SLOPE_REFUTE[1]):
        out["verdict"] = "refuted"
    elif frac >= MIRROR_SUPPORT_FRACTION and SLOPE_SUPPORT[0] <= slope <= SLOPE_SUPPORT[1]:
        out["verdict"] = "supported"
    else:
        out["verdict"] = "partial"
    return out


def control_verdict(results: list[Result]) -> dict:
    sig = [r.cand.name for r in results if np.max(np.abs(r.d) / r.se) >= SIGNAL_Z]
    return {
        "n": len(results),
        "with_signal": sig,
        "verdict": "supported" if len(sig) <= CONTROL_MAX_SIGNALS else "refuted",
    }
