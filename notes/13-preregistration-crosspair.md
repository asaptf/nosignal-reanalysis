# Pre-registration: blind test on cross-pair signalling in the 2024 data

Frozen with `src/nsreanalysis/crosspair.py` and `scripts/run_crosspair.py`.
Any later change is reported as a deviation beside the frozen result.

## The idea

In every circuit of the 2024 idle runs (tests b and c), all pairs ran at
once, each with its own independently shuffled setting. Row k of a job file
is circuit k // n_pairs and pair k mod n_pairs (checked on all 12 runs from
the setting and pair columns only). So a qubit X of one pair and a qubit Y of
another form an extra pair with independent settings. Their cross-signalling
has never been computed, by us or, as far as we know, by anyone.

## What we know and what we have not seen (disclosure)

* We have seen all within-pair results of the 2024 data and fitted the
  amplitude law (notes/12), which sets the prediction below.
* No cross-pair statistic has been computed. The candidate list and the
  expected sensitivities below use only topology, calibration and trial
  counts. The plan mode of the runner reads only those.
* An external reviewer proposed this test and listed four candidate pairs.
  We read its scripts: the feasibility script reads only the setting and
  pair columns; its other 2024 scripts work within pairs; none computes a
  cross-pair contrast. We rely on that reading and on its statement.

## Prediction

For any excitation-conserving, phase-covariant coupling between X and Y
(the exchange picture of notes/02), with both setting steps equal to +π/2,
which holds for both roles (Alice 0 → π/2, Bob −π/4 → +π/4):

    dX(0) = dY(1),   dX(1) = dY(0)

where dX(x) = P_X(+|x, y=0) − P_X(+|x, y=1) and
dY(y) = P_Y(+|x=0, y) − P_Y(+|x=1, y), each divided by its qubit's readout
factor (no readout exclusion in this test).

Amplitude: R = |((dX(0)+dY(1))/2, (dX(1)+dY(0))/2)| follows the law of
notes/12, R_pred = 28 kHz / |f_X − f_Y|, with a scatter of about 0.2 in
log10.

## Pairs (from `--plan`)

Cross pairs of pulsed qubits in different groups, at graph distance 2 through
a qubit that receives no pulse in that run, or adjacent. Kyoto test b group
12 excluded (identity in doubt). Expected σ_R from shot noise alone.

* **Primary** (law predicts R ≥ 3σ_R), 9 pairs: Brisbane b 9-11 (14.9 MHz,
  expected 15σ), Kiev b 84-92 (20.1, 9σ), Kyoto b 25-34 (21.5, 12σ),
  Sherbrooke b 45-47 (32.3, 9σ), Sherbrooke b 28-47 (51.1, 6σ), Kiev b 9-11
  (52.5, 3.4σ), Sherbrooke c 66-85 (64.3, 9σ), 66-68 (68.3, 9σ), 49-68
  (69.5, 9σ).
* **Control** (law predicts R < 2.5σ_R), 7 pairs at 110–185 MHz.
* **Between** (1 pair, Kyoto b 23-25, 98 MHz) and **adjacent** (6 pairs):
  reported, not part of any decision.

## Decision rules

**A. Amplitude** (primary pairs). q = log10(R_obs / R_pred); "detected" if
R ≥ 3 SE(R).
supported: |median q| ≤ 0.3 and ≥ 7 of 9 detected;
refuted: |median q| > 0.6 or fewer than 5 detected; otherwise partial.

**B. Mirror** (primary pairs with some |d_k| ≥ 4 SE; selection by signal
size only). Consistent: both residuals ≤ 0.15·max|d| + 3 SE. Slope of
(dY(1), dY(0)) on (dX(0), dX(1)) through the origin.
supported: ≥ 80% consistent and slope in [0.7, 1.3];
refuted: < 50% consistent or slope outside [0.3, 1.7]; otherwise partial;
fewer than 3 pairs: not testable.

**C. Control.** supported if at most one of the 7 control pairs has some
|d_k| ≥ 4 SE; refuted otherwise.

Errors: job-to-job spread floored at the binomial error, as before.

## What the outcomes would mean

* A and B supported, C supported: an exchange-like coupling with the
  predicted size and symmetry exists between qubits that were never meant
  to interact in these experiments, on data nobody had looked at. That is
  the out-of-sample confirmation the analysis lacks.
* A refuted with B supported: the symmetry holds but the amplitude law does
  not transfer to cross pairs.
* B refuted: the cross-pair effects, if any, are not exchange-like.
* C refuted: something produces signalling between distant, far-detuned
  qubits, which the exchange picture does not.
