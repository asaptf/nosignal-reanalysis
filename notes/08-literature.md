# Has anyone explained it before? (checked 2026-11-30)

Searched the web and listed every work citing the paper (OpenAlex: 7
citing works, complete per its count). Pages were read through a fetch
tool, partly as model summaries; details marked below as unverified.

## The paper itself

Rybotycki, Białecki, Batle, Bednorz, *Violation of No-Signaling on a Public
Quantum Computer*, Advanced Quantum Technologies 8, 2400661 (2025),
arXiv:2409.11348. Rejected at Phys. Rev. Applied first. Per the authors'
page, a referee there argued the effect is ordinary measurement-induced
crosstalk, citing an IBM randomized-benchmarking paper (Govia et al., NJP 25,
123016, 2023). The authors replied that the cited effects are below 10⁻⁴,
at distance 1, with no Bell-type test. Nobody did a quantitative reanalysis
of the data.

## Closest works

* **Bednorz, Batle, Białecki, Korbicz, arXiv:2506.08940**, Adv. Quantum
  Technol. (2026). New runs, April 2025: Brisbane, Sherbrooke (Eagle),
  Torino (Heron r1), Kingston (Heron r2), IonQ Forte. Signalling is clear on
  Eagle, much smaller on Torino and absent on Kingston. The authors say they
  cannot point to a cause, consider ZZ unlikely, and say their pairs have no
  frequency collision. Still unexplained there.
* **Tabia, Shih, Zheng, Liang, arXiv:2503.18949**, QST 10, 035056 (2025).
  Own 2023 runs on older IBM devices; detects "cross-talk" statistically and
  sometimes its direction. No physical mechanism, no frequency or
  correlation analysis, no use of the Zenodo data.
* Others citing the paper (Broom et al. 2603.00984; Huang et al. 2606.16451;
  Patra et al. 2511.06624; Nöller et al.; AbuGhanem): theory, other hardware
  or general benchmarks. None proposes a mechanism for these data.
  (Patra and AbuGhanem were judged from titles only.)

## What is new in our work

Not found anywhere:

1. A physical mechanism for the large violations (exchange through the
   middle qubit) and its test by parameter-free symmetries: mirror relations
   in the idle test, excitation conservation in the Bell test.
2. The resonance dependence measured across all pairs.
3. Correlated readout errors identified as the weak off-resonant Bell-test
   component, by its direction along the correlation differences.
4. The misaligned Table VI.

The mechanism class itself (crosstalk between close-frequency qubits,
measurement crosstalk) is known in device physics. The novelty is the
identification and the tests, not the physics.

## Consequences

* The target journal was right: the original appeared in AQT, so a comment
  or a short paper there (or QST, where the closest work appeared) is the
  natural venue.
* **2506.08940 is a possible out-of-sample test.** It has new Eagle data and
  Heron data, and the authors state their pairs avoid frequency collisions.
  If its data are public, the frozen tests could be run on it blind: our
  picture predicts small, non-mirror effects there (no near-resonant pairs),
  and none on Kingston.
* Search limits: OpenAlex may lag, and works that discuss the result without
  citing it would be missed.
