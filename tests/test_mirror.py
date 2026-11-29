"""The mirror test on synthetic campaigns only. No real data are touched here."""

import numpy as np
import pytest

from nsreanalysis import mirror, model


def calibration(fa: float, fs: float, fb: float) -> mirror.Calibration:
    return mirror.Calibration(
        freq_mhz={0: fa, 1: fs, 2: fb},
        readout_r={0: 0.97, 1: 0.97, 2: 0.95},
        edges={0: {1}, 1: {0, 2}, 2: {1}},
    )


def campaign(p_marg: np.ndarray, rng, jobs=60, shots=20000, r=(0.97, 0.95)) -> np.ndarray:
    """Counts (jobs, 4, 4) for independent A, B with readout shrinkage applied."""
    counts = np.zeros((jobs, 4, 4), dtype=np.int64)
    for i in range(4):
        pa = 0.5 + (p_marg[i, 0] - 0.5) * r[0]
        pb = 0.5 + (p_marg[i, 1] - 0.5) * r[1]
        probs = [pa * pb, pa * (1 - pb), (1 - pa) * pb, (1 - pa) * (1 - pb)]
        counts[:, i] = rng.multinomial(shots * 25, probs, size=jobs)
    return counts


def run(p_list, fs=150.0):
    rng = np.random.default_rng(3)
    cal = calibration(0.0, fs, 0.5)
    res = [
        mirror.pair_result(f"p{k}", campaign(p, rng), 0, 2, cal, mediators=[1])
        for k, p in enumerate(p_list)
    ]
    return res, mirror.verdict(res)


def test_exchange_campaigns_are_supported():
    ps = [
        model.exchange_probs([0.3, 150, -0.4], j, t, t1_us=200, t2_us=120, phase_offset=ph)
        for j, t, ph in [(2.5, 1.3, 0.2), (3.0, 1.0, 2.0), (2.0, 2.0, 4.0), (3.5, 0.8, 5.5)]
    ]
    res, v = run(ps)
    assert v["n_informative"] >= 3
    assert v["verdict"] == "supported", v


def test_independent_drive_crosstalk_is_refuted():
    rng = np.random.default_rng(8)
    ps = [
        model.drive_crosstalk_probs(
            *rng.uniform(0.02, 0.05, 1),
            *rng.uniform(0, 6.3, 1),
            *rng.uniform(0.02, 0.05, 1),
            *rng.uniform(0, 6.3, 1),
        )
        for _ in range(5)
    ]
    _, v = run(ps)
    assert v["verdict"] == "refuted", v


def test_reciprocal_crosstalk_gives_anti_mirror_and_is_refuted():
    ps = [model.drive_crosstalk_probs(0.03, ph, 0.03, -ph) for ph in (0.4, 1.1, 2.0, 2.9)]
    res, v = run(ps)
    assert v["verdict"] == "refuted"
    assert v["slope"] == pytest.approx(-1, abs=0.1)
    assert all(np.all(np.abs(r.anti) < 5 * r.se_d) for r in res)


def test_no_signal_is_not_testable():
    flat = np.full((4, 2), 0.5)
    _, v = run([flat] * 4)
    assert v["verdict"] == "not testable"


def test_path_through_coupling_graph():
    cal = mirror.Calibration({}, {}, {0: {1}, 1: {0, 2}, 2: {1, 3}, 3: {2}})
    assert cal.path(0, 3) == [0, 1, 2, 3]


def test_pairs_with_bad_readout_are_not_informative():
    rng = np.random.default_rng(4)
    cal = calibration(0.0, 150.0, 0.5)
    cal.readout_r[2] = 0.5
    p = model.exchange_probs([0.3, 150, -0.4], 3.0, 1.3, t1_us=200, t2_us=120)
    r = mirror.pair_result("bad", campaign(p, rng), 0, 2, cal, mediators=[1])
    assert not r.informative
