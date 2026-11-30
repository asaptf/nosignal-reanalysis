"""Figures for the paper, from results/*.json and the 2025 raw counts.

    python -I scripts/make_figures.py data

Writes paper/figures/fig{1..4}.pdf and .png.
"""

from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from nsreanalysis import obj2025  # noqa: E402

OUT = Path("paper/figures")
C1, C2 = "#2a78d6", "#eb6834"  # validated categorical slots 1 and 2
INK, MUTED, GRID = "#0b0b0b", "#52514e", "#d9d8d4"
MARKERS = {"kyoto": "o", "brisbane": "s", "sherbrooke": "^", "kyiv": "D"}
NAMES = {"kyoto": "Kyoto", "brisbane": "Brisbane", "sherbrooke": "Sherbrooke", "kyiv": "Kyiv"}

plt.rcParams.update(
    {
        "font.size": 8,
        "axes.labelsize": 8,
        "legend.fontsize": 7,
        "xtick.labelsize": 7,
        "ytick.labelsize": 7,
        "axes.edgecolor": MUTED,
        "axes.labelcolor": INK,
        "xtick.color": MUTED,
        "ytick.color": MUTED,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "savefig.bbox": "tight",
        "savefig.pad_inches": 0.02,
    }
)


def save(fig, name: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{name}.pdf")
    fig.savefig(OUT / f"{name}.png", dpi=300)
    plt.close(fig)


def identity_scatter(ax, pts, xlabel, ylabel):
    lim = max(abs(v) for _, x, y in pts for v in (x, y)) * 1.08
    ax.plot([-lim, lim], [-lim, lim], color=MUTED, lw=1, zorder=1)
    ax.axhline(0, color=GRID, lw=0.6, zorder=0)
    ax.axvline(0, color=GRID, lw=0.6, zorder=0)
    for dev, m in MARKERS.items():
        xs = [x for d, x, _ in pts if d == dev]
        ys = [y for d, _, y in pts if d == dev]
        ax.scatter(
            xs,
            ys,
            s=16,
            marker=m,
            facecolor=C1,
            edgecolor="#fcfcfb",
            lw=0.5,
            label=NAMES[dev],
            zorder=3,
        )
    ax.set_xlim(-lim, lim)
    ax.set_ylim(-lim, lim)
    ax.set_aspect("equal")
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.legend(frameon=False, loc="upper left", handletextpad=0.2, borderaxespad=0.2)


def fig1_mirror() -> None:
    pairs = json.loads(Path("results/mirror.json").read_text())["b"]["pairs"]
    pts = []
    for key, p in pairs.items():
        if not p["informative"]:
            continue
        dev = key.split("/")[0]
        dp = np.array(p["dp"]) * 1e3
        pts += [(dev, dp[0], dp[3]), (dev, dp[1], dp[2])]
    fig, ax = plt.subplots(figsize=(3.3, 3.3))
    identity_scatter(
        ax,
        pts,
        r"Alice: $\delta P_{0*}$, $\delta P_{1*}$  ($10^{-3}$)",
        r"Bob: $\delta P_{*1}$, $\delta P_{*0}$  ($10^{-3}$)",
    )
    save(fig, "fig1")


def fig2_conservation() -> None:
    pairs = json.loads(Path("results/conservation.json").read_text())["a"]["pairs"]
    pts = []
    for key, p in pairs.items():
        if not p["informative"]:
            continue
        dp = np.array(p["dp"]) * 1e3
        pts.append((key.split("/")[0], dp[0] - dp[1], -(dp[2] - dp[3])))
    fig, ax = plt.subplots(figsize=(3.3, 3.3))
    identity_scatter(
        ax,
        pts,
        r"$\delta P_{0*}-\delta P_{1*}$  ($10^{-3}$)",
        r"$-(\delta P_{*0}-\delta P_{*1})$  ($10^{-3}$)",
    )
    save(fig, "fig2")


def fig3_amplitude() -> None:
    amp = json.loads(Path("results/amplitude.json").read_text())
    rows_b = [r for r in amp["rows_b"] if r["R"] > 0]
    inf_b = [r for r in rows_b if r["informative"]]
    rest_b = [r for r in rows_b if not r["informative"]]
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(6.8, 2.7), gridspec_kw={"wspace": 0.38})

    # (a) idle amplitude against detuning, all pairs
    d_in = np.logspace(np.log10(0.3), np.log10(22), 50)
    d_out = np.logspace(np.log10(22), np.log10(400), 30)
    ax.fill_between(d_in, 0.0199 / d_in, 0.0432 / d_in, color=GRID, alpha=0.5, lw=0, zorder=0)
    ax.plot(d_in, 0.028 / d_in, color=MUTED, lw=1, zorder=1)
    ax.plot(d_out, 0.028 / d_out, color=MUTED, lw=1, ls=(0, (3, 2)), zorder=1)
    ax.axvline(22, color=GRID, lw=0.8, zorder=0)
    ax.axhline(1.25e-4, color=MUTED, lw=0.8, ls=(0, (1, 2)), zorder=0)
    ax.scatter(
        [abs(r["f_ab_mhz"]) for r in inf_b],
        [r["R"] for r in inf_b],
        s=16,
        marker="o",
        facecolor=C1,
        edgecolor="#fcfcfb",
        lw=0.5,
        label=f"selected ({len(inf_b)} pairs)",
        zorder=3,
    )
    ax.scatter(
        [abs(r["f_ab_mhz"]) for r in rest_b],
        [r["R"] for r in rest_b],
        s=16,
        marker="o",
        facecolor="none",
        edgecolor=C1,
        lw=0.8,
        label=f"not selected ({len(rest_b)})",
        zorder=3,
    )
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(0.3, 400)
    ax.set_xlabel(r"$|f_A-f_B|$  (MHz)")
    ax.set_ylabel(r"idle-test amplitude $R$")
    ax.text(0.03, 0.04, "(a)", transform=ax.transAxes, color=INK, fontsize=8)
    ax.text(24, 2.2e-2, "22 MHz", color=MUTED, fontsize=6.5, va="top")
    ax.text(0.35, 1.4e-4, "typical noise", color=MUTED, fontsize=6.5, va="bottom")
    ax.text(0.45, 2.5e-3, r"$28\,\mathrm{kHz}/|f_A-f_B|$", color=MUTED, fontsize=7, va="top")
    ax.legend(frameon=False, loc="upper right", handletextpad=0.2)

    # (b) Bell-test amplitude against idle-test amplitude, same pair
    a_by = {r["pair"]: r for r in amp["rows_a"]}
    pts = [(r["pair"], r["R"], a_by[r["pair"]]["R"]) for r in inf_b if r["pair"] in a_by]
    lo, hi = 4e-4, 0.07
    bx.plot([lo, hi], [lo, hi], color=MUTED, lw=1, zorder=1)
    bx.scatter(
        [x for _, x, _ in pts],
        [y for _, _, y in pts],
        s=16,
        marker="s",
        facecolor=C2,
        edgecolor="#fcfcfb",
        lw=0.5,
        zorder=3,
    )
    worst = sorted(pts, key=lambda p: p[2] / p[1])[:3]
    for pair, x, y in worst:
        dev, q = pair.split("/")
        bx.annotate(
            f"{NAMES[dev]} {q}",
            (x, y),
            xytext=(5, -2),
            textcoords="offset points",
            fontsize=6.5,
            color=INK,
            va="top",
        )
    bx.set_xscale("log")
    bx.set_yscale("log")
    bx.set_xlim(lo, hi)
    bx.set_ylim(lo, hi)
    bx.set_aspect("equal")
    bx.set_xlabel(r"idle-test amplitude $R$")
    bx.set_ylabel(r"Bell-test amplitude $R$")
    bx.text(0.03, 0.92, f"(b)  {len(pts)} pairs", transform=bx.transAxes, color=INK, fontsize=8)
    bx.text(
        0.3, 0.5, "Bell = idle", transform=bx.transAxes, color=MUTED, fontsize=6.5, rotation=45
    )
    save(fig, "fig3")


CH = {"B0": 0, "B2": 1, "B1": 2, "A0": 3, "A1": 4, "A2": 5}


def six_bit(device: str, data_dir: Path):
    folder, groups, _, _ = obj2025.RUNS[device]
    files = obj2025.job_files(data_dir / "extracted" / "obj2025" / folder)
    z = np.zeros((len(files), len(groups), 4, 6))
    n = np.zeros((len(files), len(groups), 4))
    xa = np.zeros_like(n)
    xb = np.zeros_like(n)
    e = np.zeros_like(n)
    names = list(CH)
    sg = {"0": 1.0, "1": -1.0}
    for j, f in enumerate(files):
        with f.open(newline="") as fh:
            for row in csv.DictReader(fh):
                q, i = int(row["q"]), int(row["i"])
                for col, v in row.items():
                    if not (col and len(col) == 6 and set(col) <= {"0", "1"} and v):
                        continue
                    k = int(float(v))
                    n[j, q, i] += k
                    for b, nm in enumerate(names):
                        if col[CH[nm]] == "0":
                            z[j, q, i, b] += k
                    a0, a1, a2 = sg[col[3]], sg[col[4]], sg[col[5]]
                    b0, b1, b2 = sg[col[0]], sg[col[2]], sg[col[1]]
                    xa[j, q, i] += k * (a0 - (a1 + a2) / 2) / 2
                    xb[j, q, i] += k * (b0 - (b1 + b2) / 2) / 2
                    e[j, q, i] += k * a0 * b0
    return names, z / n[..., None], xa / n, xb / n, e / n


def s(a, b):
    return a + 2 * b


def fig4_2025(data_dir: Path) -> None:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.8, 2.5), gridspec_kw={"width_ratios": [1.1, 1]})
    # (a) largest shift on each bit, Sherbrooke groups 1 and 3
    names, p, xa, xb, e = six_bit("sherbrooke", data_dir)
    order = ["A0", "A1", "A2", "B0", "B1", "B2"]
    width = 0.38
    for gi, (g, label, off) in enumerate([(0, "group 1", -width / 2), (2, "group 3", width / 2)]):
        vals, errs = [], []
        for nm in order:
            b = names.index(nm)
            pj = p[:, g, :, b]
            if nm.startswith("A"):
                c = np.stack([pj[:, s(0, 0)] - pj[:, s(0, 1)], pj[:, s(1, 0)] - pj[:, s(1, 1)]], -1)
            else:
                c = np.stack([pj[:, s(0, 0)] - pj[:, s(1, 0)], pj[:, s(0, 1)] - pj[:, s(1, 1)]], -1)
            m = c.mean(0)
            k = int(np.argmax(np.abs(m)))
            vals.append(abs(m[k]) * 1e3)
            errs.append(c[:, k].std(ddof=1) / np.sqrt(len(c)) * 1e3)
        x = np.arange(len(order)) + off
        ax1.bar(
            x,
            vals,
            width=width * 0.92,
            color=[C1, C2][gi],
            label=f"Sherbrooke {label}",
            yerr=errs,
            error_kw={"lw": 0.8, "ecolor": INK, "capsize": 1.5},
        )
    ax1.set_xticks(np.arange(len(order)), order)
    ax1.set_ylabel(r"largest $|\delta P|$ on the bit  ($10^{-3}$)")
    ax1.legend(frameon=False, loc="upper left")
    ax1.text(-0.18, 1.02, "(a)", transform=ax1.transAxes, fontsize=8)
    # (b) post-copy component: main bit minus mean of its copies,
    #     along and across the change of the A0-B0 correlation
    rows = []
    for dev, g in (("brisbane", 2), ("sherbrooke", 1), ("sherbrooke", 5)):
        _, _, xa, xb, e = six_bit(dev, data_dir)
        for side, x in (("A", xa[:, g]), ("B", xb[:, g])):
            if side == "A":
                c = np.stack([x[:, s(0, 0)] - x[:, s(0, 1)], x[:, s(1, 0)] - x[:, s(1, 1)]], -1)
                de = np.stack(
                    [e[:, g, s(0, 0)] - e[:, g, s(0, 1)], e[:, g, s(1, 0)] - e[:, g, s(1, 1)]], -1
                )
            else:
                c = np.stack([x[:, s(0, 0)] - x[:, s(1, 0)], x[:, s(0, 1)] - x[:, s(1, 1)]], -1)
                de = np.stack(
                    [e[:, g, s(0, 0)] - e[:, g, s(1, 0)], e[:, g, s(0, 1)] - e[:, g, s(1, 1)]], -1
                )
            u = de.mean(0) / np.linalg.norm(de.mean(0))
            perp = np.array([-u[1], u[0]])
            along, ort = c @ u, c @ perp
            jn = np.sqrt(len(c))
            label = f"{NAMES[dev]} G{g + 1}, {'Alice' if side == 'A' else 'Bob'}"
            rows.append(
                (
                    label,
                    along.mean() * 1e4,
                    along.std(ddof=1) / jn * 1e4,
                    ort.mean() * 1e4,
                    ort.std(ddof=1) / jn * 1e4,
                )
            )
    y = np.arange(len(rows))
    ax2.axvline(0, color=GRID, lw=0.8)
    ax2.errorbar(
        [r[1] for r in rows],
        y + 0.12,
        xerr=[r[2] for r in rows],
        fmt="o",
        ms=4,
        color=C1,
        lw=0.8,
        label="along correlation change",
    )
    ax2.errorbar(
        [r[3] for r in rows],
        y - 0.12,
        xerr=[r[4] for r in rows],
        fmt="s",
        ms=4,
        mfc="#fcfcfb",
        color=C2,
        lw=0.8,
        label="perpendicular",
    )
    ax2.set_yticks(y, [r[0] for r in rows])
    ax2.invert_yaxis()
    ax2.set_xlabel(r"main bit minus copies  ($10^{-4}$)")
    ax2.legend(frameon=False, loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2)
    ax2.text(-0.55, 1.02, "(b)", transform=ax2.transAxes, fontsize=8)
    fig.tight_layout(w_pad=2.0)
    save(fig, "fig4")


def main(data_dir: Path) -> int:
    fig1_mirror()
    fig2_conservation()
    fig3_amplitude()
    fig4_2025(data_dir)
    print("wrote", sorted(p.name for p in OUT.iterdir()))
    return 0


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1] if len(sys.argv) > 1 else "data")))
