# External review (2026-11-30) and status

Three independent reviews of the repository at 056669a: Codex CLI with
gpt-6.2-astra (reasoning effort xhigh), Kimi CLI with K3.1 Pro, and a Claude
Fable agent at maximum effort. All three: no code bug that changes a reported
number; all results regenerate; mappings, signs and the Table VI correction
confirmed; recommendation "major revision". The repository was not modified
by the reviewers. Points below marked **verified** were recomputed by us
before any text was changed; the others are open.

## Verified, now reflected in the README

* 2025, friend bits (Astra, Fable). Sherbrooke G3: Bob's friend B1 shifts
  by −271·10⁻⁴ (151 job-SE) with Alice's setting; B1 is 3.7 MHz from A0.
  A2 of the same group is anomalous too (26 SE). P1 holds only for A0/B0.
* 2025, pre-copy effects (Astra, Fable). Sherbrooke G1: A0, A1, A2 shift
  alike (26.7, 77.4 / 26.4, 72.4 / 26.7, 77.5 ·10⁻⁴), so the effect predates
  the copy gates. Brisbane G2 mostly so; Brisbane G3 is on B0 only.
* 2025, post-copy component (Fable). Main bit minus mean of its copies,
  projected on the A0–B0 correlation differences: Brisbane G3 (A 7.80±0.32,
  B 8.43±0.59), Sherbrooke G2 (A 3.85±0.53, B 5.13±0.41), Sherbrooke G6
  (A 4.56±0.33, B 5.68±0.41), ×10⁻⁴, perpendicular parts within 2 SE.
  Sherbrooke G3 excluded (anomalous copies). Heron: nothing above 5 SE.
* 2024 mirror residuals: 16/31 pairs above 3 SE, 10 above 5 SE. Verdict
  sensitivity: J bound 2 MHz → 24/31 (partial), no absolute term → 22/31.
* 2024 Bell: with the Alice–Bob covariance in the binomial floor, 11/34
  pairs have |K| > 3 SE (frozen floor: 9).
* Local own-setting dependence: in test b, 44/51 pairs have
  |P₀₀(+) − P₁₁(+)| above 3 binomial SE on at least one side (up to 1.9% on
  Kyoto 58-59-60). An isolated qubit should not see its virtual phase, so the
  hardware is not phase-covariant locally. This cancels in δP but must be
  reported (notes/02 says the opposite).

## Open (to be checked before use)

* Amplitude law (Fable): mirror amplitude ∝ |f_A − f_B|^(−1.02 ± 0.09),
  J_eff ≈ 40 kHz, nearest-neighbour J ≈ 2 MHz.
* Relation II normalised (Fable): the first-order exchange plane holds ≥95%
  of the signal in 17/21 near-resonant Bell pairs.
* Non-mirror component in the idle test of pattern (0, x, −x, 0), 3–6·10⁻³
  on Kyoto and Brisbane, larger K in test b than test a on the same qubits
  (Fable): looks like a reciprocal drive leak.
* Frame locking: the authors' objection that phases are not synchronized is
  unanswered; the exchange signal needs a fixed relative frame phase per shot.
* Reciprocal drive crosstalk with mirrored phases satisfies the mirror
  relations (our model, ψ_ba = π − ψ_ab); "through S" is not established.
* Model and sweep code: the 500-draw sweeps are not in the repository;
  model_a can assign one dressed mode to two qubits at degeneracy, and
  evolves before, not after, each CNOT (docstring says after).
* 2025 Eagle G4: B2 is probably qubit 86, not 88 (copied from the authors'
  header; 88 is not adjacent to 85). Affects exploratory tables only.
* Notes 01, 03, 05–08 contain statements now superseded (largest-pair
  attribution, "within 3 MHz", "coherent exchange", "identified", "rejected"
  at PR Applied). They are kept as written; this note and the README carry
  the current reading.
* Proposed blind test (Fable): cross-pair signalling between simultaneously
  run groups in the 2024 files, predicted from the amplitude law and
  registered externally days before unblinding.
