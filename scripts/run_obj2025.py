"""Run the pre-registered blind test on the 2025 data (notes/09-preregistration-2025.md).

    python -I scripts/run_obj2025.py data

Frozen with the pre-registration; must not be edited before its first run.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

from nsreanalysis import obj2025, readout_xtalk, stats

LARGE = 1e-2  # P1: no |dP| this large anywhere (no group is near resonance)


def main(data_dir: Path) -> int:
    raw = data_dir / "raw" / "zenodo-15633320"
    ext = data_dir / "extracted" / "obj2025"
    report: dict = {"P1": {}, "P2_eagle": {}, "P3_heron": {}, "exploratory": {}}
    sides = {"eagle": [], "heron": []}
    exceed = []
    for device, (folder, groups, calib_file, family) in obj2025.RUNS.items():
        cal = obj2025.load_calibration(raw / calib_file)
        counts = obj2025.load_counts(ext / folder, len(groups))
        for g, qubits in enumerate(groups):
            a0, b0 = qubits[2], qubits[4]
            c = counts[:, g]
            name = f"{device}/G{g + 1}"
            dp, sig = stats.signalling(c.sum(axis=0))
            over = (np.abs(dp) - LARGE) / sig
            if np.any(over > 3):
                exceed.append(name)
            report["exploratory"][name] = {
                "dp": dp.tolist(),
                "sigma": sig.tolist(),
                "f_ab_mhz": (cal.freq_mhz[a0] - cal.freq_mhz[b0]) if cal.freq_mhz else None,
            }
            ok = min(cal.readout_r[a0], cal.readout_r[b0]) >= readout_xtalk.READOUT_MIN
            if family == "eagle":
                if abs(cal.freq_mhz[a0] - cal.freq_mhz[b0]) < readout_xtalk.OFF_RESONANCE_MHZ:
                    continue  # Sherbrooke G5 (11 MHz): reported, not tested
            sides[family] += readout_xtalk.side_results(name, c, ok)
    report["P1"] = {
        "groups_exceeding": exceed,
        "verdict": "supported" if not exceed else "refuted",
    }
    for key, fam in (("P2_eagle", "eagle"), ("P3_heron", "heron")):
        v = readout_xtalk.verdict(sides[fam])
        report[key] = {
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
                for s in sides[fam]
            },
        }
    print("P1 (no |dP| >= 1e-2):", report["P1"]["verdict"], report["P1"]["groups_exceeding"])
    print("P2 (Eagle, readout):", report["P2_eagle"]["verdict"])
    print("P3 (Heron, readout):", report["P3_heron"]["verdict"])
    out = Path("results")
    out.mkdir(exist_ok=True)
    (out / "obj2025.json").write_text(json.dumps(report, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1] if len(sys.argv) > 1 else "data")))
