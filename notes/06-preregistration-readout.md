# Pre-registration: is the weak component correlated readout error?

Written and committed before the test was run. Analysis:
`src/nsreanalysis/readout_xtalk.py`, driven by `scripts/run_readout.py`.
Frozen with this note; later changes are reported as deviations.

## Disclosure

The off-resonant test-a δP values were printed in the conservation follow-up
(notes/05), so I have seen them. In those pairs δP0∗ and δP∗0 tend to be the
largest entries. That is what the model below predicts for ideal Bell
correlations, so the idea was partly prompted by data already seen. What
has not been computed is the correlation-based prediction for each pair,
which uses the measured E_ab and is what this test checks.

## The weak component, as it stands

Effects of 10⁻³ to 7·10⁻³ that do not depend on resonance, are not mirror
symmetric and do not conserve excitations (notes/03, 05). They appear in
test c and in off-resonant pairs of test a. On the same qubits, test a shows
them clearly while test b barely does (for example Sherbrooke 80-81-82:
22·10⁻⁴ in test a, under 3·10⁻⁴ in test b). Something that acts on the
final pulses alone, such as drive crosstalk, would be at least as visible in
test b, where the input is a product state. On a perfect Bell pair, local
pulse errors cannot signal at all.

## Hypothesis R: correlated readout errors

The qubits do not signal, but the recorded bits are a setting-independent
stochastic function of the true outcomes, with errors on one qubit that
depend on the other's outcome. Then Bob's recorded marginal is linear in
the true joint distribution:

    P(B_rec = +) = c0 + c1·zA + c2·zB + c3·⟨Z_A Z_B⟩,

and, since the true zB does not depend on a,

    δP∗b = c1·(zA(0,b) − zA(1,b)) + c3·(E(0,b) − E(1,b)).

In the Bell test the correlation differences are of order 1. Alice's local
marginal differences are of order 10⁻³. So δP∗b ∝ ΔE_B(b) = E(0,b) − E(1,b):
the vector (δP∗0, δP∗1) points along (ΔE_B(0), ΔE_B(1)). Likewise
(δP0∗, δP1∗) points along ΔE_A(a) = E(a,0) − E(a,1). For ideal CHSH
correlations, ΔE_A = (1.41, 0) and ΔE_B = (1.41, 0), so only δP0∗ and δP∗0
would be non-zero. The test uses the measured E_ab of each pair.

This explains why test a shows the effect and test b does not: in test b,
E ≈ 0.

## Statistic, per side (Alice's or Bob's two δP of one pair)

* r = component of the side's δP vector perpendicular to its ΔE vector
  = (δP_0 ΔE_1 − δP_1 ΔE_0)/|ΔE|. Raw counts, no readout correction (ratios
  are unaffected).
* Errors from the spread over jobs, floored at the binomial error.
* Tolerance τ = 0.05·max|local Δz of the other party| + 4·10⁻⁴. The first
  term bounds the c1 term generously. The second allows for residual
  exchange: the largest |δP| in test b beyond 23 MHz is 4·10⁻⁴.
* Consistent: |r| ≤ τ + 3·SE(r).

## Data and selection

* Primary: test a pairs with |f_A − f_B| ≥ 30 MHz in the calibration
  snapshot, where exchange is negligible.
* A side is informative if some |δP| on it is ≥ 5 SE, |ΔE| ≥ 0.5, and both
  qubits have readout factor r ≥ 0.8.
* Selection uses signal size and calibration only, never the direction of
  δP.

## Decision rule (primary)

F = √(Σ r²) / √(Σ |δP_side|²) over informative sides is the fraction of
the signal off the predicted direction.

* fewer than 3 informative sides → **not testable**;
* fraction consistent < 0.5 or F > 0.6 → **refuted**;
* fraction consistent ≥ 0.8 and F ≤ 0.3 → **supported**;
* otherwise → **partial**.

Simulated check (`tests/test_readout_xtalk.py` and the sweep behind it):
random correlated readout errors up to 2% on noisy Bell pairs gave
"supported" in 145 of 150 sets of 2–3 pairs (the rest not testable).
Drive crosstalk on imperfect Bell pairs gave "supported" in 3 of 150,
"refuted" in 107.

## Secondary: test c

Model R can give at most |δP| ≤ 0.05·(|ΔE| + |local Δz|) per entry, and
test-c correlations are small. For each informative test-c pair (some |δP| ≥
5 SE, readout r ≥ 0.8), the largest (|δP| − bound)/σ is computed. If at
least half of these pairs exceed 5, model R **cannot explain test c**.

## Reported regardless

Every side's δP, ΔE, r, τ, and κ = δP·ΔE/|ΔE|² (implied readout crosstalk
coefficient; physical values are |κ| ≲ 10⁻²).

## What the outcomes would mean

* Supported in a: the off-resonant Bell-test violations are correlated
  readout errors, a classical artefact of the readout chain, not signalling
  between the qubits.
* Refuted in a: the weak component in the Bell test is something else.
* Test c excluded: test c needs its own mechanism even if test a is readout.
