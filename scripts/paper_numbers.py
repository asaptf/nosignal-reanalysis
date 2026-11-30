"""Print every number quoted in paper/main.tex, recomputed from data and results.

    python -I scripts/paper_numbers.py data

Reads data/ (raw counts, calibrations) and results/*.json. Computes no
cross-pair statistic of the 2024 data. Writes results/paper_numbers.json.
"""

from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

import numpy as np
from scipy import stats as sps

from nsreanalysis import data, mirror, obj2025, stats

CALIB = {
    "kyoto": "ibm_kyoto_calibrations_2024-08-24T06_32_21Z.csv",
    "brisbane": "ibm_brisbane_calibrations_2024-08-16T08_11_39Z.csv",
    "sherbrooke": "ibm_sherbrooke_calibrations_2024-08-08T21_26_53Z.csv",
    "kyiv": "ibm_kyiv_calibrations_2024-08-26T06_36_15Z.csv",
}
OUT: dict = {}


def put(key: str, value, label: str = "") -> None:
    OUT[key] = value
    if isinstance(value, float):
        value = round(value, 6)
    print(f"{key:48s} {value}  {label}")


def ols(x, y):
    a = np.vstack([x, np.ones_like(x)]).T
    c, *_ = np.linalg.lstsq(a, y, rcond=None)
    s2 = np.sum((y - a @ c) ** 2) / (len(x) - 2)
    return float(c[0]), float(np.sqrt(s2 * np.linalg.inv(a.T @ a)[0, 0]))


def slope0(x, y):
    return float(x @ y / (x @ x))


def jackknife(f, items):
    n = len(items)
    jk = np.array([f(items[:i] + items[i + 1 :]) for i in range(n)])
    se = np.sqrt((n - 1) / n * np.sum((jk - jk.mean()) ** 2))
    return float(se)


def main(data_dir: Path) -> int:
    raw = data_dir / "raw" / "zenodo-13771265"
    rep = json.loads(Path("results/reproduction.json").read_text())
    mir = json.loads(Path("results/mirror.json").read_text())["b"]["pairs"]
    con = json.loads(Path("results/conservation.json").read_text())["a"]["pairs"]
    amp = json.loads(Path("results/amplitude.json").read_text())
    cals = {d: mirror.Calibration.from_csv(raw / CALIB[d]) for d in data.DEVICES}

    def fab(key, test):
        dev, pair = key.split("/")
        return rep[f"{dev}/{test}"]["pairs"][pair]["f_ab_mhz_calibration"]

    # --- reproduction
    put(
        "repro_max_dev_vs_summaries",
        max(v["max_abs_dev_vs_authors_summary"] for k, v in rep.items() if "/" in k),
    )

    # --- own-setting dependence, test b (raw)
    c_fix = c_diag = 0
    m_fix = m_diag = (0.0, "")
    n_pairs = 0
    for dev in data.DEVICES:
        run = data.load_run(data_dir, dev, "b")
        pa, pb, n = stats.marginals(run.counts.sum(0))
        for q, name in enumerate(run.names):
            n_pairs += 1

            def z(p, i, j, q=q, n=n):
                d = p[q, i] - p[q, j]
                return abs(d), abs(d) / np.sqrt(
                    p[q, i] * (1 - p[q, i]) / n[q, i] + p[q, j] * (1 - p[q, j]) / n[q, j]
                )

            fa, fza = z(pa, 0, 1)  # Alice own setting, Bob at 0
            fb, fzb = z(pb, 0, 2)  # Bob own setting, Alice at 0
            da, dza = z(pa, 0, 3)
            db, dzb = z(pb, 0, 3)
            c_fix += (fza > 3) or (fzb > 3)
            c_diag += (dza > 3) or (dzb > 3)
            for v, side in ((fa, "A"), (fb, "B")):
                if v > m_fix[0]:
                    m_fix = (float(v), f"{dev}/{name}:{side}")
            for v, side in ((da, "A"), (db, "B")):
                if v > m_diag[0]:
                    m_diag = (float(v), f"{dev}/{name}:{side}")
    put("own_setting_fixed_remote_pairs_gt3SE", f"{c_fix}/{n_pairs}")
    put("own_setting_fixed_remote_max", m_fix)
    put("own_setting_P00_minus_P11_pairs_gt3SE", f"{c_diag}/{n_pairs}")
    put("own_setting_P00_minus_P11_max", m_diag)

    # --- selection before/after readout cut
    for test, pairs in (("b", mir), ("a", con)):
        before = after = 0
        for dev in data.DEVICES:
            run = data.load_run(data_dir, dev, test)
            for q, name in enumerate(run.names):
                key = f"{dev}/{name}"
                if key not in pairs:
                    continue
                dp, sig = stats.signalling(run.counts[:, q].sum(0))
                if np.max(np.abs(dp) / sig) >= 5:
                    before += 1
                after += pairs[key]["informative"]
        put(f"selection_{test}_before_after_readout_cut", f"{before}/{after}")
    put(
        "sherbrooke117_corrected_bell_idle_max_1e4",
        (
            round(max(abs(x) for x in con["sherbrooke/117-118-119"]["dp"]) * 1e4, 1),
            round(max(abs(x) for x in mir["sherbrooke/117-118-119"]["dp"]) * 1e4, 1),
        ),
    )

    # --- mirror
    inf_b = [(k, p) for k, p in mir.items() if p["informative"]]
    xs = lambda ps: np.concatenate([[p["dp"][0], p["dp"][1]] for _, p in ps])  # noqa: E731
    ys = lambda ps: np.concatenate([[p["dp"][3], p["dp"][2]] for _, p in ps])  # noqa: E731
    f_m = lambda ps: slope0(xs(ps), ys(ps))  # noqa: E731
    k = f_m(inf_b)
    se = jackknife(f_m, inf_b)
    put("mirror_slope", k)
    put("mirror_slope_jackknife_2se", (round(k - 2 * se, 3), round(k + 2 * se, 3)))
    put("mirror_r", float(np.corrcoef(xs(inf_b), ys(inf_b))[0, 1]))
    loo = [f_m([kp for kp in inf_b if not kp[0].startswith(d)]) for d in data.DEVICES]
    put("mirror_slope_leave_device_out_range", (round(min(loo), 3), round(max(loo), 3)))
    zD = [max(abs(d) / s for d, s in zip(p["D"], p["se_D"], strict=True)) for _, p in inf_b]
    put("mirror_pairs_resid_gt3_gt5", (sum(z > 3 for z in zD), sum(z > 5 for z in zD)))
    for name, f_rel, f_abs in (
        ("frozen", 0.1, 1),
        ("J2MHz", 0.1, 0.25),
        ("no_abs", 0.1, 0),
        ("none", 0, 0),
    ):
        ok = 0
        for _, p in inf_b:
            peak = max(abs(x) for x in p["dp"])
            absterm = p["tolerance"] - 0.1 * peak
            tol = f_rel * peak + f_abs * absterm
            ok += all(abs(d) <= tol + 3 * s for d, s in zip(p["D"], p["se_D"], strict=True))
        put(f"mirror_consistent_{name}", f"{ok}/{len(inf_b)}")
    put("mirror_toothless", sum(p["tolerance"] >= max(abs(x) for x in p["dp"]) for _, p in inf_b))
    frac = []
    tot_in = tot = 0.0
    for _, p in inf_b:
        d = np.array(p["dp"])
        m = np.array([(d[0] + d[3]) / 2, (d[1] + d[2]) / 2])
        insq = 2 * (m @ m)  # squared norm of the projection on the mirror subspace
        frac.append(1 - insq / (d @ d))
        tot_in += insq
        tot += d @ d
    put("mirror_plane_pairs_ge95", f"{sum(f <= 0.05 for f in frac)}/{len(frac)}")
    put("mirror_plane_median_outside", float(np.median(frac)))
    put("mirror_pooled_inside", float(tot_in / tot))
    top = sorted(((max(abs(x) for x in p["D"]), k2, p["D"]) for k2, p in inf_b), reverse=True)[:6]
    put(
        "mirror_top6_residuals_1e4",
        [(k2, round(D[0] * 1e4, 1), round(D[1] * 1e4, 1)) for _, k2, D in top],
    )

    # --- conservation
    inf_a = [(k2, p) for k2, p in con.items() if p["informative"]]
    xa = lambda ps: np.array([p["dp"][0] + p["dp"][2] for _, p in ps])  # noqa: E731
    ya = lambda ps: np.array([p["dp"][1] + p["dp"][3] for _, p in ps])  # noqa: E731
    f_k = lambda ps: slope0(xa(ps), ya(ps))  # noqa: E731
    k = f_k(inf_a)
    se = jackknife(f_k, inf_a)
    put("K_frozen_slope", k)
    put("K_frozen_slope_jackknife_2se", (round(k - 2 * se, 3), round(k + 2 * se, 3)))
    loo = [f_k([kp for kp in inf_a if not kp[0].startswith(d)]) for d in data.DEVICES]
    put("K_slope_leave_device_out_range", (round(min(loo), 3), round(max(loo), 3)))
    ha = np.array([p["dp"][0] - p["dp"][1] for _, p in inf_a])
    hb = np.array([-(p["dp"][2] - p["dp"][3]) for _, p in inf_a])
    put("fig2_slope", slope0(ha, hb))
    vK = np.array([1, -1, 1, -1.0])
    put(
        "K_pooled_inside",
        float(
            1
            - sum((vK @ np.array(p["dp"])) ** 2 / 4 for _, p in inf_a)
            / sum(np.array(p["dp"]) @ np.array(p["dp"]) for _, p in inf_a)
        ),
    )
    # covariance-corrected counts for K and L
    c = 3 - 2 * np.sqrt(2)
    vL = np.array([1, c, -1, -c])
    s = lambda a, b: a + 2 * b  # noqa: E731

    def weights(v):
        wa, wb = np.zeros(4), np.zeros(4)
        # dP0* = pA[00]-pA[01]; dP1* = pA[10]-pA[11]; dP*0 = pB[00]-pB[10]; dP*1 = pB[01]-pB[11]
        wa[s(0, 0)] += v[0]
        wa[s(0, 1)] -= v[0]
        wa[s(1, 0)] += v[1]
        wa[s(1, 1)] -= v[1]
        wb[s(0, 0)] += v[2]
        wb[s(1, 0)] -= v[2]
        wb[s(0, 1)] += v[3]
        wb[s(1, 1)] -= v[3]
        return wa, wb

    counts_K = {"frozen": 0, "cov": 0}
    counts_L = {"frozen": 0, "cov": 0, "near_frozen": 0, "near_n": 0}
    for dev in data.DEVICES:
        cal = cals[dev]
        run = data.load_run(data_dir, dev, "a")
        for q, (pair, name) in enumerate(zip(run.pairs, run.names, strict=True)):
            p = con[f"{dev}/{name}"]
            if not p["informative"]:
                continue
            cq = run.counts[:, q]
            tot4 = cq.sum(0)
            n = tot4.sum(-1)
            pa = (tot4[:, 0] + tot4[:, 1]) / n
            pb = (tot4[:, 0] + tot4[:, 2]) / n
            ppp = tot4[:, 0] / n
            ra, rb = 1 / cal.readout_r[pair[0]], 1 / cal.readout_r[pair[-1]]
            corr = np.array([ra, ra, rb, rb])
            dpj, _ = stats.signalling(cq)
            dpj = dpj * corr
            for v, store, key in ((vK, counts_K, "K"), (vL, counts_L, "L")):
                wa, wb = weights(v)
                var = (
                    (wa * ra) ** 2 * pa * (1 - pa)
                    + (wb * rb) ** 2 * pb * (1 - pb)
                    + 2 * wa * ra * wb * rb * (ppp - pa * pb)
                ) / n
                jse = (dpj @ v).std(ddof=1) / np.sqrt(len(dpj))
                val = p["K"] if key == "K" else p["L_secondary"]
                frozen_se = p["se_K"] if key == "K" else p["se_L"]
                store["frozen"] += int(abs(val) / frozen_se > 3)
                store["cov"] += int(abs(val) / max(jse, np.sqrt(var.sum())) > 3)
                if key == "L" and abs(fab(f"{dev}/{name}", "a")) <= 12:
                    store["near_n"] += 1
                    store["near_frozen"] += abs(val) / frozen_se > 3
    put("K_gt3SE_frozen_cov", (counts_K["frozen"], counts_K["cov"]))
    put("L_gt3SE_frozen_cov", (counts_L["frozen"], counts_L["cov"]))
    put("L_gt3SE_near12MHz", f"{counts_L['near_frozen']}/{counts_L['near_n']}")
    Q, _ = np.linalg.qr(np.vstack([vK, vL]).T)
    for cut in (12, 25, 1e9):
        fr = []
        for k2, p in inf_a:
            if abs(fab(k2, "a")) > cut:
                continue
            d = np.array(p["dp"])
            fr.append(np.sum((Q.T @ d) ** 2) / (d @ d))
        fr = np.array(fr)
        put(
            f"KL_plane_ge95_cut{int(min(cut, 999))}",
            f"{(fr <= 0.05).sum()}/{len(fr)} median_out {np.median(fr):.4f}",
        )

    # --- amplitude
    rows_b, rows_a = amp["rows_b"], amp["rows_a"]

    def fit(rows):
        x = np.log10([abs(r["f_ab_mhz"]) for r in rows])
        y = np.log10([r["R"] for r in rows])
        return ols(x, y)

    put("amp_idle_informative", fit([r for r in rows_b if r["informative"]]))
    rb_cut = [r for r in rows_b if abs(r["f_ab_mhz"]) < 25 and r["R"] > 0]
    put("amp_idle_below25_all", (len(rb_cut), fit(rb_cut)))
    rb_cut_ro = []
    for r in rb_cut:
        dev, pair = r["pair"].split("/")
        cal = cals[dev]
        qs = [int(x) for x in pair.split("-")]
        if min(cal.readout_r[qs[0]], cal.readout_r[qs[-1]]) >= 0.8:
            rb_cut_ro.append(r)
    put("amp_idle_below25_readout_ok", (len(rb_cut_ro), fit(rb_cut_ro)))
    put("amp_bell_informative_below25", fit([r for r in rows_a if abs(r["f_ab_mhz"]) < 25]))
    proj = np.eye(4) - np.outer(vK, vK) / 4
    ra_all, ra_ro = [], []
    for k2, p in con.items():
        f = abs(fab(k2, "a"))
        if f >= 25:
            continue
        R = float(np.linalg.norm(proj @ np.array(p["dp"])) / 2)
        row = {"f_ab_mhz": f, "R": R}
        ra_all.append(row)
        dev, pair = k2.split("/")
        qs = [int(x) for x in pair.split("-")]
        if min(cals[dev].readout_r[qs[0]], cals[dev].readout_r[qs[-1]]) >= 0.8:
            ra_ro.append(row)
    put("amp_bell_below25_all", (len(ra_all), fit(ra_all)))
    put("amp_bell_below25_readout_ok", (len(ra_ro), fit(ra_ro)))
    inf_rows = [r for r in rows_b if r["informative"]]
    rd = np.array([r["R"] * abs(r["f_ab_mhz"]) * 1e3 for r in inf_rows])
    put(
        "amp_idle_Rdelta_khz_median_iqr",
        (
            round(float(np.median(rd)), 1),
            round(float(np.quantile(rd, 0.25)), 1),
            round(float(np.quantile(rd, 0.75)), 1),
        ),
    )
    below10 = [r for r in rows_b if r["informative"] and abs(r["f_ab_mhz"]) < 10]
    rho, pval = sps.spearmanr([abs(r["f_ab_mhz"]) for r in below10], [r["R"] for r in below10])
    put("amp_idle_below10_spearman", (len(below10), round(float(rho), 2), float(pval)))
    put("amp_idle_slope_below10", fit(below10))
    put(
        "amp_idle_beyond22",
        [
            (
                r["pair"],
                round(abs(r["f_ab_mhz"]), 1),
                round(r["R"] * 1e4, 1),
                round(0.028 / abs(r["f_ab_mhz"]) * 1e4, 1),
            )
            for r in sorted(rows_b, key=lambda r: abs(r["f_ab_mhz"]))
            if 22 < abs(r["f_ab_mhz"]) < 120
        ],
    )
    put("max_detuning_informative_idle", max(abs(r["f_ab_mhz"]) for r in inf_rows))
    # Bell / idle amplitude ratio
    a_by = {r["pair"]: r for r in rows_a}
    rat = sorted((a_by[r["pair"]]["R"] / r["R"], r["pair"]) for r in inf_rows if r["pair"] in a_by)
    v = np.array([x for x, _ in rat])
    put(
        "ratio_bell_idle_n_median_iqr",
        (
            len(v),
            round(float(np.median(v)), 2),
            round(float(np.quantile(v, 0.25)), 2),
            round(float(np.quantile(v, 0.75)), 2),
        ),
    )
    put("ratio_bell_idle_lowest3", [(k2, round(x, 2)) for x, k2 in rat[:3]])

    # --- leak bound from CHSH: Alice-side and Bob-side norms, Bell vs idle
    out = []
    for k2, p in con.items():
        if k2 not in mir or not (p["informative"] and mir[k2]["informative"]):
            continue
        f = abs(fab(k2, "a"))
        S = rep[f"{k2.split('/')[0]}/a"]["pairs"][k2.split("/")[1]]["chsh"]
        if S <= 2:
            continue
        rmax = float(np.sqrt(max(0.0, 2 - S**2 / 4)))
        db, di = np.array(p["dp"]), np.array(mir[k2]["dp"])
        ratios = [
            np.linalg.norm(db[:2]) / np.linalg.norm(di[:2]),
            np.linalg.norm(db[2:]) / np.linalg.norm(di[2:]),
        ]
        out.append(
            (
                f,
                k2,
                round(S, 3),
                round(rmax, 2),
                round(float(min(ratios)), 2),
                round(float(max(ratios)), 2),
            )
        )
    out.sort()
    put(
        "leak_bound_closest5",
        out[:5],
        "(|Δ|, pair, S, |r|max, min and max of Bell/idle side-norm ratio)",
    )
    put(
        "leak_bound_pairs_exceeding",
        f"{sum(r[4] > r[3] for r in out)}/{len(out)} (both sides above |r|max)",
    )

    # --- 2025 six-bit numbers
    chars = {"B0": 0, "B2": 1, "B1": 2, "A0": 3, "A1": 4, "A2": 5}
    over = []
    for dev, (folder, groups, _calf, _fam) in obj2025.RUNS.items():
        files = obj2025.job_files(data_dir / "extracted" / "obj2025" / folder)
        zc = np.zeros((len(files), len(groups), 4, 6))
        nn = np.zeros((len(files), len(groups), 4))
        for j, fpath in enumerate(files):
            with fpath.open(newline="") as fh:
                for row in csv.DictReader(fh):
                    q, i = int(row["q"]), int(row["i"])
                    for col, val in row.items():
                        if col and len(col) == 6 and set(col) <= {"0", "1"} and val:
                            kk = int(float(val))
                            nn[j, q, i] += kk
                            for b, nm in enumerate(chars):
                                if col[chars[nm]] == "0":
                                    zc[j, q, i, b] += kk
        pj = zc / nn[..., None]
        for g in range(len(groups)):
            for b, nm in enumerate(chars):
                x = pj[:, g, :, b]
                if nm.startswith("A"):
                    cc = np.stack(
                        [x[:, s(0, 0)] - x[:, s(0, 1)], x[:, s(1, 0)] - x[:, s(1, 1)]], -1
                    )
                else:
                    cc = np.stack(
                        [x[:, s(0, 0)] - x[:, s(1, 0)], x[:, s(0, 1)] - x[:, s(1, 1)]], -1
                    )
                m = cc.mean(0)
                if np.max(np.abs(m)) > 0.01:
                    over.append((f"{dev}/G{g + 1}", nm, round(float(m[np.argmax(np.abs(m))]), 5)))
    put("bits_2025_above_1e-2", over)

    # topology facts
    cal = obj2025.load_calibration(
        data_dir
        / "raw"
        / "zenodo-15633320"
        / "ibm_sherbrooke_calibrations_2025-04-08T15_16_09Z.csv"
    )
    sh25 = mirror.Calibration(cal.freq_mhz, cal.readout_r, {})
    with (
        data_dir
        / "raw"
        / "zenodo-15633320"
        / "ibm_sherbrooke_calibrations_2025-04-08T15_16_09Z.csv"
    ).open(newline="") as fh:
        for row in csv.DictReader(fh):
            for item in row["ECR error "].split(";"):
                if "_" in item:
                    a, b = (int(t) for t in item.split(":")[0].split("_"))
                    sh25.edges.setdefault(a, set()).add(b)
                    sh25.edges.setdefault(b, set()).add(a)
    put("sherbrooke2025_G3_A0_to_B1_path", sh25.path(41, 59))
    k24 = cals["kyoto"]
    put("kyoto_80_91_90_is_chain", (91 in k24.edges.get(80, set()), 90 in k24.edges.get(91, set())))
    put("kyoto_80_79_91_is_chain", (79 in k24.edges.get(80, set()), 91 in k24.edges.get(79, set())))
    put(
        "eagle_G4_B2_freq_86_88_brisbane_sherbrooke",
        [
            (
                round(
                    obj2025.load_calibration(data_dir / "raw" / "zenodo-15633320" / f).freq_mhz[q],
                    1,
                )
            )
            for f in (
                "ibm_brisbane_calibrations_2025-04-08T20_52_35Z.csv",
                "ibm_sherbrooke_calibrations_2025-04-08T15_16_09Z.csv",
            )
            for q in (86, 88)
        ],
    )

    Path("results/paper_numbers.json").write_text(json.dumps(OUT, indent=1, default=str) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1] if len(sys.argv) > 1 else "data")))
