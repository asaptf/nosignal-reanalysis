"""Run the pre-registered mirror test on the real data (notes/02-preregistration.md).

    python -I scripts/run_mirror.py data

Frozen together with the pre-registration; must not be edited before its first run.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from nsreanalysis import data, mirror

CALIB = {
    "kyoto": "ibm_kyoto_calibrations_2024-08-24T06_32_21Z.csv",
    "brisbane": "ibm_brisbane_calibrations_2024-08-16T08_11_39Z.csv",
    "sherbrooke": "ibm_sherbrooke_calibrations_2024-08-08T21_26_53Z.csv",
    "kyiv": "ibm_kyiv_calibrations_2024-08-26T06_36_15Z.csv",
}

# Qubit identity in doubt: header says 80-91-90, paper says 80-79-91 (notes/01).
EXCLUDE = {("kyoto", "b", "80-91-90")}


def main(data_dir: Path) -> int:
    raw = data_dir / "raw" / "zenodo-13771265"
    report: dict = {}
    for test in ("b", "c"):
        results = []
        for device in data.DEVICES:
            cal = mirror.Calibration.from_csv(raw / CALIB[device])
            run = data.load_run(data_dir, device, test)
            for q, (pair, name) in enumerate(zip(run.pairs, run.names, strict=True)):
                if (device, test, name) in EXCLUDE:
                    continue
                qa, qb = pair[0], pair[-1]
                mediators = list(pair[1:-1]) if len(pair) == 3 else cal.path(qa, qb)[1:-1]
                r = mirror.pair_result(f"{device}/{name}", run.counts[:, q], qa, qb, cal, mediators)
                results.append(r)
        v = mirror.verdict(results)
        report[test] = {
            "verdict": v,
            "pairs": {
                r.name: {
                    "dp": r.dp.tolist(),
                    "se_dp": r.se_dp.tolist(),
                    "D": r.d.tolist(),
                    "se_D": r.se_d.tolist(),
                    "anti": r.anti.tolist(),
                    "mediator_detuning_mhz": r.mediator_detuning_mhz,
                    "tolerance": r.tolerance,
                    "informative": r.informative,
                    "consistent": r.consistent,
                }
                for r in results
            },
        }
        print(f"test {test}: {v}")
    out = Path("results")
    out.mkdir(exist_ok=True)
    (out / "mirror.json").write_text(json.dumps(report, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1] if len(sys.argv) > 1 else "data")))
