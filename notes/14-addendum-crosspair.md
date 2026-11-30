# Addendum to the cross-pair blind test (written 2026-11-30, before the run)

The test frozen in notes/13 (commit 1791983, release prereg-crosspair,
doi:10.5281/zenodo.24679049) is unchanged. Its rules A, B and C stay the
primary decision and will be reported verbatim. This addendum is registered
before the run, which is still scheduled for no earlier than
2026-12-03 09:29 UTC. No cross-pair statistic has been computed by us or, as
far as we can tell from their scripts and statements, by the two automated
reviewers whose reports prompted it.

## Why

Two automated reviews of the draft paper (Codex with GPT-6.2-astra; Claude
Fable) pointed out that the amplitude law used for rule A,
R = 28 kHz / |Δ|, was fitted on within-pair idle data below 21 MHz, and that
within-pair pairs further out carry no detectable signal. We checked this on
data we had already seen (results/amplitude.json, results/mirror.json):

| within-pair idle pair | \|Δ\| (MHz) | R (10⁻⁴) | σ_R (10⁻⁴) | law (10⁻⁴) | R / law |
|---|---|---|---|---|---|
| Kyoto 58-59-60 | 20.4 | 17.7 | 1.0 | 13.8 | 1.28 |
| Kyoto 21-22-23 | 20.8 | 6.7 | 1.0 | 13.4 | 0.50 |
| Brisbane 95-96-97 | 22.7 | 5.7 | 0.9 | 12.3 | 0.46 |
| Brisbane 11-12-13 | 33.5 | 2.0 | 1.1 | 8.4 | 0.24 |
| Sherbrooke 28-29-30 | 51.1 | 0.3 | 1.0 | 5.5 | 0.05 |
| Brisbane 1-2-3 | 60.4 | 1.0 | 1.0 | 4.6 | 0.22 |
| Brisbane 79-80-81 | 67.3 | 2.1 | 1.0 | 4.2 | 0.51 |
| Brisbane 44-45-46 | 96.0 | 1.6 | 1.0 | 2.9 | 0.55 |
| Sherbrooke 60-61-62 | 98.9 | 0.6 | 1.0 | 2.8 | 0.23 |

Beyond about 22 MHz the within-pair amplitudes are at noise level (a norm of
two noisy components averages about 1.25 σ_R) while the law predicts 3 to
20 times more. A physical reason: the calibrated pulses address the dressed
qubits, and a coupling then shows up in the populations only to the extent
that the finite pulse is sudden on the scale of 1/Δ, so the response is
about J_eff/Δ times the pulse spectrum at Δ. IBM's own collision analysis
gives a ±17 MHz window for two qubits with a shared neighbour and equal
0–1 frequencies (type 5 in Table I of Hertzberg et al., npj Quantum Inf. 7,
129, 2021), the geometry of these pairs.

So rule A extrapolates the law beyond the range where it holds within pairs.
Six of its nine primary pairs lie between 32 and 70 MHz. If cross pairs
behave like within pairs, rule A will read "refuted" for that reason, and
notes/13's pre-written reading of that outcome ("the law does not transfer
to cross pairs") would misstate the cause. We say this now, before the run.

## Secondary rules (code: src/nsreanalysis/crosspair_addendum.py)

Same candidates, loader, readout correction and errors as the frozen test.

* **A2, in range.** The three primary pairs with |Δ| ≤ 25 MHz: Brisbane b
  9-11 (14.9 MHz), Kiev b 84-92 (20.1), Kyoto b 25-34 (21.5).
  Amplitude: supported if at least 2 of 3 have R ≥ 3σ_R and the median of
  log10(R/R_pred) is within ±0.3; refuted if at most 1 is detected or the
  median is beyond ±0.6; otherwise partial.
  Mirror: on those with some |d_k| ≥ 4 SE, both residuals within
  0.15·max|d| + 3 SE; supported if at least 2 such pairs and all consistent;
  refuted if more than half are inconsistent; partial otherwise; not
  testable with fewer than 2.
* **D, cutoff.** The six primary pairs at 30 MHz or more (Sherbrooke b
  45-47, 28-47; Kiev b 9-11; Sherbrooke c 66-85, 66-68, 49-68). An exchange
  signal cut off by the pulse spectrum, as within pairs, predicts noise.
  Supported if at most 1 of 6 has R ≥ 3σ_R; refuted if 3 or more; partial
  with 2.

## Further caveats, stated before the run

* The nine primary pairs are not independent: Sherbrooke c 66-85, 66-68 and
  49-68 share qubits 66, 68 and 85; Sherbrooke b 28-47 and 45-47 share 47.
* Brisbane 9-11, the pair with the largest expected signal, contains qubit
  11 with readout factor 0.74; the 2024 within-pair tests excluded factors
  below 0.8. This test divides by the factor instead.
* The expected significances in notes/13 assume shot noise only. Within a
  job the partner pairs' settings are not balanced in each cross-pair cell,
  so their own signalling adds job-to-job noise; the frozen error model
  absorbs it at a cost in power.
* Within-pair data at 20–21 MHz already show a factor-of-two spread about
  the law (ratios 0.50 and 1.28 above), so even the in-range pairs may
  scatter.

## What the combinations would mean

* A2 supported, D supported: cross pairs follow the within-pair amplitude
  behaviour on both sides of the cutoff; the exchange picture with a pulse
  cutoff transfers to qubits that were never paired. Rule A would then fail
  for a reason given here in advance.
* A2 refuted: the law does not transfer even inside its range.
* D refuted: far-detuned cross pairs signal although within pairs do not;
  something other than the near-resonant coupling is at work.
* The mirror reading on the in-range pairs tests the symmetry independently
  of the amplitude.
