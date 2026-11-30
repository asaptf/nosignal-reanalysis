"""Amplitude of the exchange-like signal against qubit detuning. Exploratory, post hoc.

    python -I scripts/explore_amplitude.py

Reads results/mirror.json, results/conservation.json and results/reproduction.json.

Test b (idle): the mirror-symmetric part of the four shifts,
    M1 = (dP0* + dP*1)/2,  M2 = (dP1* + dP*0)/2,  R = sqrt(M1^2 + M2^2),
is what exchange produces. To first order a detuned flip-flop coupling J_eff
moves populations by about J_eff/Delta (times an oscillating factor of order
one that depends on Delta times the evolution time), so log R against
log |Delta| should have slope -1, and R |Delta| estimates J_eff up to a factor
of about two. Pulse-band crosstalk would instead fall off with the pulse
spectrum, roughly as a Gaussian in Delta.

Test a (Bell): the same is done with the norm of the shift vector projected on
the K = 0 subspace, since the mirror relations do not apply there.
Writes results/amplitude.json.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from scipy.optimize import curve_fit


def ols(x: np.ndarray, y: np.ndarray) -> dict:
    a = np.vstack([x, np.ones_like(x)]).T
    coef, res, *_ = np.linalg.lstsq(a, y, rcond=None)
    n = len(x)
    resid = y - a @ coef
    s2 = resid @ resid / (n - 2)
    cov = s2 * np.linalg.inv(a.T @ a)
    return {
        "slope": float(coef[0]),
        "slope_se": float(np.sqrt(cov[0, 0])),
        "intercept": float(coef[1]),
        "r": float(np.corrcoef(x, y)[0, 1]),
        "rms_resid": float(np.sqrt(np.mean(resid**2))),
        "n": n,
    }


def gauss_fit(d: np.ndarray, logr: np.ndarray) -> dict:
    f = lambda x, a, s: a - (x / s) ** 2 / 2 * np.log10(np.e)  # noqa: E731
    p, _ = curve_fit(f, d, logr, p0=[logr.max(), 5.0], maxfev=20000)
    resid = logr - f(d, *p)
    return {"sigma_mhz": float(abs(p[1])), "rms_resid": float(np.sqrt(np.mean(resid**2)))}


def fixed_slope(x: np.ndarray, y: np.ndarray, slope: float) -> dict:
    b = float(np.mean(y - slope * x))
    resid = y - slope * x - b
    return {"slope": slope, "rms_resid": float(np.sqrt(np.mean(resid**2)))}


def analyse(rows: list[dict], label: str) -> dict:
    d = np.array([abs(r["f_ab_mhz"]) for r in rows])
    amp = np.array([r["R"] for r in rows])
    x, y = np.log10(d), np.log10(amp)
    j_eff_khz = amp * d * 1e3  # R * |Delta| in kHz (J_eff up to a factor ~2)
    out = {
        "label": label,
        "power_law": ols(x, y),
        "slope_minus_one": fixed_slope(x, y, -1.0),
        "gaussian": gauss_fit(d, y),
        "R_times_delta_khz": {
            "median": float(np.median(j_eff_khz)),
            "q25": float(np.quantile(j_eff_khz, 0.25)),
            "q75": float(np.quantile(j_eff_khz, 0.75)),
            "min": float(j_eff_khz.min()),
            "max": float(j_eff_khz.max()),
        },
    }
    bins = [(0, 1), (1, 3), (3, 10), (10, 25), (25, 1e9)]
    out["binned_R_times_delta_khz"] = {
        f"{lo}-{hi if hi < 1e9 else 'inf'} MHz": {
            "n": int(((d >= lo) & (d < hi)).sum()),
            "median": float(np.median(j_eff_khz[(d >= lo) & (d < hi)]))
            if ((d >= lo) & (d < hi)).any()
            else None,
        }
        for lo, hi in bins
    }
    pl, g = out["power_law"], out["gaussian"]
    print(
        f"{label}: n={pl['n']} slope {pl['slope']:.2f} ± {pl['slope_se']:.2f} (r {pl['r']:.2f}); "
        f"rms log resid: free {pl['rms_resid']:.3f}, "
        f"slope -1 {out['slope_minus_one']['rms_resid']:.3f}, "
        f"Gaussian (sigma {g['sigma_mhz']:.1f} MHz) {g['rms_resid']:.3f}; "
        f"R|Delta| median {out['R_times_delta_khz']['median']:.0f} kHz "
        f"(IQR {out['R_times_delta_khz']['q25']:.0f}-{out['R_times_delta_khz']['q75']:.0f})"
    )
    return out


def main() -> int:
    repro = json.loads(Path("results/reproduction.json").read_text())
    mirror = json.loads(Path("results/mirror.json").read_text())["b"]["pairs"]
    cons = json.loads(Path("results/conservation.json").read_text())["a"]["pairs"]
    report: dict = {}

    def f_ab(key: str, test: str) -> float:
        dev, pair = key.split("/")
        return repro[f"{dev}/{test}"]["pairs"][pair]["f_ab_mhz_calibration"]

    rows_b = []
    for key, p in mirror.items():
        dp = np.array(p["dp"])
        m1, m2 = (dp[0] + dp[3]) / 2, (dp[1] + dp[2]) / 2
        rows_b.append(
            {
                "pair": key,
                "f_ab_mhz": f_ab(key, "b"),
                "R": float(np.hypot(m1, m2)),
                "informative": p["informative"],
                "mediator_detuning_mhz": p["mediator_detuning_mhz"],
            }
        )
    inf_b = [r for r in rows_b if r["informative"]]
    report["b_informative"] = analyse(inf_b, "test b, informative pairs")
    near_b = [r for r in rows_b if abs(r["f_ab_mhz"]) < 25 and r["R"] > 0]
    report["b_all_below_25mhz"] = analyse(near_b, "test b, all pairs below 25 MHz")

    # J_eff against mediator detuning (pure mediation: J_eff ∝ 1/Delta_med)
    jd = np.array([r["R"] * abs(r["f_ab_mhz"]) for r in inf_b])
    dm = np.array([r["mediator_detuning_mhz"] for r in inf_b])
    report["b_jeff_vs_mediator"] = ols(np.log10(dm), np.log10(jd))
    print(
        "test b: log(R|Delta|) vs log(mediator detuning) slope "
        f"{report['b_jeff_vs_mediator']['slope']:.2f} ± "
        f"{report['b_jeff_vs_mediator']['slope_se']:.2f}"
        " (pure mediation predicts -1)"
    )

    rows_a = []
    proj = np.eye(4) - np.outer([1, -1, 1, -1], [1, -1, 1, -1]) / 4  # remove the K direction
    for key, p in cons.items():
        if not p["informative"]:
            continue
        dp = proj @ np.array(p["dp"])
        rows_a.append({"pair": key, "f_ab_mhz": f_ab(key, "a"), "R": float(np.linalg.norm(dp) / 2)})
    near_a = [r for r in rows_a if abs(r["f_ab_mhz"]) < 25]
    report["a_informative_below_25mhz"] = analyse(near_a, "test a, informative pairs below 25 MHz")
    report["rows_b"] = rows_b
    report["rows_a"] = rows_a
    Path("results/amplitude.json").write_text(json.dumps(report, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
