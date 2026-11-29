"""Toy model of test a (Bell test on A - S - B) with always-on exchange.

Circuit (paper Fig. 2; commented-out block of the authors' ``BellSig``):
``sx`` on S; CNOT S->B; CNOT S->A; CNOT A->S (moves S's half of the pair to A);
then ``rz(alpha); sx`` on A and ``rz(beta); sx`` on B; readout.
Ideally A and B hold (|00> - i|11>)/sqrt(2) before the measurement pulses.

Qubits are ordered (A, S, B) with flip-flop couplings A-S and S-B. Evolution
is exact under the constant Hamiltonian (plus T1 and pure dephasing). Gates
are instantaneous and ideal *in the frame rotating at the dressed qubit
frequencies*, which is what calibrated hardware tracks: the shifts J^2/Delta
from the neighbours are absorbed in the frame, and only genuine exchange
between the dressed qubits remains. Each two-qubit gate is followed by free
evolution for the gate time. ``prep_depol`` mixes the A-B pair with white
noise right before the measurement pulses, to reach realistic CHSH values.
``frame_phases`` are fixed phases of the two couplings (offsets between the
drive frames); they are not observable without coupling.
"""

from __future__ import annotations

import numpy as np
from scipy.linalg import expm

from .model import I2, SM, SP, SX_ANGLE, Z, alpha, beta, lindbladian, op, rot

N = 3
A, S, B = 0, 1, 2
NUM = np.diag([0.0, 1.0]).astype(complex)


def cnot(control: int, target: int) -> np.ndarray:
    p0 = op(np.diag([1.0, 0.0]).astype(complex), control, N)
    p1 = op(NUM, control, N)
    x = op(np.array([[0, 1], [1, 0]], dtype=complex), target, N)
    return p0 + p1 @ x


def hamiltonian(det_mhz, j_mhz, frame_phases) -> tuple[np.ndarray, np.ndarray]:
    """Return (H, dressed frequencies in rad/us) for the chain."""
    w = 2 * np.pi * np.asarray(det_mhz, dtype=float)
    h = sum(w[k] * op(NUM, k, N) for k in range(N))
    one = np.diag(w).astype(complex)
    for (k, m), j, c in zip(((A, S), (S, B)), j_mhz, frame_phases, strict=True):
        term = 2 * np.pi * j * np.exp(1j * c) * op(SP, k, N) @ op(SM, m, N)
        h = h + term + term.conj().T
        one[k, m] = 2 * np.pi * j * np.exp(1j * c)
        one[m, k] = np.conj(one[k, m])
    vals, vecs = np.linalg.eigh(one)
    dressed = np.array([vals[np.argmax(np.abs(vecs[k]))] for k in range(N)])
    return h, dressed


def test_a_probs(
    det_mhz: tuple[float, float, float],
    j_mhz: tuple[float, float],
    gate_us: float,
    readout_us: float,
    t1_us: float | None = None,
    tphi_us: float | None = None,
    frame_phases: tuple[float, float] = (0.0, 0.0),
    bell_phase: float = 0.0,
    prep_depol: float = 0.0,
) -> tuple[np.ndarray, np.ndarray]:
    """Return ``(P[i, (A, B)] of readout 0, E[i] = <Z_A Z_B>)`` for settings i = a + 2b."""
    h, wd = hamiltonian(det_mhz, j_mhz, frame_phases)
    jumps = []
    for k in range(N):
        if t1_us:
            jumps.append(np.sqrt(1 / t1_us) * op(SM, k, N))
        if tphi_us:
            jumps.append(np.sqrt(1 / (2 * tphi_us)) * op(Z, k, N))
    lv = lindbladian(h, jumps)
    d = 2**N
    gate_prop = expm(lv * gate_us)
    ro_prop = expm(lv * readout_us)
    h0 = sum(wd[k] * op(NUM, k, N) for k in range(N))

    def frame(t: float) -> np.ndarray:
        return expm(-1j * h0 * t)

    def apply(rho, g):
        return g @ rho @ g.conj().T

    def evolve(rho, prop):
        return (prop @ rho.reshape(-1)).reshape(d, d)

    rho = np.zeros((d, d), dtype=complex)
    rho[0, 0] = 1
    zs = op(np.diag([1, np.exp(1j * bell_phase)]), S, N)
    rho = apply(rho, zs @ op(rot(SX_ANGLE, 0.0), S, N))
    t = 0.0
    for g in (cnot(S, B), cnot(S, A), cnot(A, S)):
        rho = evolve(rho, gate_prop)
        t += gate_us
        r = frame(t)
        rho = apply(rho, r @ g @ r.conj().T)
    r = frame(t)
    if prep_depol:
        # in the rotating frame, mix the A-B pair with white noise, keeping S's state
        rf = r.conj().T @ rho @ r
        rs = np.trace(np.trace(rf.reshape([2] * 6), axis1=0, axis2=3), axis1=1, axis2=3)
        mixed = np.kron(np.kron(I2 / 2, rs), I2 / 2)
        rho = r @ ((1 - prep_depol) * rf + prep_depol * mixed) @ r.conj().T
    probs = np.zeros((4, 2))
    corr = np.zeros(4)
    za, zb = op((I2 + Z) / 2, A, N), op((I2 + Z) / 2, B, N)
    zz = op(Z, A, N) @ op(Z, B, N)
    for a in (0, 1):
        for b in (0, 1):
            u = op(rot(SX_ANGLE, -alpha(a)), A, N) @ op(rot(SX_ANGLE, -beta(b)), B, N)
            out = evolve(apply(rho, r @ u @ r.conj().T), ro_prop)
            i = a + 2 * b
            probs[i] = (np.real(np.trace(out @ za)), np.real(np.trace(out @ zb)))
            corr[i] = np.real(np.trace(out @ zz))
    return probs, corr


def chsh_from_corr(corr: np.ndarray) -> float:
    return float(corr[0] - corr[1] - corr[2] - corr[3])
