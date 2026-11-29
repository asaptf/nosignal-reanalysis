"""The conservation test on synthetic test-a campaigns only. No real data are touched here."""

import numpy as np
import pytest

from nsreanalysis import conservation, mirror, model, model_a


def calibration() -> mirror.Calibration:
    return mirror.Calibration(
        freq_mhz={0: 0.0, 1: 150.0, 2: 0.5},
        readout_r={0: 0.97, 1: 0.97, 2: 0.95},
        edges={0: {1}, 1: {0, 2}, 2: {1}},
    )


def campaign(p_marg, corr, rng, jobs=60, shots=20000, r=(0.97, 0.95)):
    """Counts with the model's marginals and <ZZ>, readout shrinkage applied to marginals."""
    counts = np.zeros((jobs, 4, 4), dtype=np.int64)
    for i in range(4):
        pa = 0.5 + (p_marg[i, 0] - 0.5) * r[0]
        pb = 0.5 + (p_marg[i, 1] - 0.5) * r[1]
        # joint from marginals and correlation: P(++) = (1 + zA + zB + zz) / 4
        za, zb, zz = 2 * pa - 1, 2 * pb - 1, corr[i] * r[0] * r[1]
        probs = np.array([1 + za + zb + zz, 1 + za - zb - zz, 1 - za + zb - zz, 1 - za - zb + zz])
        probs = np.clip(probs / 4, 0, 1)
        counts[:, i] = rng.multinomial(shots * 25, probs / probs.sum(), size=jobs)
    return counts


def run(cases):
    rng = np.random.default_rng(2)
    res = [
        conservation.pair_result(f"p{k}", campaign(p, c, rng), 0, 2, calibration(), [1])
        for k, (p, c) in enumerate(cases)
    ]
    return res, conservation.verdict(res)


def test_exchange_campaigns_are_supported():
    cases = [
        model_a.test_a_probs(
            (0.0, 150.0, 0.5), (j, j), 0.6, t, 200, 150, frame_phases=fp, prep_depol=0.2
        )
        for j, t, fp in [
            (3.0, 1.3, (0.3, 1.0)),
            (2.5, 0.8, (2.0, 0.5)),
            (3.5, 2.0, (4.0, 5.0)),
            (2.0, 1.6, (1.0, 3.0)),
        ]
    ]
    _, v = run(cases)
    assert v["n_informative"] >= 3
    assert v["verdict"] == "supported", v


def test_unrelated_signalling_is_refuted():
    rng = np.random.default_rng(6)
    cases = []
    for _ in range(5):
        p = 0.5 + rng.normal(0, 0.01, size=(4, 2))
        cases.append((p, np.zeros(4)))
    _, v = run(cases)
    assert v["verdict"] in ("refuted", "partial"), v
    assert v["verdict"] != "supported"


def test_k_is_zero_for_mirror_data_from_test_b():
    p = model.exchange_probs([0.3, 150, -0.4], 3.0, 1.3)
    d = model.dp_from_probs(p)
    assert abs(conservation.V_K @ d) < 0.03 * np.abs(d).max()


def test_model_a_without_coupling_is_an_ideal_bell_test():
    p, c = model_a.test_a_probs((0.0, 150.0, 0.5), (0.0, 0.0), 0.6, 1.3)
    assert model_a.chsh_from_corr(c) == pytest.approx(2 * np.sqrt(2), abs=1e-9)
    np.testing.assert_allclose(model.dp_from_probs(p), 0, atol=1e-12)


def test_model_a_with_coupling_keeps_k_near_zero():
    p, _ = model_a.test_a_probs(
        (0.0, 150.0, 0.5), (3.0, 3.0), 0.6, 1.3, 200, 150, frame_phases=(1.0, 2.5)
    )
    d = model.dp_from_probs(p)
    assert np.abs(d).max() > 1e-2
    assert abs(conservation.V_K @ d) < 0.05 * np.abs(d).max()
