# Pre-registration: the mirror test

Written and committed before the test was run on any data. The analysis is
`src/nsreanalysis/mirror.py`, driven by `scripts/run_mirror.py`; both are
frozen with this note. Any change after the first run is reported as a
deviation, with the frozen result shown alongside.

## What was seen before writing this (disclosure)

To reproduce the paper (notes/01), every table in arXiv:2409.11348 was read.
By eye, the largest test-b rows look mirror-like, and in one test-c row
(Kyoto 42-59) one of the two relations holds with the opposite sign. So the
test-b verdict is not blind. What this note fixes in advance is everything
that could otherwise be tuned after the fact: the statistic, the tolerance,
the pair selection, the error model and the decision rule. Fable's earlier
three-row check (amplitudes, read through a summarising tool) plays no part.

## Hypothesis

H_ex: the no-signalling violations in the idle tests are caused by a coherent
coupling between Alice's and Bob's qubits that conserves excitation number
and is covariant under a common phase rotation (flip-flop exchange, direct or
through intermediate qubits), acting between the measurement pulses and the
end of readout.

## Derivation (tests b and c)

Per the paper (Sec. II) and the authors' `BellSig`, `BellSigS` and `SigS2`
classes, each party applies `rz(θ); sx` and measures, with α = aπ/2 for Alice,
β = (2b−1)π/4 for Bob, setting index i = a + 2b. `rz` is virtual: it only
shifts the phase of the following `sx` pulse. Each qubit therefore ends on
the equator at an azimuth set by its own setting, and an isolated qubit's
statistics cannot depend on any setting.

Under H_ex:

1. Excitation number is conserved, and both qubits start on the equator, so
   for every setting pair Alice's shift in P(+) is minus Bob's:
   ε^A_ab = −ε^B_ab (up to excitation parked on intermediate qubits).
2. Phase covariance makes ε^A_ab a function g of the relative azimuth only,
   which is set by d_ab = α_a − β_b: d00 = π/4, d10 = 3π/4, d01 = −π/4,
   d11 = π/4. Since d00 = d11, ε_00 = ε_11 for any g (any amplitude, phase,
   detuning or duration; not only to first order). The same holds if the
   sign convention of `rz` is flipped, and also for β = bπ/2 (published
   `BellSigS2` variant).
3. With δP_a* = P_a0(+∗) − P_a1(+∗) and δP_∗b = P_0b(∗+) − P_1b(∗+):

       D1 = δP0∗ − δP∗1 = 0,      D2 = δP1∗ − δP∗0 = 0.

Swapping the roles of A and B maps the pair of relations onto itself.

Checked numerically (`src/nsreanalysis/model.py`): a 3-qubit chain with
flip-flop coupling, T1, T2 and random parameters satisfies the relations up
to the excitation parked on the middle qubit. Independent drive crosstalk
(each sx pulse slightly rotating the other qubit) fails them in 99.9% of
random draws; reciprocal crosstalk with mirrored phases gives the
**anti**-mirror D1' = δP0∗ + δP∗1 = 0, D2' = δP1∗ + δP∗0 = 0 (slope −1).

Test a (entangled, with swaps) needs its own model and is not part of this
test.

## Data and exclusions

All pairs of tests b and c on Kyoto, Brisbane, Sherbrooke and Kyiv, labelled
by the data headers (not the paper tables; see notes/01 on Table VI).
Excluded: Kyoto test b pair 80-91-90, whose qubit identity is in doubt.
Calibration: the single snapshot per device on Zenodo.
Pairs where A or B has a readout factor r < 0.8 in that snapshot are not
used (one Kyoto qubit has r = 0.26; correcting by 1/r from a snapshot taken
on another day would be unreliable). This is decided from calibration data
alone.

## Statistic, per pair

* δP from the counts pooled over jobs, each party's values divided by its
  readout factor r = 1 − P(0|1) − P(1|0) from the calibration snapshot.
* Errors from the spread over jobs (SE = sd/√jobs), floored at the binomial
  error, so drift between jobs is not mistaken for signal.
* Mediators: the middle qubit S for test b; for test c, the interior of the
  shortest path between A and B in the coupling graph from the calibration
  file. Δ_med = smallest |f_mediator − f_A or f_B|.
* Tolerance τ = 0.1·max|δP| + 2·(4 MHz / Δ_med)². Here 4 MHz is an upper
  bound on the nearest-neighbour coupling J. A 500-draw model sweep
  (J 0.5–4 MHz, Δ_med 40–250 MHz, T 0.3–2.5 µs, T1 60–400 µs) needed a
  coefficient of 1.44 on the second term; 2 is used.
* Informative pair: some |δP_k| ≥ 5 SE_k. Selection uses the size of the
  signal only, never its mirror structure.
* Consistent pair: |D1| ≤ τ + 3 SE(D1) and |D2| ≤ τ + 3 SE(D2).

## Decision rule, separately for test b and test c

Over informative pairs:

* fewer than 3 → **not testable**;
* fraction consistent < 0.5, or slope outside [0.5, 1.5] → **refuted**;
* fraction consistent ≥ 0.8 and slope in [0.85, 1.15] → **supported**;
* otherwise → **partial**, reported pair by pair.

Slope: least squares through the origin of (δP∗1, δP∗0) on (δP0∗, δP1∗),
with a jackknife-over-pairs interval reported but not used in the decision.
A slope near −1 points to reciprocal drive crosstalk instead.

## Reported regardless, not part of the decision

* Every pair's δP, D, D' = anti-mirror sums, τ, SE and Δ_med.
* Job-to-job stability: per-job D and δP, and the ratio of job-based to
  binomial errors.
* |δP| against |f_A − f_B|. H_ex expects strong effects only within a few
  MHz of resonance; drive crosstalk would stay flat up to about 1/(pulse
  length), tens of MHz.

## What the outcomes would mean

* Supported in b: the idle-test violations behave as excitation exchange.
  It names a mechanism, but does not yet fix its amplitude (J is not in the
  calibration data).
* Refuted in b: excitation exchange is not the main cause; drive crosstalk
  or readout effects become the leading candidates.
* b and c disagree: the mechanism depends on distance, which is itself a
  result worth reporting.
