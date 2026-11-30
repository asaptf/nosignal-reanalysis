"""Blind cross-pair test (notes/13-preregistration-crosspair.md).

    python -I scripts/run_crosspair.py data --plan   # candidates and classes; reads no outcomes
    python -I scripts/run_crosspair.py data          # the frozen run

Frozen with the pre-registration; must not be edited before its first run.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

from nsreanalysis import crosspair as X
from nsreanalysis import data, mirror

CALIB = {
    "kyoto": "ibm_kyoto_calibrations_2024-08-24T06_32_21Z.csv",
    "brisbane": "ibm_brisbane_calibrations_2024-08-16T08_11_39Z.csv",
    "sherbrooke": "ibm_sherbrooke_calibrations_2024-08-08T21_26_53Z.csv",
    "kyiv": "ibm_kyiv_calibrations_2024-08-26T06_36_15Z.csv",
}


def plan(data_dir: Path) -> list[dict]:
    raw = data_dir / "raw" / "zenodo-13771265"
    out = []
    for device in data.DEVICES:
        cal = mirror.Calibration.from_csv(raw / CALIB[device])
        for test in ("b", "c"):
            folder, summary = data.RUNS[(device, test)]
            pairs = data.parse_pairs(raw / summary)
            jobs = len(data.job_files(data_dir / "extracted" / folder))
            for c in X.candidates(device, test, pairs, cal):
                rx, ry = cal.readout_r[c.x], cal.readout_r[c.y]
                s = X.expected_sigma_r(jobs, X.SHOTS[device], min(rx, ry))
                out.append(
                    {
                        "cand": c,
                        "class": X.classify(c, s),
                        "expected_sigma_r": s,
                        "readout": (rx, ry),
                        "folder": folder,
                        "n_pairs": len(pairs),
                    }
                )
    return out


def main(data_dir: Path, plan_only: bool) -> int:
    items = plan(data_dir)
    for it in sorted(items, key=lambda it: (it["class"], abs(it["cand"].detuning_mhz))):
        c = it["cand"]
        print(
            f"{it['class']:9s} {c.name:26s} {c.role_x}{c.role_y} d={c.distance} "
            f"Δ {c.detuning_mhz:7.1f} MHz  R_pred {c.r_pred:.2e}  "
            f"expected z {c.r_pred / it['expected_sigma_r']:5.1f}"
        )
    if plan_only:
        return 0

    by_class: dict[str, list] = {}
    report: dict = {"pairs": {}}
    for it in items:
        c = it["cand"]
        counts = X.load_cross_counts(
            data_dir / "extracted" / it["folder"], it["n_pairs"], c.gx, c.role_x, c.gy, c.role_y
        )
        r = X.analyse(counts, c, *it["readout"])
        by_class.setdefault(it["class"], []).append(r)
        report["pairs"][c.name] = {
            "class": it["class"],
            "detuning_mhz": c.detuning_mhz,
            "distance": c.distance,
            "r_pred": c.r_pred,
            "d": r.d.tolist(),
            "se": r.se.tolist(),
            "R": r.r,
            "se_R": r.se_r,
            "residual": r.residual.tolist(),
            "se_residual": r.se_residual.tolist(),
            "max_z": float(np.max(np.abs(r.d) / r.se)),
        }
    prim = by_class.get("primary", [])
    report["A_amplitude"] = X.amplitude_verdict(prim)
    report["B_mirror"] = X.mirror_verdict(prim)
    report["C_control"] = X.control_verdict(by_class.get("control", []))
    for key in ("A_amplitude", "B_mirror", "C_control"):
        print(key, report[key]["verdict"], {k: v for k, v in report[key].items() if k != "verdict"})
    Path("results").mkdir(exist_ok=True)
    Path("results/crosspair.json").write_text(json.dumps(report, indent=1, default=str) + "\n")
    return 0


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    sys.exit(main(Path(args[0] if args else "data"), "--plan" in sys.argv))
