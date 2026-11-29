# Mirror test: result

Frozen code at 89ad6da (run from 626923e, which only adds a .gitignore line),
`python -I scripts/run_mirror.py data` → `results/mirror.json`. No change to
the frozen analysis before or after the run. Follow-up in
`scripts/explore_mirror.py` → `results/mirror_explore.json` is exploratory.

## Pre-registered verdicts

| test | informative pairs | consistent | slope (jackknife ±2 SE) | verdict |
|---|---|---|---|---|
| b, idle, A-S-B | 31 | 28 (90%) | 0.954 (0.852–1.055) | **supported** |
| c, idle, 4th neighbours | 11 | 11 (100%) | −0.031 (−0.30–0.24) | **refuted** |

## What the numbers say beyond the verdicts (exploratory)

**Test b.** Across the 31 pairs, (δP∗1, δP∗0) against (δP0∗, δP1∗) correlate
at r = 0.981. Leaving out any one pair keeps the slope between 0.913 and
0.976, so no single pair carries it. The largest effect, Sherbrooke
117-118-119, is −300, 253, 247, −313 (×10⁻⁴): mirror residuals 13 and 6
against signals near 300.

The three inconsistent pairs (Kyoto 34-43-44, Kyoto 74-89-88, Brisbane
67-68-69) all have a middle qubit far from A and B (163–370 MHz), where
exchange through S is weakest, so another mechanism can show. This is a
post-hoc observation.

Effect size against |f_A − f_B|: every effect above 10⁻² sits within 3 MHz of
resonance, and nothing above 4·10⁻⁴ appears beyond 23 MHz. That is the steep
fall-off expected from exchange. Drive crosstalk from 35 ns pulses would stay
roughly flat to tens of MHz. Job-based and binomial errors agree (median
ratio 1.01), so the significance in the paper is not inflated by drift.

**Test c.** There is no mirror structure at all (r = 0.007), and the effects
(up to 3.8·10⁻³) do not track resonance: Kyoto 11-31 at 0.06 MHz shows
nothing, while Kiev 18-39 at 10.5 MHz shows 3.3·10⁻³. Whatever drives the
fourth-neighbour violations is a different mechanism from the one in test b.

## Weaknesses of the frozen test, stated plainly

* The absolute tolerance term 2·(4 MHz/Δ_med)² was generous. For 12 of 31
  pairs in b and all 11 in c, the tolerance exceeded the signal, so those
  pair checks could not fail. In b, 16 of the 19 pairs with a non-trivial
  tolerance pass. The test-c verdict rests entirely on the slope.
* The readout rule excluded two strong test-b pairs (Kiev 80-81-82 with
  r = 0.73 on qubit 80; Sherbrooke 21-22-23).
* The test-b verdict is not blind: the paper's tables had been read before
  the criterion was written (notes/02).
* The amplitude is still not tested: the calibration data contain no
  coupling strengths.

## What follows

1. For test b, excitation exchange explains the *pattern* of the
   violations, across four devices and 31 pairs. Combined with the resonance
   fall-off, this is the main result.
2. Test c needs its own explanation. Candidates to model next: classical
   drive or readout-line crosstalk, which give no mirror and need no
   resonance.
3. Test a (entangled) needs a model of exchange during the swap gates
   before anything can be said.
4. An amplitude test needs J, e.g. from ZZ rates. IBM backend properties for
   these dates, if obtainable, would allow a parameter-free amplitude check.
