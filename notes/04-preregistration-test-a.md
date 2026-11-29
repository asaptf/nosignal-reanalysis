# Pre-registration: conservation test for test a (Bell)

Written and committed before the test was run on any data. Analysis:
`src/nsreanalysis/conservation.py`, driven by `scripts/run_conservation.py`;
model: `src/nsreanalysis/model_a.py`. Frozen with this note. Any later change
is reported as a deviation next to the frozen result.

## Disclosure

All test-a rows of the paper were read during the reproduction (notes/01).
While deriving relation (I) below, I checked it from memory against three
rows I recalled (Sherbrooke 117-118-119, Kyoto 55-68-67, Kiev 80-81-82), and
they fit. So, as for test b, this test is not blind. What is fixed here is the
statistic, tolerance, selection, error model and decision rule. The mirror
result for test b (notes/03) was known when this was written.

## Why the test-b prediction does not carry over

In test a, A and B are entangled before the measurement pulses. The test-b
argument needed each qubit's state to be fixed by its own setting alone. For
an entangled pair, the post-pulse state depends on α + β as well as α − β, so
the mirror relations do not follow.

## Prediction

Let x_ab be the shift of Alice's P(+) caused by the coupling, y_ab Bob's.
If the coupling after the measurement pulses conserves excitation number,
then x_ab + y_ab equals the change of ⟨Z_A⟩ + ⟨Z_B⟩ produced by the pulses
themselves, which is a function of α plus a function of β (the pulses are
local). Its interaction contrast over the four settings is therefore zero:

    (I)  K = δP0∗ − δP1∗ + δP∗0 − δP∗1 = 0.

This holds for any input state, any amplitude, phase, detuning or duration,
to all orders. It is broken only by effects that are not excitation
conserving (unequal T1 of A and B during the transfer, counter-rotating
terms, leakage) and by excitation left on intermediate qubits.

Relation (I) is also implied by the test-b mirror relations, so it is the part
of the exchange picture common to both tests.

A second relation holds only to first order and only for the designed Bell
phase (|00⟩ − i|11⟩):

    (II) L = δP0∗ − δP∗0 + c (δP1∗ − δP∗1) = 0,   c = 3 − 2√2 ≈ 0.172.

In the model it moves by 10–20% with a Bell-phase error of 0.2 rad, so it is
reported as secondary and plays no part in the decision.

### Model checks (`model_a.py`)

A–S–B chain with flip-flop couplings acting throughout (preparation and
readout), ideal gates in the frame of the dressed frequencies, T1, pure
dephasing, extra Bell-phase error and white noise on the pair (CHSH
1.35–2.69). Over 500 random draws (J 0.5–4 MHz, Δ_S 40–250 MHz, gate time
0.34–1.1 µs, readout 0.3–2.5 µs), |K| ≤ 0.1·max|δP| + κ·(4 MHz/Δ_S)² needs
κ = 1.78; κ = 3 is used. Drive crosstalk on an imperfect Bell pair (each
pulse slightly rotating the other qubit) satisfies the same bound with
coefficient 0.1 in 4% of random draws. On a perfect Bell pair, local
crosstalk cannot produce signalling at all, because both marginals stay at
1/2 under any local unitaries.

## Data

Primary: all pairs of test a on the four devices. Secondary: all pairs of
test c (where the mirror relations failed; (I) asks whether conservation
alone still holds there). Labels from the data headers. Pairs with readout
factor r < 0.8 on A or B in the calibration snapshot are not used.

## Statistic, per pair

As in notes/02: δP pooled over jobs and divided by each party's readout
factor; errors from the spread over jobs, floored at the binomial error;
Δ_med from the calibration (S for test a, interior of the shortest coupling
path for test c).

* Tolerance τ = 0.1·max|δP| + 3·(4 MHz/Δ_med)².
* Informative: some |δP_k| ≥ 5 SE_k.
* Consistent: |K| ≤ τ + 3·SE(K).
* "Toothless": τ ≥ max|δP|. Counted and reported, since in test b this
  covered 12 of 31 pairs.

## Decision rule, separately for each test

Over informative pairs, with the slope of (δP1∗ + δP∗1) on (δP0∗ + δP∗0)
by least squares through the origin (jackknife interval reported):

* fewer than 3 → **not testable**;
* fraction consistent < 0.5, or slope outside [0.5, 1.5] → **refuted**;
* fraction consistent ≥ 0.8 and slope in [0.85, 1.15] → **supported**;
* otherwise → **partial**.

## Reported regardless, not part of the decision

Every pair's δP, K, L, SE and τ; the number of toothless pairs; and the
slope restricted to pairs that are not toothless.

## What the outcomes would mean

* Supported in a: the Bell-test violations obey the same conservation law
  as the idle-test ones, so one mechanism plausibly covers tests a and b.
* Refuted in a: something not excitation conserving acts in the Bell test,
  for example during the swap gates' aftermath, and exchange alone does not
  explain it.
* For test c, support would mean a conserving but not phase-covariant
  coupling; refutation would point to a non-conserving mechanism there.
