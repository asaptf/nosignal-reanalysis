"""Exploratory follow-up to the 2025 blind test. Written after the run; not pre-registered.

    python -I scripts/explore_obj2025.py data

1. The side statistics of Sherbrooke group 5 that the frozen runner skipped
   (promised in PREREGISTRATION-2025.md).
2. For every Eagle group, the closest pair in frequency between one party's
   qubits (main or friends) and the other party's, from the calibration.
Writes results/obj2025_explore.json.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from nsreanalysis import obj2025, readout_xtalk

NAMES = ("A2", "A1", "A0", "M", "B0", "B1", "B2")


def main(data_dir: Path) -> int:
    raw = data_dir / "raw" / "zenodo-15633320"
    ext = data_dir / "extracted" / "obj2025"
    out: dict = {"sherbrooke_G5_sides": {}, "closest_cross_pairs": {}}

    folder, groups, calib_file, _ = obj2025.RUNS["sherbrooke"]
    cal = obj2025.load_calibration(raw / calib_file)
    counts = obj2025.load_counts(ext / folder, len(groups))
    for s in readout_xtalk.side_results("sherbrooke/G5", counts[:, 4], True):
        out["sherbrooke_G5_sides"][s.side] = {
            "dp": s.dp.tolist(),
            "dE": s.de.tolist(),
            "r": s.r,
            "se_r": s.se_r,
            "tolerance": s.tolerance,
            "kappa": s.kappa,
            "informative": s.informative,
            "consistent": s.consistent,
        }
        print(f"Sherbrooke G5 side {s.side}: r = {s.r * 1e4:.1f} ± {s.se_r * 1e4:.1f} (1e-4)")

    for device in ("brisbane", "sherbrooke"):
        folder, groups, calib_file, _ = obj2025.RUNS[device]
        cal = obj2025.load_calibration(raw / calib_file)
        for g, q in enumerate(groups, 1):
            f = {n: cal.freq_mhz[x] for n, x in zip(NAMES, q, strict=True)}
            cross = sorted(
                (abs(f[a] - f[b]), a, b) for a in ("A2", "A1", "A0") for b in ("B0", "B1", "B2")
            )
            key = f"{device}/G{g}"
            out["closest_cross_pairs"][key] = [
                {"pair": f"{a}-{b}", "detuning_mhz": round(d, 2)} for d, a, b in cross[:3]
            ]
            d, a, b = cross[0]
            print(f"{key:15s} closest Alice-Bob pair {a}-{b}: {d:6.1f} MHz")
    Path("results/obj2025_explore.json").write_text(json.dumps(out, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1] if len(sys.argv) > 1 else "data")))
