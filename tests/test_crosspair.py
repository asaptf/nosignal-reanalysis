"""Cross-pair loader and frozen statistics, on synthetic files in the 2024 format only."""

import csv

import numpy as np

from nsreanalysis import crosspair as X

# pair 0 = (A0, B0) with X = B0 (Bob role); pair 1 = (A1, B1) with Y = A1 (Alice role)
GX, RX, GY, RY = 0, "B", 1, "A"


def own(i, role):
    return i % 2 if role == "A" else i // 2


def write_jobs(folder, eps_x, eps_y, rng, jobs=30, circuits=100, shots=40000):
    """eps_x(x, y), eps_y(x, y): shifts of P(+) of X and Y; everything else at 1/2."""
    folder.mkdir(parents=True)
    for j in range(jobs):
        rows, k = [], 0
        settings = [rng.permutation(np.repeat(np.arange(4), circuits // 4)) for _ in range(2)]
        for s in range(circuits):
            i0, i1 = int(settings[0][s]), int(settings[1][s])
            x, y = own(i0, RX), own(i1, RY)
            for q, i in ((0, i0), (1, i1)):
                pa, pb = 0.5, 0.5
                if q == GX:
                    pb += eps_x(x, y)
                if q == GY:
                    pa += eps_y(x, y)
                probs = [pa * pb, pa * (1 - pb), (1 - pa) * pb, (1 - pa) * (1 - pb)]
                n = rng.multinomial(shots, probs)
                rows.append({"": k, "00": n[0], "10": n[1], "01": n[2], "11": n[3], "i": i, "q": q})
                k += 1
        with (folder / f"results_tests_{j}.csv").open("w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=["", "00", "01", "11", "10", "i", "q"])
            w.writeheader()
            w.writerows(rows)


def cand():
    return X.Candidate("dev", "b", 10, 12, GX, GY, RX, RY, 11, 15.0, 2)


def run(tmp_path, eps_x, eps_y, seed):
    rng = np.random.default_rng(seed)
    write_jobs(tmp_path / "run", eps_x, eps_y, rng)
    c = X.load_cross_counts(tmp_path / "run", 2, GX, RX, GY, RY)
    return X.analyse(c, cand(), 1.0, 1.0)


def test_exchange_pattern_is_recovered_and_mirror_holds(tmp_path):
    g = {0: 0.0, 1: 0.002, -1: -0.0015}  # any function of x - y
    res = run(tmp_path, lambda x, y: g[x - y], lambda x, y: -g[x - y], 1)
    true = np.array([g[0] - g[-1], g[1] - g[0], -(g[0] - g[1]), -(g[-1] - g[0])])
    assert np.all(np.abs(res.d - true) < 4 * res.se)
    assert np.all(np.abs(res.residual) < 4 * res.se_residual)
    v = X.mirror_verdict([res, res, res])
    assert v["verdict"] == "supported", v


def test_separable_leak_fails_the_mirror(tmp_path):
    res = run(tmp_path, lambda x, y: 0.003 * y, lambda x, y: 0.0, 2)
    v = X.mirror_verdict([res, res, res])
    assert v["verdict"] == "refuted", v


def test_amplitude_and_control_rules():
    c = cand()  # r_pred = 28 kHz / 15 MHz = 1.87e-3
    hit = X.Result(c, np.full(4, c.r_pred) * np.array([1, 0.5, 0.5, 1]), np.full(4, 1e-4), (1, 1))
    assert X.amplitude_verdict([hit] * 9)["verdict"] in ("supported", "partial")
    miss = X.Result(c, np.zeros(4), np.full(4, 1e-4), (1, 1))
    assert X.amplitude_verdict([miss] * 9)["verdict"] == "refuted"
    assert X.control_verdict([miss] * 8)["verdict"] == "supported"
    assert X.classify(c, 1e-4) == "primary"
