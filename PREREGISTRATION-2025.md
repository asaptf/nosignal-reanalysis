# Pre-registration of the 2025 blind test

We froze the analysis in commit `ec1731d`. The disclosure below lists what we had already seen.

The full hash is `ec1731d5d8c47c46ff0ff34b4e143940982ec30a` (author date 2026-11-30T08:07:18+01:00). The note is `notes/09-preregistration-2025.md`.

## What had been seen

At the time this repository was first made public, the test had not been run and no outcome statistic of the 2025 data had been computed. What had been read is listed in the note: the scripts, the calibration files, the paper's text (including the Bell values per group and which groups the authors flag as signalling), and the loader's array shapes and trial totals.

On the last item, to be exact: the loader parsed the raw count files in order to check array shapes and trial totals. We looked only at the shapes and the totals (500,000 per setting per job). We computed and saw no marginal difference, sign, direction or correlation. The note's line "Not opened: the raw counts" should be read in this sense.

One correction to the note. It says header lines of two result files were read. In fact lines 2 to 4 of all four result text files were read, which hold the run description and the qubit lists, together with the column-name line of one raw-count file. None of these lines contains a count, a probability or a signalling value.

## Predictions

P1: no shift above 10^-2 in any of the 24 groups. A group fails if some |dP| exceeds 10^-2 by more than three binomial standard errors. That is 96 contrasts, with no multiplicity correction.

P2: on Eagle, the readout test as frozen in commit `e67ed13`, unchanged, excluding Sherbrooke group 5, which is 11 MHz from resonance.

P3: the same test on Heron, as a secondary prediction.

P2 and P3 can each come out "not testable" if fewer than three sides are informative.

The readout model was written for two measured bits. Applying it to the six-qubit circuit assumes that the copy gates and imperfect copies keep it valid.

The outcome will be reported whatever it is.

## A mismatch found before the run

Note 09 promises r, τ and κ for every side. The frozen runner skips Sherbrooke group 5 before computing them; it still reports that group's dP and σ.

The frozen code is kept as it is. The side statistics of group 5 will be computed in a separate, labelled follow-up after the run.

## Timestamp

The public GitHub repository and the release named `prereg-2025` date this state. The git dates are self-reported and are not evidence on their own. A stronger option would be a deposit in an immutable registry (OSF or Zenodo), which we may add.

The first run will be published as a separate commit, with its command, log and output. It will change none of the frozen files.

## Frozen files

SHA-256 of the frozen files at commit `ec1731d`:

| file | SHA-256 |
|---|---|
| `notes/09-preregistration-2025.md` | `2b0f9c5e8f3e7fd0f95f706291a17a5a12fe25613a65b020b9494314ef735a96` |
| `scripts/run_obj2025.py` | `cd8ec3e2951151d19bca301a855ea1cf364950797b2eae70694d7718a67ae7ea` |
| `src/nsreanalysis/obj2025.py` | `86367d01ac372a44563290fd45be81ecdc7ea2ac408f070ac5d3ae1174e172d9` |
| `src/nsreanalysis/readout_xtalk.py` | `f86ba3cf334229ad7ffedc2ffb0ab78ef7ffcd683cecd271f457948719ce07c4` |
| `src/nsreanalysis/stats.py` | `12de7256b94fab6b59d2657e1ba8167907474c6610e063db49ee12b53fae83bb` |

To check one:

```sh
git show ec1731d:<file> | shasum -a 256
```
