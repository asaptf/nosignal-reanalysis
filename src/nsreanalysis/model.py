"""Toy models of the idle tests (b, c) used to derive and check the prediction.

Circuit per pair: every qubit starts in |0>; Alice gets ``rz(alpha); sx``, Bob
``rz(beta); sx``, with ``alpha = a pi/2`` and ``beta = (2b - 1) pi/4``; then
both are measured. ``rz`` is virtual: it only shifts the phase of the ``sx``
pulse, so the setting sets the *azimuth* of each qubit on the equator and
nothing else. An isolated qubit cannot tell its setting; only something that
senses the relative phase of two qubits can.

Two mechanisms are modelled:

* ``exchange``: a chain A - S1 - ... - B with flip-flop coupling
  ``J (s+ s- + h.c.)`` between neighbours, qubit detunings, T1 and T2, evolved
  for a time T before readout. It conserves excitation number and is
  covariant under a common phase rotation.
* ``drive_crosstalk``: each qubit's sx pulse also rotates the other qubit by a
  small angle, with its own amplitude and phase offset, and nothing else.

Readout assignment errors can be applied to either.
"""

from __future__ import annotations

import numpy as np
from scipy.linalg import expm

SX_ANGLE = np.pi / 2

I2 = np.eye(2, dtype=complex)
SM = np.array([[0, 1], [0, 0]], dtype=complex)  # |0><1|, lowers |1> -> |0>
SP = SM.conj().T
Z = np.diag([1.0, -1.0]).astype(complex)


def alpha(a: int) -> float:
    return a * np.pi / 2


def beta(b: int) -> float:
    return (2 * b - 1) * np.pi / 4


def rot(theta: float, phi: float) -> np.ndarray:
    """Rotation by ``theta`` about the equatorial axis at azimuth ``phi``."""
    n = np.cos(phi) * np.array([[0, 1], [1, 0]]) + np.sin(phi) * np.array([[0, -1j], [1j, 0]])
    return np.cos(theta / 2) * I2 - 1j * np.sin(theta / 2) * n


def op(single: np.ndarray, k: int, n: int) -> np.ndarray:
    out = np.array([[1.0 + 0j]])
    for j in range(n):
        out = np.kron(out, single if j == k else I2)
    return out


def lindbladian(h: np.ndarray, jumps: list[np.ndarray]) -> np.ndarray:
    """Superoperator for row-major vec(rho)."""
    d = h.shape[0]
    eye = np.eye(d)
    lv = -1j * (np.kron(h, eye) - np.kron(eye, h.T))
    for c in jumps:
        cdc = c.conj().T @ c
        lv += np.kron(c, c.conj()) - 0.5 * (np.kron(cdc, eye) + np.kron(eye, cdc.T))
    return lv


def marginals_plus(rho: np.ndarray, n: int) -> tuple[float, float]:
    """P(readout 0) for the first and last qubit of the chain."""
    pa = float(np.real(np.trace(rho @ op((I2 + Z) / 2, 0, n))))
    pb = float(np.real(np.trace(rho @ op((I2 + Z) / 2, n - 1, n))))
    return pa, pb


def readout(p_plus: float, p01: float, p10: float) -> float:
    """Apply assignment errors; p01 = P(read 0 | prepared 1), p10 = P(read 1 | prepared 0)."""
    return p_plus * (1 - p10) + (1 - p_plus) * p01


def exchange_probs(
    detunings_mhz: list[float],
    j_mhz: float,
    t_us: float,
    t1_us: float | None = None,
    t2_us: float | None = None,
    phase_offset: float = 0.0,
    readout_err: tuple[tuple[float, float], tuple[float, float]] = ((0, 0), (0, 0)),
) -> np.ndarray:
    """Return ``P[i, 0:2]`` = (P_A(+), P_B(+)) for settings ``i = a + 2b``.

    ``detunings_mhz``: frequency of each chain qubit relative to a common
    reference (A first, B last). ``phase_offset``: fixed azimuth difference of
    the two drive frames.
    """
    n = len(detunings_mhz)
    w = 2 * np.pi * np.asarray(detunings_mhz)
    h = sum(w[k] / 2 * op(Z, k, n) for k in range(n))
    for k in range(n - 1):
        h = h + 2 * np.pi * j_mhz * (
            op(SP, k, n) @ op(SM, k + 1, n) + op(SM, k, n) @ op(SP, k + 1, n)
        )
    jumps = []
    for k in range(n):
        if t1_us:
            jumps.append(np.sqrt(1 / t1_us) * op(SM, k, n))
        if t2_us:
            gphi = max(1 / t2_us - (1 / (2 * t1_us) if t1_us else 0), 0)
            jumps.append(np.sqrt(gphi / 2) * op(Z, k, n))
    prop = expm(lindbladian(h, jumps) * t_us)
    out = np.zeros((4, 2))
    for a in (0, 1):
        for b in (0, 1):
            u = op(rot(SX_ANGLE, -alpha(a)), 0, n) @ op(
                rot(SX_ANGLE, -beta(b) + phase_offset), n - 1, n
            )
            psi = np.zeros(2**n, dtype=complex)
            psi[0] = 1
            psi = u @ psi
            rho = np.outer(psi, psi.conj())
            rho = (prop @ rho.reshape(-1)).reshape(rho.shape)
            pa, pb = marginals_plus(rho, n)
            out[a + 2 * b] = (readout(pa, *readout_err[0]), readout(pb, *readout_err[1]))
    return out


def drive_crosstalk_probs(eps_ab: float, psi_ab: float, eps_ba: float, psi_ba: float) -> np.ndarray:
    """Alice's pulse also rotates Bob by ``eps_ab`` (phase offset ``psi_ab``) and vice versa."""
    out = np.zeros((4, 2))
    for a in (0, 1):
        for b in (0, 1):
            pa_ = -alpha(a)
            pb_ = -beta(b)
            ua = rot(eps_ba, pb_ + psi_ba) @ rot(SX_ANGLE, pa_)
            ub = rot(eps_ab, pa_ + psi_ab) @ rot(SX_ANGLE, pb_)
            out[a + 2 * b] = (abs(ua[0, 0]) ** 2, abs(ub[0, 0]) ** 2)
    return out


def dp_from_probs(p: np.ndarray) -> np.ndarray:
    """dP0*, dP1*, dP*0, dP*1 from ``P[i, (A, B)]`` (same order as ``stats.signalling``)."""
    s = lambda a, b: a + 2 * b  # noqa: E731
    return np.array(
        [
            p[s(0, 0), 0] - p[s(0, 1), 0],
            p[s(1, 0), 0] - p[s(1, 1), 0],
            p[s(0, 0), 1] - p[s(1, 0), 1],
            p[s(0, 1), 1] - p[s(1, 1), 1],
        ]
    )
