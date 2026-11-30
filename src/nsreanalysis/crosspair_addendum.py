"""Secondary rules for the cross-pair blind test (notes/14-addendum-crosspair.md).

Registered before the test was run. The frozen primary rules in crosspair.py
and scripts/run_crosspair.py are not changed and stay primary. This module
only adds two secondary readings that use the within-pair evidence on the
range of the amplitude law (notes/12, notes/14):

* A2 (in-range amplitude): the three primary pairs inside the detuning range
  where the law was fitted (|Delta| <= 25 MHz).
* D (cutoff): the six primary pairs at 30 MHz or more, where within-pair
  signals are at noise level; an exchange signal cut off by the pulse
  spectrum predicts noise there too.
"""

from __future__ import annotations

import numpy as np

from .crosspair import Result

IN_RANGE_MAX_MHZ = 25.0
FAR_MIN_MHZ = 30.0
DETECT_Z = 3.0
SIGNAL_Z = 4.0
AMP_SUPPORT, AMP_REFUTE = 0.3, 0.6  # |median log10(R_obs / R_pred)|
MIRROR_ETA, MIRROR_Z = 0.15, 3.0


def split(primary: list[Result]) -> tuple[list[Result], list[Result]]:
    near = [r for r in primary if abs(r.cand.detuning_mhz) <= IN_RANGE_MAX_MHZ]
    far = [r for r in primary if abs(r.cand.detuning_mhz) >= FAR_MIN_MHZ]
    return near, far


def detected(r: Result) -> bool:
    return r.r >= DETECT_Z * r.se_r


def in_range_amplitude(near: list[Result]) -> dict:
    """A2: supported if >= 2 of 3 detected and |median q| <= 0.3; refuted if <= 1
    detected or |median q| > 0.6; otherwise partial."""
    q = [float(np.log10(max(r.r, 1e-12) / r.cand.r_pred)) for r in near]
    n_det = sum(detected(r) for r in near)
    med = float(np.median(q)) if q else float("nan")
    out = {"n": len(near), "detected": n_det, "median_log10_ratio": med, "log10_ratios": q}
    if not near:
        out["verdict"] = "not testable"
    elif n_det <= 1 or abs(med) > AMP_REFUTE:
        out["verdict"] = "refuted"
    elif n_det >= 2 and abs(med) <= AMP_SUPPORT:
        out["verdict"] = "supported"
    else:
        out["verdict"] = "partial"
    return out


def in_range_mirror(near: list[Result]) -> dict:
    """Mirror relations on the in-range pairs with some |d_k| >= 4 SE.

    supported: at least 2 such pairs, all consistent; refuted: more than half
    inconsistent; partial otherwise; fewer than 2 pairs: not testable.
    """
    sel = [r for r in near if np.max(np.abs(r.d) / r.se) >= SIGNAL_Z]
    cons = [
        bool(
            np.all(np.abs(r.residual) <= MIRROR_ETA * np.abs(r.d).max() + MIRROR_Z * r.se_residual)
        )
        for r in sel
    ]
    out = {"n": len(sel), "pairs": [r.cand.name for r in sel], "consistent": cons}
    if len(sel) < 2:
        out["verdict"] = "not testable"
    elif sum(not c for c in cons) > len(sel) / 2:
        out["verdict"] = "refuted"
    elif all(cons):
        out["verdict"] = "supported"
    else:
        out["verdict"] = "partial"
    return out


def cutoff(far: list[Result]) -> dict:
    """D: supported if at most 1 of the far pairs is detected; refuted if 3 or more."""
    det = [r.cand.name for r in far if detected(r)]
    out = {"n": len(far), "detected": det}
    if not far:
        out["verdict"] = "not testable"
    elif len(det) <= 1:
        out["verdict"] = "supported"
    elif len(det) >= 3:
        out["verdict"] = "refuted"
    else:
        out["verdict"] = "partial"
    return out
