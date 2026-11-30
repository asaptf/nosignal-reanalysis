"""Exploratory follow-up to the frozen conservation test. Not part of the pre-registered decision.

    python -I scripts/explore_conservation.py

Reads results/conservation.json and results/reproduction.json and reports:
  * the slope on pairs whose tolerance was narrower than the signal;
  * |K| against its statistical error, without the model tolerance;
  * the two halves of K, H_A = dP0* - dP1* and H_B = dP*0 - dP*1. A leak in
    which each party's marginal depends only on the other's setting also gives
    K = 0, but with both halves zero; exchange gives H_A = -H_B, both large;
  * K against |f_A - f_B|;
  * the secondary relation L.
Writes results/conservation_explore.json.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np


def fit(ps: list[dict]) -> tuple[float, float]:
    x = np.array([p["dp"][0] + p["dp"][2] for p in ps])
    y = np.array([p["dp"][1] + p["dp"][3] for p in ps])
    return float(x @ y / (x @ x)), float(np.corrcoef(x, y)[0, 1])


def main() -> int:
    frozen = json.loads(Path("results/conservation.json").read_text())
    repro = json.loads(Path("results/reproduction.json").read_text())
    out: dict = {}
    for test in ("a", "c"):
        rows = []
        for name, p in frozen[test]["pairs"].items():
            if not p["informative"]:
                continue
            dp = np.array(p["dp"])
            se = np.array(p["se_dp"])
            h_a, h_b = dp[0] - dp[1], dp[2] - dp[3]
            se_h = float(np.hypot(se[0], se[1]))
            rows.append(
                {
                    "pair": name,
                    "f_ab_mhz": repro[f"{name.split('/')[0]}/{test}"]["pairs"][name.split("/")[1]][
                        "f_ab_mhz_calibration"
                    ],
                    "max_abs_dp": float(np.abs(dp).max()),
                    "K": p["K"],
                    "z_K": abs(p["K"]) / p["se_K"],
                    "H_A": float(h_a),
                    "H_B": float(h_b),
                    "z_H_A": float(abs(h_a) / se_h),
                    "L": p["L_secondary"],
                    "z_L": abs(p["L_secondary"]) / p["se_L"],
                    "toothless": p["toothless"],
                    "dp": p["dp"],
                }
            )
        ps = rows
        sharp = [r for r in rows if not r["toothless"]]
        k_all, c_all = fit(ps)
        res = {
            "slope_all": k_all,
            "corr_all": c_all,
            "n_sharp": len(sharp),
            "pairs_K_over_3_se": sum(r["z_K"] > 3 for r in rows),
            "pairs_L_over_3_se": sum(r["z_L"] > 3 for r in rows),
            "n": len(rows),
            "pairs": rows,
        }
        if len(sharp) >= 2:
            res["slope_sharp"], res["corr_sharp"] = fit(sharp)
        out[test] = res
        print(f"test {test}: slope all {k_all:.3f} (r {c_all:.3f})", end="")
        if "slope_sharp" in res:
            print(
                f"; non-toothless {len(sharp)}: {res['slope_sharp']:.3f}",
                f"(r {res['corr_sharp']:.3f})",
            )
        else:
            print()
        print(
            f"   |K| > 3 SE in {res['pairs_K_over_3_se']}/{len(rows)};",
            f"|L| > 3 SE in {res['pairs_L_over_3_se']}/{len(rows)}",
        )
        print("   pair                     |fA-fB|  max|dP|      H_A      H_B        K   z_K")
        for r in sorted(rows, key=lambda r: abs(r["f_ab_mhz"])):
            print(
                f"   {r['pair']:24s} {abs(r['f_ab_mhz']):7.1f} {r['max_abs_dp'] * 1e4:8.1f} "
                f"{r['H_A'] * 1e4:8.1f} {r['H_B'] * 1e4:8.1f} {r['K'] * 1e4:8.1f} {r['z_K']:5.1f}"
            )
    Path("results/conservation_explore.json").write_text(json.dumps(out, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
