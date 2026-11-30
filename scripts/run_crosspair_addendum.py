"""Secondary readings of the cross-pair blind test (notes/14-addendum-crosspair.md).

    python -I scripts/run_crosspair_addendum.py data

Run after scripts/run_crosspair.py, at the same time and not before
2026-12-03 09:29 UTC. Reuses the frozen candidate list, loader and
statistics; only the secondary rules are new. Registered before the run;
must not be edited before its first run.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from nsreanalysis import crosspair as X
from nsreanalysis import crosspair_addendum as Y
from nsreanalysis import data, mirror

CALIB = {
    "kyoto": "ibm_kyoto_calibrations_2024-08-24T06_32_21Z.csv",
    "brisbane": "ibm_brisbane_calibrations_2024-08-16T08_11_39Z.csv",
    "sherbrooke": "ibm_sherbrooke_calibrations_2024-08-08T21_26_53Z.csv",
    "kyiv": "ibm_kyiv_calibrations_2024-08-26T06_36_15Z.csv",
}


def primary_results(data_dir: Path) -> list[X.Result]:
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
                if X.classify(c, s) != "primary":
                    continue
                counts = X.load_cross_counts(
                    data_dir / "extracted" / folder, len(pairs), c.gx, c.role_x, c.gy, c.role_y
                )
                out.append(X.analyse(counts, c, rx, ry))
    return out


def main(data_dir: Path) -> int:
    near, far = Y.split(primary_results(data_dir))
    report = {
        "near_pairs": [r.cand.name for r in near],
        "far_pairs": [r.cand.name for r in far],
        "A2_in_range_amplitude": Y.in_range_amplitude(near),
        "A2_in_range_mirror": Y.in_range_mirror(near),
        "D_cutoff": Y.cutoff(far),
    }
    for k in ("A2_in_range_amplitude", "A2_in_range_mirror", "D_cutoff"):
        print(k, report[k]["verdict"], {kk: v for kk, v in report[k].items() if kk != "verdict"})
    Path("results").mkdir(exist_ok=True)
    Path("results/crosspair_addendum.json").write_text(json.dumps(report, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1] if len(sys.argv) > 1 else "data")))
