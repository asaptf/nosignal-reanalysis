# Reanalysis of the IBM no-signalling violations

An independent reanalysis of the public data behind

> T. Rybotycki, T. Białecki, J. Batle, A. Bednorz, "Violation of No-Signaling on a Public Quantum Computer", Advanced Quantum Technologies 8, 2400661 (2025). [doi:10.1002/qute.202400661](https://doi.org/10.1002/qute.202400661), [arXiv:2409.11348](https://arxiv.org/abs/2409.11348). Data: [doi:10.5281/zenodo.13771265](https://doi.org/10.5281/zenodo.13771265) (CC BY 4.0).

The authors ran Bell and no-signalling tests on four IBM Eagle processors (ibm_kyoto, ibm_brisbane, ibm_sherbrooke, ibm_kyiv) with about 10^7 to 10^8 trials per test. They found marginal probabilities on one qubit that depend on the measurement setting of another, far beyond statistical error, and identified no mechanism.

There are three tests:

- (a) a Bell test on qubits A and B two apart, entangled through a middle qubit S;
- (b) the same qubits without entanglement ("idle");
- (c) an idle test on qubits four apart.

Signalling is measured by four differences: dP0\* and dP1\* (Alice's marginal as Bob changes setting), dP\*0 and dP\*1 (Bob's marginal as Alice changes setting).

## What we found

**Reproduction.** From the raw counts we reproduce the authors' summary files (trial totals, CHSH values and the four marginal differences per pair) to floating-point precision, and the four marginal differences in Tables II–IX of the paper to their printed digits, with one exception. In Table VI (Kyoto, test c), from the third row on, each printed row carries the values of the pair one line above it in the data. The largest Kyoto test-c entry (−36.8×10^-4) belongs to pair 116-120 but is printed under 68-85; the values printed under 116-120 belong to 42-59; the values of 97-113 are missing. Our first account of this shift was wrong and was corrected after an external review; `notes/01` has a correction section. It also describes two smaller label issues.

**The large violations are consistent with coherent exchange.** They reach 5×10^-2 and occur only when A and B are within about 10 MHz of each other in frequency. The 10 MHz scale is an empirical observation, and the frequencies come from calibration snapshots taken on other days. The pattern is consistent with coherent excitation exchange between A and B, directly or through S. Exchange makes two predictions with no free parameters. In the idle test, Alice's and Bob's shifts mirror each other: dP0\* = dP\*1 and dP1\* = dP\*0. In the Bell test, excitation conservation forces K = dP0\* − dP1\* + dP\*0 − dP\*1 = 0 for any input state. Both hold. For 31 idle-test pairs the mirror relation has slope 0.954 and correlation 0.98; for 34 Bell-test pairs the conservation relation has slope 0.990. In the strongest Bell pairs the two halves of K are each about ±200×10^-4 and cancel to a few ×10^-4.

Caveats. The model tolerances were wider than the signal for 12 of 31 idle-test pairs and 19 of 34 Bell-test pairs, so the verdicts rest mostly on the near-resonant pairs and on the slopes. Nine Bell-test pairs have |K| above three standard errors. Five of them are more than 50 MHz from resonance, where the weak component described next dominates; one is 17 MHz away; in the other three, which are near resonance, |K| is 10–13% of the signal. A second, first-order Bell relation that depends on the Bell phase failed in 27 of 34 pairs, so the pattern of amplitudes is not fully explained.

**The weak off-resonance component is consistent with correlated readout errors.** Far from resonance the Bell test still shows a weak component of about 10^-3. It points along the measured changes of the correlation ⟨Z_A Z_B⟩, which is what correlated readout errors produce. All 8 sides tested are consistent, 5% of the signal norm lies off the predicted direction, and the implied crosstalk coefficients are 0.06–0.36%. The 8 sides come from 7 pairs on two of the four devices (Brisbane and Sherbrooke), the only ones with Bell-test pairs 30 MHz or more off resonance.

**Test c is unexplained.** The marginal shifts on qubits four apart reach about 4×10^-3 (largest |dP| 3.8×10^-3). They are neither mirror-symmetric nor conserving. For 8 of 11 pairs they are larger than a readout model with crosstalk coefficients up to 5% could produce. Their cause is open.

| component | where | size | test | outcome |
|---|---|---|---|---|
| coherent exchange between A and B | tests a and b, within ~10 MHz of resonance | up to 5×10^-2 | mirror (b), conservation (a) | consistent |
| correlated readout errors | test a, off resonance | ~10^-3 | direction along correlation changes | consistent |
| unknown | test c | up to ~4×10^-3 | – | open |

Neither component bears on no-signalling as a principle. If the coupling acts during the circuit, one qubit really does influence the other through the chip, and no-signalling for spacelike-separated parties says nothing about that. Correlated readout errors only change the recorded marginals.

## How it was done

Each test was written down and committed before it was run on the data: the prediction, the tolerance, the pair selection, the error model and the decision rule. Until then the analysis code was checked only on simulated data.

These tests were not blind. The paper's tables had been read during the reproduction. For the Bell test, the conservation relation was checked from memory on three rows before it was written down. The off-resonant pattern had been seen before the readout hypothesis was formulated. Each pre-registration note says what had been seen.

Errors come from the job-to-job spread, floored at the binomial error. Two checks use binomial errors only: P1 of the 2025 test below, and the readout check on test c.

Amplitudes are not tested, because the published calibration snapshots contain no qubit-qubit coupling strengths.

## Prior work

We found no earlier quantitative test of a mechanism on these data.

According to the authors' page (https://users.fuw.edu.pl/~abednorz/bell/index.html), a Physical Review Applied referee of the original paper suggested measurement crosstalk in general terms, without a reanalysis.

The authors' follow-up, A. Bednorz, J. Batle, T. Białecki, J. K. Korbicz, "Closing objectivity loophole in Bell tests on a public quantum computer", [arXiv:2506.08940](https://arxiv.org/abs/2506.08940), reports signalling on Eagle and much less on Heron r1 (ibm_torino). On Heron r2 (ibm_kingston) no statistically significant signalling was reported. The cause is left open.

G. N. M. Tabia et al., Quantum Sci. Technol. 10, 035056 (2025), [arXiv:2503.18949](https://arxiv.org/abs/2503.18949), detect crosstalk statistically in Bell tests on older IBM devices, without a mechanism.

The physics itself (crosstalk between qubits of similar frequency, readout crosstalk) is well known in device physics. What is new here is identifying it in these data and testing it through symmetries.

## Blind test, pending

The follow-up's data are public ([doi:10.5281/zenodo.15633320](https://doi.org/10.5281/zenodo.15633320), CC BY 4.0). We pre-registered a test on them in commit `ec1731d`, before computing any outcome statistic; see [PREREGISTRATION-2025.md](PREREGISTRATION-2025.md).

We test for shifts above 0.01 in all 24 groups; on Eagle we also test whether off-resonant shifts point along the measured correlation differences.

The rule for the first test (P1): a group fails if some |dP| exceeds 10^-2 by more than three binomial standard errors. That is 96 contrasts, with no multiplicity correction. We expect no failures on Eagle because no Eagle pair in that experiment is closer than 11 MHz to resonance. This argument covers only Eagle. Heron frequencies are not published (the couplers are tunable), so for Heron P1 has no such support.

Publishing this repository before running the test is the timestamp.

## Repository layout

- `src/nsreanalysis`: loaders, statistics, models, the frozen tests
- `scripts`: fetch the data, reproduce the paper, run each test
- `notes/01`–`09`: one note per step, in order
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
```

The table parser depends on the text layout of arXiv:2409.11348v2, which is not checksum-verified.

## Licence and credit

The code is under the MIT licence. The data belong to their authors and are used under CC BY 4.0; please cite the original papers above.

We have no affiliation with the authors or with IBM.
