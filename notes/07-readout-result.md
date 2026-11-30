# Readout-crosstalk test: result

Frozen code at e67ed13, `python -I scripts/run_readout.py data` →
`results/readout.json`. No change to the frozen analysis.

## Pre-registered verdicts

* **Test a, off resonance (primary): supported.** 8 informative sides
  (Brisbane 1-2-3, 44-45-46 ×2, 79-80-81, 83-84-85, 106-107-108; Sherbrooke
  28-29-30, 80-81-82), all consistent, F = 0.054: 5% of the signal norm lies
  off the predicted direction.
* **Test c (secondary): model R cannot explain it.** 8 of 11 informative
  pairs exceed the model-R bound by more than 5σ (up to 25σ).

## Beyond the verdicts (exploratory)

* The tolerance did not matter: all 8 sides also pass with |r| ≤ 3 SE alone.
* The test is not just "the second entry is zero". The measured correlation
  vectors are not ideal, and the data follow them. Predicted vs observed
  δP_1/δP_0: Sherbrooke 28-29-30 −0.285 vs −0.298; Sherbrooke 80-81-82
  −0.407 vs −0.424; Brisbane 79-80-81 (Bob) −0.436 vs −0.41.
* Implied readout crosstalk coefficients |κ| = 0.06–0.36%, the size expected
  for multiplexed readout.
* Only Brisbane and Sherbrooke have test-a pairs 30 MHz or more off
  resonance. Kyoto and Kiev do not, so this result covers two of the four
  devices.

## Picture after three pre-registered tests

| component | where | size | signature | verdict |
|---|---|---|---|---|
| coherent exchange through S | tests a, b near resonance | up to 5·10⁻² | mirror (b), conservation (a) | supported (notes/03, 05) |
| correlated readout errors | test a off resonance | ~10⁻³ | δP along ΔE | supported (this note) |
| unknown | test c | 10⁻³–7·10⁻³ | not mirror, not conserving, not readout | open |

Neither supported mechanism is signalling between the qubits' outcomes in
any physical sense. One is a coherent interaction the circuit did not
intend; the other is a classical artefact of the readout chain.

## Limits

Not blind (disclosure in notes/06). Eight sides from two devices. The test-c
mechanism is not identified.

## Correction (2026-11-30, after an external review)

In the table, the test-c size should read 10⁻³ to about 4·10⁻³ (largest
|δP| = 3.8·10⁻³); 7·10⁻³ was the largest |K|. F = 0.054 is the fraction of
the pooled signal *norm* off the predicted direction. The test-c check is an
amplitude bound (coefficients up to 0.05), not a direction test.
