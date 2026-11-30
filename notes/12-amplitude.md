# Amplitude against detuning (exploratory, post hoc)

`python -I scripts/explore_amplitude.py` → `results/amplitude.json`.
Suggested by an external reviewer (notes/11); recomputed here.

## Statistic

Test b: R = |(M1, M2)| with M1 = (δP0∗ + δP∗1)/2, M2 = (δP1∗ + δP∗0)/2,
the mirror-symmetric part that exchange produces. Test a: half the norm of
the shift vector after removing the K direction. To first order a detuned
flip-flop coupling J_eff moves populations by about J_eff/Δ times a factor
of order one that oscillates with Δ times the evolution time, so the
expected slope of log R against log|Δ| is −1, with scatter.

## Result

| sample | n | slope | r | rms log resid (free / −1 / Gaussian) |
|---|---|---|---|---|
| test b, informative | 31 | −1.02 ± 0.09 | −0.90 | 0.197 / 0.197 / 0.268 (σ 9.2 MHz) |
| test b, all < 25 MHz | 37 | −1.16 ± 0.11 | −0.86 | 0.269 / 0.277 / 0.337 |
| test a, informative < 25 MHz | 27 | −1.02 ± 0.14 | −0.82 | 0.279 / 0.279 / 0.335 |

R·|Δ| (J_eff up to a factor ~2): test b median 28 kHz, IQR 20–43 kHz;
test a median 23 kHz, IQR 13–38 kHz.

Against the mediator detuning, log(R|Δ|) has slope −0.33 ± 0.16; pure
second-order mediation through S predicts −1. So the coupling is not shown to
run through S; a direct or partly direct A–B coupling fits at least as well.

## Reading

* A 1/Δ law with a common coupling scale across four devices and both tests
  is what residual exchange gives. A drive leak inside the pulse band would
  fall off with the pulse spectrum; a Gaussian of free width fits worse.
  Pulse lengths are not in the data, so the band argument is qualitative.
* The test-a slope comes from a different statistic on a different input
  state and agrees with test b.
* Caveats: post hoc (the reviewer looked first; we had seen the tables);
  selecting informative pairs truncates small R at large Δ, but including
  all pairs below 25 MHz gives −1.16 ± 0.11; detunings come from calibration
  snapshots of other days.
* Use: R(Δ) ≈ (28 kHz, IQR 20–43)/|Δ| predicts the size of exchange-like
  signalling for any next-nearest pair, which makes a blind test possible on
  pairs whose cross-signalling has not been computed (notes/11).
