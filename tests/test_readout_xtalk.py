"""The readout-crosstalk test on synthetic data only. No real data are touched here."""

import numpy as np

from nsreanalysis import model, readout_xtalk

PROJ = [
    np.kron(np.diag(x), np.diag(y))
    for x, y in (([1, 0], [1, 0]), ([1, 0], [0, 1]), ([0, 1], [1, 0]), ([0, 1], [0, 1]))
]


def bell_rho(depol, th=-np.pi / 2, damp=0.0):
    psi = np.array([1, 0, 0, np.exp(1j * th)]) / np.sqrt(2)
    rho = np.outer(psi, psi.conj())
    if damp:
        k0 = np.array([[1, 0], [0, np.sqrt(1 - damp)]])
        k1 = np.array([[0, np.sqrt(damp)], [0, 0]])
        rho = sum(np.kron(a, b) @ rho @ np.kron(a, b).conj().T for a in (k0, k1) for b in (k0, k1))
    return (1 - depol) * rho + depol * np.eye(4) / 4


def joint(rho, xt=None):
    out = np.zeros((4, 4))
    for a in (0, 1):
        for b in (0, 1):
            pa, pb = -model.alpha(a), -model.beta(b)
            ua, ub = model.rot(model.SX_ANGLE, pa), model.rot(model.SX_ANGLE, pb)
            if xt is not None:
                e1, p1, e2, p2 = xt
                ua, ub = model.rot(e2, pb + p2) @ ua, model.rot(e1, pa + p1) @ ub
            u = np.kron(ua, ub)
            r = u @ rho @ u.conj().T
            out[a + 2 * b] = [np.real(np.trace(r @ p)) for p in PROJ]
    return out


def to_counts(p, rng, jobs=60, shots=500_000):
    return np.stack(
        [np.stack([rng.multinomial(shots, q / q.sum()) for q in p]) for _ in range(jobs)]
    )


def readout_matrix(rng, maxflip):
    m = np.eye(4)
    for j in range(4):
        f = rng.uniform(0, maxflip, 4)
        f[j] = 0
        m[:, j] = f
        m[j, j] = 1 - f.sum()
    return m


def test_correlated_readout_errors_are_supported():
    rng = np.random.default_rng(1)
    sides = []
    for _ in range(3):
        p = joint(bell_rho(0.2, th=-np.pi / 2 + 0.1, damp=0.05)) @ readout_matrix(rng, 0.02).T
        sides += readout_xtalk.side_results("x", to_counts(p, rng), True)
    assert readout_xtalk.verdict(sides)["verdict"] == "supported"


def test_drive_crosstalk_is_not_supported():
    rng = np.random.default_rng(2)
    sides = []
    for xt in [(0.04, 0.5, 0.03, 2.0), (0.03, 4.0, 0.05, 1.0), (0.05, 2.5, 0.02, 5.5)]:
        p = joint(bell_rho(0.2, damp=0.1), xt=xt)
        sides += readout_xtalk.side_results("x", to_counts(p, rng), True)
    assert readout_xtalk.verdict(sides)["verdict"] != "supported"


def test_c_bound_flags_signals_model_r_cannot_make():
    rng = np.random.default_rng(3)
    prod = np.full((4, 4), 0.25)
    p = prod @ readout_matrix(rng, 0.02).T
    assert readout_xtalk.c_bound_z(to_counts(p, rng)) < 5
    p = prod.copy()
    p[0] += [0.01, -0.01, 0.0, 0.0]  # Alice's marginal moves with Bob's setting, no correlation
    assert readout_xtalk.c_bound_z(to_counts(p, rng)) >= 5
