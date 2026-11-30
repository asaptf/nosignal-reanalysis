# Blind test on the 2025 data: result

Frozen files checked against the published hashes, then
`python -I scripts/run_obj2025.py data` at b992400 (2026-11-30 07:24 UTC),
output `results/obj2025.json`, log `results/obj2025.log`. The
pre-registration (ec1731d) was public from 07:23 UTC (release prereg-2025).

## Pre-registered verdicts

* **P1 supported.** No group has a marginal shift above 10⁻² by more than
  3σ. Largest: Sherbrooke G1, δP1∗ = 77.4·10⁻⁴.
* **P2 refuted.** Four informative Eagle sides; F = 0.959.
  * Brisbane G2 (Alice) and G3 (Bob) follow the readout direction:
    r = −0.7 ± 1.6 and 2.9 ± 1.5 (×10⁻⁴).
  * Sherbrooke G1 (Alice): δP = (26.7, 77.4)·10⁻⁴, ΔE = (1.07, −0.10),
    r = −79.6 ± 1.6. Wrong direction, 60σ signal, A0–B0 detuning 119 MHz.
  * Sherbrooke G3 (Alice): r = 14.6 ± 1.3, an 11σ miss, counted consistent
    only because τ = 38.5·10⁻⁴ (large local term).
* **P3 not testable.** No informative Heron side; largest |δP|/σ on Torino
  and Kingston is 2.9.

## Promised follow-up: Sherbrooke G5 (excluded from P2, 11 MHz)

δP = (24.3, −8.7, 1.9, 24.1)·10⁻⁴. Readout residuals r = 9.4 ± 7.2 (Alice)
and −24.0 ± 14.2 (Bob): within errors, but the errors are large (job spread).
By eye δP0∗ ≈ δP∗1, the first mirror relation of the idle test; the circuit
here is a Bell test with copy gates, for which no mirror prediction was made.

## Exploratory (after the run)

Closest cross-side pairs in frequency (`scripts/explore_obj2025.py`): in
both failing Sherbrooke groups Alice's A0 is close to Bob's friend B1
(14.0 MHz in G1, 3.7 MHz in G3). But Sherbrooke G2 (A1–B0, 3.4 MHz) and
Brisbane G6 (A2–B0, 4.1 MHz) have close pairs and no signal. No clear
pattern.

## What changes

* The readout explanation of the weak component is **not confirmed out of
  sample**. On the 2024 data it remains "consistent with"; it may not
  generalise, or the 2025 circuit (copy gates after the setting pulses) adds
  another effect.
* Sherbrooke G1 is a sizeable off-resonant effect that neither mechanism
  explains, like test c in 2024.
* P1 and the quiet Heron devices agree with the exchange picture, but were
  expected on other grounds too (the authors had reported the Heron
  results), so they add little.
