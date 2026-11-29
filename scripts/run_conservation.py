"""Run the pre-registered conservation test (notes/04-preregistration-test-a.md).

    python -I scripts/run_conservation.py data

Primary: test a. Secondary: test c. Frozen with the pre-registration; must
not be edited before its first run.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from nsreanalysis import conservation, data, mirror

CALIB = {
    "kyoto": "ibm_kyoto_calibrations_2024-08-24T06_32_21Z.csv",
    "brisbane": "ibm_brisbane_calibrations_2024-08-16T08_11_39Z.csv",
    "sherbrooke": "ibm_sherbrooke_calibrations_2024-08-08T21_26_53Z.csv",
    "kyiv": "ibm_kyiv_calibrations_2024-08-26T06_36_15Z.csv",
}


def main(data_dir: Path) -> int:
    raw = data_dir / "raw" / "zenodo-13771265"
    report: dict = {}
    for test, role in (("a", "primary"), ("c", "secondary")):
        results = []
        for device in data.DEVICES:
            cal = mirror.Calibration.from_csv(raw / CALIB[device])
            run = data.load_run(data_dir, device, test)
            for q, (pair, name) in enumerate(zip(run.pairs, run.names, strict=True)):
                qa, qb = pair[0], pair[-1]
                mediators = list(pair[1:-1]) if len(pair) == 3 else cal.path(qa, qb)[1:-1]
                results.append(
                    conservation.pair_result(
                        f"{device}/{name}", run.counts[:, q], qa, qb, cal, mediators
                    )
                )
        v = conservation.verdict(results)
        report[test] = {
            "role": role,
            "verdict": v,
            "pairs": {
                r.name: {
                    "dp": r.dp.tolist(),
                    "se_dp": r.se_dp.tolist(),
                    "K": r.k,
                    "se_K": r.se_k,
                    "L_secondary": r.l_secondary,
                    "se_L": r.se_l,
                    "mediator_detuning_mhz": r.mediator_detuning_mhz,
                    "tolerance": r.tolerance,
                    "toothless": r.toothless,
                    "informative": r.informative,
                    "consistent": r.consistent,
                }
                for r in results
            },
        }
        print(f"test {test} ({role}): {v}")
    out = Path("results")
    out.mkdir(exist_ok=True)
    (out / "conservation.json").write_text(json.dumps(report, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1] if len(sys.argv) > 1 else "data")))
