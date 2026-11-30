"""Loader and pipeline for the 2025 data, on synthetic files in the authors' format only."""

import csv
import itertools

import numpy as np

from nsreanalysis import obj2025, readout_xtalk, stats
from tests.test_readout_xtalk import bell_rho, joint, readout_matrix

ALL = ["".join(p) for p in itertools.product("01", repeat=6)]


def bits(a0: int, b0: int, rng) -> str:
    # left to right: B0 B2 B1 A0 A1 A2; friends copy with occasional errors
    f = lambda x: str(x ^ int(rng.random() < 0.02))  # noqa: E731
    return f"{b0}{f(b0)}{f(b0)}{a0}{f(a0)}{f(a0)}"


def write_campaign(folder, probs_per_group, rng, jobs=20, shots=200_000):
    folder.mkdir(parents=True)
    for j in range(jobs):
        rows = []
        for q, p in enumerate(probs_per_group):
            for i in range(4):
                n = rng.multinomial(shots, p[i] / p[i].sum())
                row = dict.fromkeys(ALL, 0)
                for k, cnt in enumerate(n):
                    a0, b0 = divmod(k, 2)
                    for _ in range(int(cnt) // 1000):
                        row[bits(a0, b0, rng)] += 1000
                    row[bits(a0, b0, rng)] += int(cnt) % 1000
                row.update(i=i, q=q)
                rows.append(row)
        with (folder / f"results_tests_{j}.csv").open("w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=["", *ALL, "i", "q"])
            w.writeheader()
            for k, r in enumerate(rows):
                w.writerow({"": k, **r})


def test_outcome_index_uses_a0_and_b0_only():
    assert obj2025.outcome_index("000000") == 0
    assert obj2025.outcome_index("000011") == 0  # Alice's friends set, A0 = 0
    assert obj2025.outcome_index("000100") == 2  # A0 = 1
    assert obj2025.outcome_index("100000") == 1  # B0 = 1
    assert obj2025.outcome_index("011011") == 0  # friends only


def test_loader_recovers_signalling_and_pipeline_supports_readout(tmp_path):
    rng = np.random.default_rng(7)
    probs = [
        joint(bell_rho(0.2, th=-np.pi / 2 + 0.1, damp=0.05)) @ readout_matrix(rng, 0.02).T
        for _ in range(3)
    ]
    write_campaign(tmp_path / "run", probs, rng)
    counts = obj2025.load_counts(tmp_path / "run", 3)
    assert counts.shape == (20, 3, 4, 4)
    for g, p in enumerate(probs):
        dp, sig = stats.signalling(counts[:, g].sum(axis=0))
        pa = p[:, 0] + p[:, 1]
        pb = p[:, 0] + p[:, 2]
        true = np.array([pa[0] - pa[2], pa[1] - pa[3], pb[0] - pb[1], pb[2] - pb[3]])
        assert np.all(np.abs(dp - true) < 5 * sig)
    sides = []
    for g in range(3):
        sides += readout_xtalk.side_results(f"g{g}", counts[:, g], True)
    assert readout_xtalk.verdict(sides)["verdict"] in ("supported", "not testable")
