# Conservation test (test a): result

Frozen code at 7bd80c8, `python -I scripts/run_conservation.py data` →
`results/conservation.json`. No change to the frozen analysis. Follow-up in
`scripts/explore_conservation.py` → `results/conservation_explore.json` is
exploratory.

## Pre-registered verdicts

| test | role | informative | consistent | toothless | slope (jackknife ±2 SE) | verdict |
|---|---|---|---|---|---|---|
| a, Bell, A-S-B | primary | 34 | 34 (100%) | 19 | 0.990 (0.979–1.000) | **supported** |
| c, idle, 4th neighbours | secondary | 11 | 11 (100%) | 11 | −0.171 (−1.03–0.69) | **refuted** |

## Beyond the verdicts (exploratory)

**Test a, near resonance.** On the 15 pairs where the tolerance was narrower
than the signal, the slope is 0.995 with r = 1.000. Within 12 MHz of
resonance the two halves of K, H_A = δP0∗ − δP1∗ and H_B = δP∗0 − δP∗1, are
each large and cancel: Sherbrooke 117-118-119 −199.5 and +206.2, Kyoto
55-68-67 −181.8 and +174.7, Kiev 24-25-26 −81.8 and +82.9 (×10⁻⁴), leaving K
of a few units. This rules out a "separable" leak, in which each party's
marginal depends only on the other's setting. That leak also gives K = 0,
but with both halves zero. It was not considered before the run; the data
exclude it anyway.

**Test a, far from resonance.** All four pairs with |K| > 6 SE are 51–228 MHz
off resonance (Sherbrooke 28-29-30, 80-81-82; Brisbane 1-2-3, 79-80-81).
Their effects are small (0.8–3.3·10⁻³), and there conservation fails: K is
comparable to the signal. They passed the frozen test only because the
tolerance there was wider than the signal.

**Test c.** Conservation fails as well: |K| > 3 SE in 7 of 11 pairs, K up to
7·10⁻³ and comparable to the signal, slope near zero.

**Secondary relation (II)** fails in 27 of 34 pairs (median |L| = 37% of
the signal). The model said it is sensitive to the Bell phase and holds only
to first order, so this does not count against exchange. It does mean that
the amplitude pattern within K = 0 is not yet explained.

## Overall picture (post hoc, to be tested further)

Two components:

1. **Large, near resonance (|f_A − f_B| ≲ 10 MHz), up to 5·10⁻².** Mirror
   symmetric in the idle test and excitation conserving in the Bell test,
   across four devices. This is coherent exchange between A and B through S.
   It accounts for every effect above 10⁻² in the paper.
2. **Small, ~10⁻³ to 7·10⁻³, with no resonance dependence.** Not mirror
   symmetric, not conserving. Seen in test c and in off-resonant pairs of
   test a. Mechanism unknown; drive or readout-line crosstalk are the
   candidates to model next.

## Limits

* Not blind (notes/04 disclosure).
* 19 of 34 test-a pairs had a tolerance wider than their signal; the
  decision rests on the near-resonant pairs and the slope.
* Amplitudes are not tested (no J in the calibration data).

## Correction (2026-11-30, after an external review)

In "Overall picture", the size of the second component should read
10⁻³ to about 4·10⁻³ (largest test-c |δP| = 3.8·10⁻³). The 7·10⁻³ figure is
the largest |K| in test c (Kiev 18-39), a four-term contrast, not a single
marginal shift.
