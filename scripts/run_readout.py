"""Run the pre-registered readout-crosstalk test (notes/06-preregistration-readout.md).

    python -I scripts/run_readout.py data

Primary: test a, pairs with |f_A - f_B| >= 30 MHz. Secondary: test c bound
check. Frozen with the pre-registration; must not be edited before its first run.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

from nsreanalysis import data, mirror, readout_xtalk, stats

CALIB = {
    "kyoto": "ibm_kyoto_calibrations_2024-08-24T06_32_21Z.csv",
    "brisbane": "ibm_brisbane_calibrations_2024-08-16T08_11_39Z.csv",
    "sherbrooke": "ibm_sherbrooke_calibrations_2024-08-08T21_26_53Z.csv",
    "kyiv": "ibm_kyiv_calibrations_2024-08-26T06_36_15Z.csv",
}


def main(data_dir: Path) -> int:
    raw = data_dir / "raw" / "zenodo-13771265"
    cals = {d: mirror.Calibration.from_csv(raw / CALIB[d]) for d in data.DEVICES}
    report: dict = {}

    sides = []
    for device in data.DEVICES:
        cal = cals[device]
        run = data.load_run(data_dir, device, "a")
        for q, (pair, name) in enumerate(zip(run.pairs, run.names, strict=True)):
            qa, qb = pair[0], pair[-1]
            if abs(cal.freq_mhz[qa] - cal.freq_mhz[qb]) < readout_xtalk.OFF_RESONANCE_MHZ:
                continue
            ok = min(cal.readout_r[qa], cal.readout_r[qb]) >= readout_xtalk.READOUT_MIN
            sides += readout_xtalk.side_results(f"{device}/{name}", run.counts[:, q], ok)
    v = readout_xtalk.verdict(sides)
    report["a"] = {
        "role": "primary",
        "verdict": v,
        "sides": {
            f"{s.name}:{s.side}": {
                "dp": s.dp.tolist(),
                "se_dp": s.se_dp.tolist(),
                "dE": s.de.tolist(),
                "r": s.r,
                "se_r": s.se_r,
                "tolerance": s.tolerance,
                "kappa": s.kappa,
                "informative": s.informative,
                "consistent": s.consistent,
            }
            for s in sides
        },
    }
    print(f"test a (primary): {v}")

    pairs = {}
    for device in data.DEVICES:
        cal = cals[device]
        run = data.load_run(data_dir, device, "c")
        for q, (pair, name) in enumerate(zip(run.pairs, run.names, strict=True)):
            qa, qb = pair[0], pair[-1]
            if min(cal.readout_r[qa], cal.readout_r[qb]) < readout_xtalk.READOUT_MIN:
                continue
            counts = run.counts[:, q]
            dp, sig = stats.signalling(counts.sum(axis=0))
            if np.max(np.abs(dp) / sig) < readout_xtalk.INFORMATIVE_Z:
                continue
            pairs[f"{device}/{name}"] = readout_xtalk.c_bound_z(counts)
    exceed = sum(z >= readout_xtalk.INFORMATIVE_Z for z in pairs.values())
    frac = exceed / len(pairs) if pairs else float("nan")
    report["c"] = {
        "role": "secondary",
        "bound_z": pairs,
        "fraction_exceeding": frac,
        "verdict": "model R cannot explain test c" if frac >= 0.5 else "not excluded",
    }
    print(f"test c (secondary): {exceed}/{len(pairs)} pairs exceed the model-R bound")
    out = Path("results")
    out.mkdir(exist_ok=True)
    (out / "readout.json").write_text(json.dumps(report, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1] if len(sys.argv) > 1 else "data")))
