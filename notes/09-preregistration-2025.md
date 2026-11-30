# Pre-registration: blind test on the 2025 follow-up data

Data: Zenodo 15633320 (Bednorz, Batle, Białecki, Korbicz; arXiv:2506.08940),
April–May 2025, ibm_brisbane and ibm_sherbrooke (Eagle), ibm_torino and
ibm_kingston (Heron). Analysis: `src/nsreanalysis/obj2025.py` (loader),
`scripts/run_obj2025.py`, and the readout test frozen in e67ed13
(`src/nsreanalysis/readout_xtalk.py`, unchanged). Frozen with this note.

## What was seen before writing this (disclosure)

* Read: the authors' readme, run scripts (`bellobj.py`, `jobobj.py`,
  `settings.py`), analysis script (`bellobjan.py`), the calibration files,
  and the header lines of two result files listing the qubit groups.
* Checked: the loader's array shapes and trial totals (500,000 per setting
  per job), no outcome statistics.
* From the paper text (via a fetch tool): Bell values per group, and which
  groups the authors mark as signalling beyond 5σ (Brisbane G1–G3,
  Sherbrooke five of six, Torino G5, none on Kingston). Not seen: any δP
  value, its sign, or its structure.
* Not opened: the authors' result text files, the raw counts.

## The circuit and why our tests carry over (or not)

Groups of seven qubits (A2, A1, A0, M, B0, B1, B2). A0 and B0 are entangled
through M as in the 2024 test a, the settings are the same virtual-phase
pulses (α = aπ/2, β = (2b−1)π/4, i = a + 2b), then each side copies its
result onto two friends with two CZ-based CNOTs, then all are measured.

* The **mirror and conservation tests do not carry over**: the copy gates
  act after the setting pulses, and on Eagle they are built from echoed
  cross-resonance gates that flip A0 and B0 mid-gate. They are not used.
* The **readout test carries over**. If the qubits do not signal and the
  recorded bits are any setting-independent stochastic function of the true
  outcomes of all six measured qubits, the recorded A0 and B0 marginals are
  still linear in the true joint distribution, and the friends are copies.
  Only A0 and B0 bits are used.

## Calibration facts (computed before any outcome)

A0–B0 detuning per group, MHz: Brisbane −220, 225, 169, −220, −80, −172;
Sherbrooke 119, −52, 142, 64, 11, 52. No group is within 10 MHz of
resonance. Heron snapshots have no frequency column; Heron has tunable
couplers.

## Predictions

* **P1** (all four IBM devices, 24 groups): no |δP| of 10⁻² or more, since no
  pair is near resonance. A group violates P1 if some |δP| − 10⁻² > 3σ.
  Supported if no group violates it.
* **P2** (primary; Eagle, groups at least 30 MHz off resonance, which
  excludes Sherbrooke G5): the frozen readout test, unchanged. Signalling
  sides point along their correlation-difference vectors.
  Supported / partial / refuted / not testable by the rule in notes/06
  (F ≤ 0.3 and ≥ 80% consistent; F > 0.6 or < 50% consistent).
* **P3** (secondary; Heron, all groups): the same readout test. The
  frequencies are unknown, but exchange is suppressed by the couplers.
  Likely "not testable" if Heron shows little signalling.

## Reported regardless

δP and σ for every group (including Sherbrooke G5 and IonQ-free IBM
groups); every side's r, τ, κ; the A0–B0 detuning. IonQ data are not used:
different hardware and readout.

## What the outcomes would mean

* P1 and P2 supported: on data we had not seen, the weak signalling is
  correlated readout error, and no large effect appears where no pair is
  near resonance. That is the out-of-sample confirmation the 2024 analysis
  lacked.
* P2 refuted: the weak component in 2025 is something else; the 2024
  readout result would then look like a coincidence or device-specific.
* P1 refuted: a large effect without resonance would contradict the
  exchange picture as the source of large violations.
