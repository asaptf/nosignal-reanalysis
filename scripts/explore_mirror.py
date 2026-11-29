"""Exploratory follow-up to the frozen mirror test. Not part of the pre-registered decision.

    python -I scripts/explore_mirror.py data

Reads results/mirror.json (the frozen run) and adds:
  * the items the pre-registration promised to report: job-to-job
    overdispersion and |dP| against |f_A - f_B|;
  * how often the tolerance was wider than the signal (a toothless pair test);
  * the anti-mirror slope and leave-one-out slopes.
Writes results/mirror_explore.json.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

from nsreanalysis import data, mirror, stats

CALIB = {
    "kyoto": "ibm_kyoto_calibrations_2024-08-24T06_32_21Z.csv",
    "brisbane": "ibm_brisbane_calibrations_2024-08-16T08_11_39Z.csv",
    "sherbrooke": "ibm_sherbrooke_calibrations_2024-08-08T21_26_53Z.csv",
    "kyiv": "ibm_kyiv_calibrations_2024-08-26T06_36_15Z.csv",
}


def fit(x: np.ndarray, y: np.ndarray) -> float:
    return float(x @ y / (x @ x))


def main(data_dir: Path) -> int:
    frozen = json.loads(Path("results/mirror.json").read_text())
    raw = data_dir / "raw" / "zenodo-13771265"
    out: dict = {}
    for test in ("b", "c"):
        pairs = frozen[test]["pairs"]
        rows = []
        for device in data.DEVICES:
            cal = mirror.Calibration.from_csv(raw / CALIB[device])
            run = data.load_run(data_dir, device, test)
            for q, (pair, name) in enumerate(zip(run.pairs, run.names, strict=True)):
                key = f"{device}/{name}"
                if key not in pairs:
                    continue
                per_job, _ = stats.signalling(run.counts[:, q])
                _, binom = stats.signalling(run.counts[:, q].sum(axis=0))
                job_se = per_job.std(axis=0, ddof=1) / np.sqrt(per_job.shape[0])
                p = pairs[key]
                rows.append(
                    {
                        "pair": key,
                        "informative": p["informative"],
                        "consistent": p["consistent"],
                        "f_ab_mhz": cal.freq_mhz[pair[0]] - cal.freq_mhz[pair[-1]],
                        "max_abs_dp": float(np.max(np.abs(p["dp"]))),
                        "tolerance": p["tolerance"],
                        "toothless": p["tolerance"] >= float(np.max(np.abs(p["dp"]))),
                        "overdispersion": float(np.median(job_se / binom)),
                        "dp": p["dp"],
                    }
                )
        inf = [r for r in rows if r["informative"]]
        x = np.concatenate([[r["dp"][0], r["dp"][1]] for r in inf])
        y = np.concatenate([[r["dp"][3], r["dp"][2]] for r in inf])
        loo = [
            fit(np.delete(x, [2 * i, 2 * i + 1]), np.delete(y, [2 * i, 2 * i + 1]))
            for i in range(len(inf))
        ]
        sharp = [r for r in inf if not r["toothless"]]
        out[test] = {
            "n_informative": len(inf),
            "n_toothless": sum(r["toothless"] for r in inf),
            "sharp_pairs_consistent": f"{sum(r['consistent'] for r in sharp)}/{len(sharp)}",
            "slope": fit(x, y),
            "slope_leave_one_out_range": (min(loo), max(loo)),
            "corr_mirror": float(np.corrcoef(x, y)[0, 1]),
            "overdispersion_median": float(np.median([r["overdispersion"] for r in rows])),
            "pairs": rows,
        }
        o = out[test]
        lo, hi = o["slope_leave_one_out_range"]
        print(
            f"test {test}: informative {o['n_informative']}, toothless {o['n_toothless']}, "
            f"sharp consistent {o['sharp_pairs_consistent']}, slope {o['slope']:.3f} "
            f"(LOO {lo:.3f}..{hi:.3f})"
            f", corr {o['corr_mirror']:.3f}, overdispersion {o['overdispersion_median']:.2f}"
        )
        print("   |f_A-f_B| MHz vs max|dP| (1e-4), informative marked *:")
        for r in sorted(rows, key=lambda r: abs(r["f_ab_mhz"])):
            mark = "*" if r["informative"] else " "
            print(
                f"   {mark} {r['pair']:24s} {abs(r['f_ab_mhz']):7.2f} {r['max_abs_dp'] * 1e4:7.1f}"
            )
    Path("results/mirror_explore.json").write_text(json.dumps(out, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1] if len(sys.argv) > 1 else "data")))
