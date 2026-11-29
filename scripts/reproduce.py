"""Step 1: rebuild every published no-signalling number from the raw counts.

    python -I scripts/reproduce.py data

Compares, for every (device, test):
  * raw counts -> dP and CHSH, against the authors' summary files (bellan.py output);
  * the same, against Tables II-IX of arXiv:2409.11348v2, to the printed precision;
  * f_A - f_B from the calibration snapshots on Zenodo, against the tables' last column.
Writes results/reproduction.json.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

from nsreanalysis import data, published, stats

CALIB = {
    "kyoto": "ibm_kyoto_calibrations_2024-08-24T06_32_21Z.csv",
    "brisbane": "ibm_brisbane_calibrations_2024-08-16T08_11_39Z.csv",
    "sherbrooke": "ibm_sherbrooke_calibrations_2024-08-08T21_26_53Z.csv",
    "kyiv": "ibm_kyiv_calibrations_2024-08-26T06_36_15Z.csv",
}


def paper_key(pair: tuple[int, ...]) -> str:
    return "-".join(map(str, pair))


def main(data_dir: Path) -> int:
    raw = data_dir / "raw" / "zenodo-13771265"
    tables = published.paper_tables(data_dir / "paper" / "paper.txt")
    report: dict = {}
    problems: list[str] = []
    for device in data.DEVICES:
        freq = published.calibration_frequencies(raw / CALIB[device])
        for test in data.TESTS:
            run = data.load_run(data_dir, device, test)
            total = run.counts.sum(axis=0)
            dp, sig = stats.signalling(total)
            bell = stats.chsh(total)
            summary = published.authors_summary(raw / data.RUNS[(device, test)][1])
            table = tables.get((device, test), {})
            key = f"{device}/{test}"
            entry = {
                "jobs": int(run.counts.shape[0]),
                "trials_per_setting": int(total[0, 0].sum()),
                "pairs": {},
            }
            # authors' summary: match by pair index
            if len(summary) != len(run.pairs):
                problems.append(f"{key}: {len(summary)} pairs in summary, {len(run.pairs)} in data")
            max_dev_summary = 0.0
            for q, s in enumerate(summary):
                d = np.abs(np.array(s["dp"]) - dp[q])
                max_dev_summary = max(max_dev_summary, float(d.max()), abs(s["bell"] - bell[q]))
                if s["trials"] != int(total[q, 0].sum()):
                    problems.append(f"{key} pair {q}: trials {s['trials']} vs {total[q, 0].sum()}")
            entry["max_abs_dev_vs_authors_summary"] = max_dev_summary
            # paper tables: match by qubit names
            matched, outside = 0, []
            names = set()
            for q, pair in enumerate(run.pairs):
                name = paper_key(pair)
                names.add(name)
                a, b = pair[0], pair[-1]
                rec = {
                    "dp_1e-4": (dp[q] * 1e4).round(4).tolist(),
                    "sigma_1e-4": (sig[q] * 1e4).round(4).tolist(),
                    "chsh": round(float(bell[q]), 5),
                    "f_ab_mhz_calibration": round(freq[a] - freq[b], 3),
                    "in_paper": name in table,
                }
                if name in table:
                    t = table[name]
                    for k in range(4):
                        if abs(t["dp"][k] - dp[q, k] * 1e4) > t["tol"][k] + 1e-9:
                            outside.append(
                                f"{name} dP[{k}] paper {t['dp'][k]} ours {dp[q, k] * 1e4:.4g}"
                            )
                        else:
                            matched += 1
                    rec["f_ab_mhz_paper"] = t["f_ab_mhz"]
                entry["pairs"][name] = rec
            entry["paper_values_matched"] = matched
            entry["paper_values_outside_rounding"] = outside
            entry["pairs_only_in_data"] = sorted(names - set(table))
            entry["pairs_only_in_paper"] = sorted(set(table) - names)
            report[key] = entry
            print(
                f"{key:14s} jobs={entry['jobs']:3d} pairs={len(run.pairs):2d} "
                f"vs summary max|d|={max_dev_summary:.1e}  paper matched={matched:3d} "
                f"outside={len(outside)} only-data={entry['pairs_only_in_data']} "
                f"only-paper={entry['pairs_only_in_paper']}"
            )
            for o in outside:
                print("     ", o)
    report["problems"] = problems
    for p in problems:
        print("PROBLEM", p)
    out = Path("results")
    out.mkdir(exist_ok=True)
    (out / "reproduction.json").write_text(json.dumps(report, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1] if len(sys.argv) > 1 else "data")))
