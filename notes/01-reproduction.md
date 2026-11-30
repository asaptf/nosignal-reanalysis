# Step 1–2: reproduction and what the calibration data allow

Source: Zenodo 13771265 (33 files, md5 verified), arXiv:2409.11348v2.
Run: `python -I scripts/fetch_data.py data && python -I scripts/reproduce.py data`.

## Reproduction

* Settings are indexed `i = a + 2b`; Alice is classical bit 0 (rightmost).
  With this, the raw counts reproduce the authors' summary files for all
  12 runs (4 devices × tests a, b, c) to floating-point precision, including
  trial counts (Kyiv test a has 58 jobs, as stated in the paper).
* Against Tables II–IX: every printed dP agrees to its last digit, except
  Table VI (Kyoto, test c).

## Discrepancies with the paper

1. **Table VI (Kyoto, test c) is misaligned.** The data contain 9 pairs; the
   table lists 8 labels without 60-64. From the third row on, each row's dP
   values belong to the pair one line above in the data: the values printed
   for 42-59 are those of 60-64, the values printed for 116-120 are those of
   42-59, and so on. The f_A−B column follows the labels, not the values. The
   largest Kyoto test-c effect (≈23·10⁻⁴, ≈18σ) is therefore pair 42-59
   (Δf = −1.6 MHz), not 116-120 (Δf = 3.7 MHz). The true 97-113 values
   (dP0* = −11.2·10⁻⁴, ≈8.7σ) are not in the paper.
2. **Kyoto test b, last pair.** The data header says 80-91-90; the paper
   says 80-79-91, the same as test a. The printed values match the data, so
   only the qubit identity is in doubt. Δf would be 116 MHz instead of −26 MHz.
   Small effect (≤ 2·10⁻⁴), but the frequency difference is the key covariate.
3. **Brisbane test c, pair 44-65** is in the data but not in Table VII
   (largest |dP| = 2.95·10⁻⁴ ≈ 2.3σ).
4. Δf in the tables matches the calibration snapshots to rounding except
   Kyoto 116-120 (3.45 vs 3.7 MHz).

## Calibration data

One snapshot per device: Sherbrooke 08-08, Brisbane 08-16, Kyoto 08-24,
Kyiv 08-26 (Kyiv tests b and c ran in September). Columns: frequency,
anharmonicity, T1, T2, readout errors and length, gate errors and times.

* **No coupling strengths (J) and no ZZ rates.** An exchange model's
  *amplitude* needs J between A, S and B, so it is not parameter-free from
  these data. What is parameter-free is the *pattern* of the four dP.
* Kyiv's anharmonicity is recorded as 0 for every qubit (missing).
* The snapshot dates do not coincide with the runs. Where |Δf| is below
  1 MHz, a drift of tens of kHz changes the predicted amplitude materially.
* Readout length 1244–1400 ns depending on device.

## Correction (2026-11-30, after an external review)

Item 1 above draws the wrong conclusion from the misalignment. The data
(results/reproduction.json, kyoto/c) give: 116-120 dP0* = −36.8·10⁻⁴,
42-59 max |dP| = 24.5·10⁻⁴, 84-103 dP*0 = 35.7·10⁻⁴. So the largest Kyoto
test-c entry belongs to **116-120**, and in the paper it is printed under
68-85; the values printed under 116-120 are those of 42-59. The shift
itself, the missing 97-113 values and the f_A−B column following the labels
are as stated.
