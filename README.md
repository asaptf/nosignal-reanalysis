# Reanalysis of the IBM no-signalling violations

An independent reanalysis of the public data behind

> T. Rybotycki, T. Białecki, J. Batle, A. Bednorz, "Violation of No-Signaling on a Public Quantum Computer", Advanced Quantum Technologies 8, 2400661 (2025). [doi:10.1002/qute.202400661](https://doi.org/10.1002/qute.202400661), [arXiv:2409.11348](https://arxiv.org/abs/2409.11348). Data: [doi:10.5281/zenodo.13771265](https://doi.org/10.5281/zenodo.13771265) (CC BY 4.0).

Status: revised after an external review (November 2026). Several earlier statements were too strong. They are corrected below, and what is still being checked is listed in `notes/11`.

The authors ran Bell and no-signalling tests on four IBM Eagle processors (ibm_kyoto, ibm_brisbane, ibm_sherbrooke, ibm_kyiv) with about 10^7 to 10^8 trials per test. They found marginal probabilities on one qubit that depend on the measurement setting of another, far beyond statistical error, and identified no mechanism.

There are three tests:

- (a) a Bell test on qubits A and B two apart, entangled through a middle qubit S;
- (b) the same qubits without entanglement ("idle");
- (c) an idle test on qubits four apart.

Signalling is measured by four differences: dP0\* and dP1\* (Alice's marginal as Bob changes setting), dP\*0 and dP\*1 (Bob's marginal as Alice changes setting).

## What we found

**Reproduction.** From the raw counts we reproduce the authors' summary files (trial totals, CHSH values and the four marginal differences per pair) to floating-point precision, and the four marginal differences in Tables II–IX of the paper to their printed digits, with one exception. In Table VI (Kyoto, test c), from the third row on, each printed row carries the values of the pair one line above it in the data. The largest Kyoto test-c entry (−36.8×10^-4) belongs to pair 116-120 but is printed under 68-85; the values printed under 116-120 belong to 42-59; the values of 97-113 are missing. Our first account of this shift was wrong and was corrected after an external review; `notes/01` has a correction section. It also describes two smaller label issues.

**The large violations are consistent with coherent exchange.** They reach 5×10^-2 and occur only when A and B are within about 10 MHz of each other in frequency. The original authors already noted that the violations are strongest when the two qubits have similar frequencies; what is new here is the symmetry analysis. The 10 MHz scale is an empirical observation, and the frequencies come from calibration snapshots taken on other days. The pattern is consistent with coherent excitation exchange between A and B, directly or through S. Exchange makes two predictions with no free parameters. In the idle test, Alice's and Bob's shifts mirror each other: dP0\* = dP\*1 and dP1\* = dP\*0. In the Bell test, excitation conservation forces K = dP0\* − dP1\* + dP\*0 − dP\*1 = 0 for any input state.

Both relations hold approximately. For 31 idle-test pairs the mirror relation has slope 0.954 and correlation 0.98; for 34 Bell-test pairs the conservation relation has slope 0.990. In the strongest Bell pairs the two halves of K are each about ±200×10^-4 and cancel to a few ×10^-4.

The exact relations are rejected statistically. Writing D for the mirror residual, D = 0 fails in 16 of 31 idle-test pairs at three standard errors, and in 10 of them at five. K = 0 fails in 11 of 34 Bell-test pairs at three standard errors once the covariance between Alice's and Bob's outcomes is included. Our frozen error floor ignored that covariance and gave 9.

The frozen mirror verdict, "supported", depends on the leakage allowance in the tolerance. With a coupling bound of 2 MHz instead of 4, 24 of 31 pairs are consistent (77%), which is "partial" by our rule. With no absolute term in the tolerance, 22 of 31 are.

Caveats. The model tolerances were wider than the signal for 12 of 31 idle-test pairs and 19 of 34 Bell-test pairs, so the verdicts rest mostly on the near-resonant pairs and on the slopes. A second, first-order Bell relation that depends on the Bell phase failed in 27 of 34 pairs, so the pattern of amplitudes is not fully explained.

Two objections are open.

The original authors objected that the drive phases of the qubits are not synchronized. A first-order exchange signal survives averaging only if the relative phase of the two drive frames at the pulse is the same in every shot. We assume this and have not yet tested it.

The mirror test alone does not exclude a reciprocal classical drive leak with a particular phase relation. Our own crosstalk model satisfies the mirror relation. The arguments against a leak are the Bell-test data, where a local leak cannot shift the marginals of a nearly maximally mixed qubit, and the dependence of the amplitude on detuning, which we are now analysing.

**The weak off-resonance component is consistent with a setting-independent process after the pulses.** Far from resonance the Bell test still shows a weak component of about 10^-3. It points along the measured changes of the correlation ⟨Z_A Z_B⟩. The direction test identifies a class of processes: those that act on the populations after the setting pulses and do not depend on the settings. We call it class R. Correlated readout error is one member of that class, and the test cannot tell it from the others. All 8 sides tested are consistent, 5% of the signal norm lies off the predicted direction, and the implied crosstalk coefficients are 0.06–0.36%. The 8 sides come from 7 pairs on two of the four devices (Brisbane and Sherbrooke), the only ones with Bell-test pairs 30 MHz or more off resonance. Two of the eight sides, Sherbrooke 28-29-30 and 80-81-82, carry most of the weight. The registered test on the 2025 data, below, was refuted; the same section describes what was found afterwards.

**Test c is unexplained.** The marginal shifts on qubits four apart reach about 4×10^-3 (largest |dP| 3.8×10^-3). They are neither mirror-symmetric nor conserving. For 8 of 11 pairs they are larger than a readout model with crosstalk coefficients up to 5% could produce. Their cause is open.

| component | where | size | test | outcome |
|---|---|---|---|---|
| coherent exchange between A and B | tests a and b, within ~10 MHz of resonance | up to 5×10^-2 | mirror (b), conservation (a) | approximately (exact relations rejected; residuals significant in about half the pairs) |
| setting-independent post-pulse process, e.g. correlated readout errors (class R) | test a, off resonance | ~10^-3 | direction along correlation changes | consistent on 2024 data; registered 2025 test refuted; a post-copy component of this kind found post hoc in 2025 |
| unknown | test c; all pairs within 12 MHz of resonance, so no off-resonant control | up to ~4×10^-3 | – | open |

Neither component bears on no-signalling as a principle. If the coupling acts during the circuit, one qubit really does influence the other through the chip, and no-signalling for spacelike-separated parties says nothing about that. Correlated readout errors only change the recorded marginals.

## How it was done

For the 2024 data, each test was written down and committed locally before it was run on the data: the prediction, the tolerance, the pair selection, the error model and the decision rule. Until then the analysis code was checked only on simulated data.

These are analyses frozen before the run, not pre-registrations in the usual sense. The paper's tables had already been read during the reproduction. For the Bell test, the conservation relation was checked from memory on three rows before it was written down. The off-resonant pattern had been seen before the readout hypothesis was formulated. The commits carry only self-reported dates. Each note says what had been seen.

Only the 2025 test was frozen with an external timestamp. Even there, the authors' published Bell values and significance flags were known to us.

Errors come from the job-to-job spread, floored at the binomial error. Two checks use binomial errors only: P1 of the 2025 test below, and the readout check on test c. The binomial floors in the 2024 tests ignored the covariance between Alice's and Bob's outcomes; the effect on the conservation test is given above.

The calibration snapshots contain no qubit-qubit coupling strengths, so amplitudes are tested only through the empirical 1/Δ law described below.

## Prior work

We found no earlier quantitative test of a mechanism on these data.

According to the authors' page (https://users.fuw.edu.pl/~abednorz/bell/index.html), a Physical Review Applied referee of the original paper suggested measurement crosstalk in general terms, without a reanalysis.

The authors' follow-up, A. Bednorz, J. Batle, T. Białecki, J. K. Korbicz, "Closing objectivity loophole in Bell tests on a public quantum computer", [arXiv:2506.08940](https://arxiv.org/abs/2506.08940), reports signalling on Eagle and much less on Heron r1 (ibm_torino). On Heron r2 (ibm_kingston) no statistically significant signalling was reported. The cause is left open.

G. N. M. Tabia et al., Quantum Sci. Technol. 10, 035056 (2025), [arXiv:2503.18949](https://arxiv.org/abs/2503.18949), detect crosstalk statistically in Bell tests on older IBM devices, without a mechanism.

The physics itself (crosstalk between qubits of similar frequency, readout crosstalk) is well known in device physics. The authors had already linked the effect to similar qubit frequencies. What is new here is the quantitative symmetry analysis, the Table VI correction and the out-of-sample test.

## Blind test on the 2025 data

The 2025 data are public at https://doi.org/10.5281/zenodo.15633320 under CC BY 4.0. We pre-registered three predictions for them in commit `ec1731d`, before computing any outcome statistic, and published the pre-registration with release `prereg-2025` at 2026-11-30 07:23 UTC. The text is in [PREREGISTRATION-2025.md](PREREGISTRATION-2025.md).

The analysis was run at commit `b992400` at 07:24 UTC. The output is in `results/obj2025.json`, the log in `results/obj2025.log`, and a longer note in `notes/10-blind-result.md`. We report the outcome as pre-registered.

In the 2025 circuit each side has a main qubit (A0, B0) whose result is copied onto two more qubits, the friends, after the setting pulses. The 2024 circuit had no copies. Each run therefore gives six bits.

**P1: supported as registered, but the registration was too narrow.** We predicted that no marginal shift would exceed 10^-2 by more than three binomial standard errors in any of the 24 IBM groups. On the A0 and B0 bits none does. The largest shift there is 7.7×10^-3, in Sherbrooke group 1.

The registration considered only the A0-B0 detuning and only the A0 and B0 bits. The friend qubits carry the largest effect in the data set. In Sherbrooke group 3, Bob's friend B1 shifts by 2.7×10^-2 (151 standard errors) when Alice changes setting, and B1 is 3.7 MHz from A0 in frequency. So "no large shifts" holds only for A0 and B0. Applied to all qubit pairs across the two sides, the near-resonance rule would have flagged this group. It would also have flagged two groups with no signal: Sherbrooke group 2 (A1 and B0, 3.4 MHz apart) and Brisbane group 6 (A2 and B0, 4.1 MHz apart).

**P2: refuted as registered.** We predicted that on Eagle devices the off-resonant shifts would point along the measured correlation differences. Four sides were informative, and 96% of the signal norm lies off the predicted direction.

A post-hoc analysis of all six bits shows why the registered statistic was the wrong instrument for this circuit. In Sherbrooke group 1 the same shift appears on A0 and on both of its copies, and in Brisbane group 2 mostly so. These effects arose before the copy gates, so they are not readout errors of the main qubit.

Taking each main bit minus the mean of its two copies removes them. What remains in Brisbane group 3 and Sherbrooke groups 2 and 6 is a component along the correlation differences on both sides, of 3.9 to 8.4×10^-4 at 7 to 24 standard errors, with nothing significant perpendicular to it. That is the class-R signature, appearing after the copy. Sherbrooke group 3, where the copies themselves behave anomalously, is excluded from this statement.

**P3: not testable.** This was the same prediction for Heron devices. Neither Heron device shows anything above 5 standard errors, in either statistic.

### What this means

A class-R component is present in the 2025 data; where it can be isolated, it appears after the copy gates. The registered prediction failed because larger effects from before the copy dominated it.

The pre-copy effect in Sherbrooke group 1 (7.7×10^-3, far from A0-B0 resonance) is unexplained.

All six-bit results are post hoc, and they were found partly by an external reviewer. They are not confirmations.

The quiet Heron devices with tunable couplers are consistent with the exchange picture. They were also expected on other grounds, since the authors had already reported the Heron results, so they add little.

## Second blind test: cross-pair signalling (pending)

After the external review we fitted the exchange-like signal against qubit detuning. It falls as |f_A − f_B|^(−1.02 ± 0.09) in the idle test (31 pairs) and ^(−1.02 ± 0.14) in the Bell test (27 pairs), with R·|Δ| around 28 kHz (interquartile range 20–43 kHz). A Gaussian fall-off, as a drive leak inside the pulse band would give, fits worse. This is post hoc; see `notes/12`.

The law predicts exchange-like signalling for any two qubits at distance two. In the 2024 idle runs all pairs ran at once with independent settings, so qubits of different pairs form extra pairs. As far as we know, nobody has computed their cross-signalling.

We froze a test on them in `notes/13` (commit 1791983): 9 primary pairs where the law predicts a detectable signal (14.9 to 69.5 MHz, expected 3.4 to 15 standard errors), 7 far-off-resonance controls where it predicts none, and the mirror relations. The decision rules are in the note.

The candidate list used only topology, calibration and trial counts. The test will run no earlier than three days after the release `prereg-crosspair`, also archived on Zenodo as [doi:10.5281/zenodo.24679049](https://doi.org/10.5281/zenodo.24679049) (created 2026-11-30 09:29:14 UTC). We will report the outcome whatever it is.

On 2026-11-30, before the run, we registered an addendum (notes/14): the amplitude law holds within pairs only up to about 22 MHz, so the frozen amplitude rule, which extrapolates it, is likely to fail for six of the nine pairs for a reason already visible within pairs. The frozen rules stay primary; two secondary rules read the three pairs inside the law's range and the six beyond it separately.

## Repository layout

- `src/nsreanalysis`: loaders, statistics, models, the frozen tests
- `scripts`: fetch the data, reproduce the paper, run each test
- `notes/01`–`14`: one note per step, in order
- `results`: JSON output of each run
- `tests`: unit tests on synthetic data

The raw data and the paper are not included. `scripts/fetch_data.py` and `scripts/fetch_data_2025.py` download them from Zenodo and arXiv; the Zenodo files are checked against their published MD5 sums.

## Reproduce

Requires Python 3.11+ and `pdftotext` from poppler (for the paper tables).

```sh
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest
python -I scripts/fetch_data.py data
python -I scripts/reproduce.py data
python -I scripts/run_mirror.py data
python -I scripts/run_conservation.py data
python -I scripts/run_readout.py data
python -I scripts/explore_mirror.py data
python -I scripts/explore_conservation.py
python -I scripts/fetch_data_2025.py data
python -I scripts/run_obj2025.py data
python -I scripts/explore_obj2025.py data
python -I scripts/explore_amplitude.py
python -I scripts/make_figures.py data    # needs the "figures" extra
python -I scripts/paper_numbers.py data   # every number the paper quotes
```

The table parser depends on the text layout of arXiv:2409.11348v2, which is not checksum-verified.

## Licence and credit

The code is under the MIT licence. The data belong to their authors and are used under CC BY 4.0; please cite the original papers above.

We have no affiliation with the authors or with IBM.
