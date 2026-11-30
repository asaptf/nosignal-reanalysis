"""Secondary cross-pair rules, on synthetic results only."""

import numpy as np

from nsreanalysis import crosspair as X
from nsreanalysis import crosspair_addendum as Y


def res(delta, scale, se=1e-4, mirror=True):
    c = X.Candidate("dev", "b", 1, 3, 0, 1, "A", "B", 2, delta, 2)
    r = c.r_pred * scale
    d = np.array([r, r * 0.4, r * 0.4, r]) if mirror else np.array([r, 0, 0, -r])
    return X.Result(c, d, np.full(4, se), (1.0, 1.0))


def test_split_by_detuning():
    near, far = Y.split([res(15, 1), res(21, 1), res(32, 1), res(27, 1)])
    assert [abs(r.cand.detuning_mhz) for r in near] == [15, 21]
    assert [abs(r.cand.detuning_mhz) for r in far] == [32]


def test_in_range_rules():
    near = [res(15, 1), res(20, 1.2), res(21.5, 0.8)]
    assert Y.in_range_amplitude(near)["verdict"] == "supported"
    assert Y.in_range_mirror(near)["verdict"] == "supported"
    weak = [res(15, 0.01), res(20, 0.01), res(21.5, 1)]
    assert Y.in_range_amplitude(weak)["verdict"] == "refuted"
    anti = [res(15, 1, mirror=False), res(20, 1, mirror=False)]
    assert Y.in_range_mirror(anti)["verdict"] == "refuted"


def test_cutoff_rule():
    quiet = [res(d, 0.05) for d in (32, 51, 52, 64, 68, 69)]
    assert Y.cutoff(quiet)["verdict"] == "supported"
    loud = [res(d, 1.0) for d in (32, 51, 52, 64, 68, 69)]
    assert Y.cutoff(loud)["verdict"] == "refuted"
