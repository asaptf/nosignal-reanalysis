"""Loader for the 2025 follow-up (Zenodo 15633320, arXiv:2506.08940).

Circuit per group (A2, A1, A0, M, B0, B1, B2): Bell pair on A0 and B0 through
M, then ``rz(alpha); sx; rz(-alpha)`` on A0 and the same with beta on B0
(alpha = a pi/2, beta = (2b - 1) pi/4, setting index i = a + 2b), then A0 is
copied onto A1, A2 and B0 onto B1, B2, then all six are measured.

Bit strings (6 characters) are, left to right, B0 B2 B1 A0 A1 A2 (classical
bits 5..0 for ``measure([A2, A1, A0, B1, B2, B0])``). This matches the
authors' ``bellobjan.py``, where Alice is the rightmost three characters and
Bob the leftmost three. Only A0 and B0 are used here; readout 0 is "+".
"""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path

import numpy as np

A0_CHAR, B0_CHAR = 3, 0

EAGLE_GROUPS = [
    (3, 5, 4, 15, 22, 21, 23),
    (27, 29, 28, 35, 47, 46, 48),
    (40, 42, 41, 53, 60, 59, 61),
    (65, 67, 66, 73, 85, 84, 88),
    (78, 80, 79, 91, 98, 97, 99),
    (103, 105, 104, 111, 122, 121, 123),
]
TORINO_GROUPS = [  # from the authors' bellobj.py
    (3, 5, 4, 16, 23, 22, 24),
    (28, 30, 29, 36, 48, 47, 49),
    (41, 43, 42, 54, 61, 60, 62),
    (66, 68, 67, 74, 86, 85, 87),
    (79, 81, 80, 92, 99, 98, 100),
    (104, 106, 105, 112, 124, 123, 125),
]
KINGSTON_GROUPS = [  # from Table 3 of arXiv:2506.08940
    (2, 4, 3, 16, 23, 22, 24),
    (28, 30, 29, 38, 49, 48, 50),
    (42, 44, 43, 56, 63, 62, 64),
    (68, 70, 69, 78, 89, 88, 90),
    (82, 84, 83, 96, 103, 102, 104),
    (108, 110, 109, 118, 129, 128, 130),
]

RUNS = {
    "brisbane": (
        "results-br-objn",
        EAGLE_GROUPS,
        "ibm_brisbane_calibrations_2025-04-08T20_52_35Z.csv",
        "eagle",
    ),
    "sherbrooke": (
        "results-sh-objn",
        EAGLE_GROUPS,
        "ibm_sherbrooke_calibrations_2025-04-08T15_16_09Z.csv",
        "eagle",
    ),
    "torino": (
        "results-torino",
        TORINO_GROUPS,
        "ibm_torino_calibrations_2025-05-22T07_45_32Z.csv",
        "heron",
    ),
    "kingston": (
        "results-kingston",
        KINGSTON_GROUPS,
        "ibm_kingston_calibrations_2025-05-22T03_19_03Z.csv",
        "heron",
    ),
}


@dataclass
class Calib:
    readout_r: dict[int, float]
    freq_mhz: dict[int, float]
    """Empty for Heron: the snapshot has no frequency column."""


def load_calibration(path: Path) -> Calib:
    r, f = {}, {}
    with path.open(newline="") as fh:
        for row in csv.DictReader(fh):
            q = int(row["Qubit"])
            r[q] = 1 - float(row["Prob meas0 prep1 "]) - float(row["Prob meas1 prep0 "])
            if "Frequency (GHz)" in row and row["Frequency (GHz)"]:
                f[q] = float(row["Frequency (GHz)"]) * 1e3
    return Calib(r, f)


def outcome_index(bits: str) -> int:
    """(A0, B0) outcome in the order (++), (+-), (-+), (--)."""
    a, b = int(bits[A0_CHAR]), int(bits[B0_CHAR])
    return 2 * a + b


def job_files(folder: Path) -> list[Path]:
    files = list(folder.rglob("results_tests_*.csv"))
    return sorted(files, key=lambda p: int(p.stem.rsplit("_", 1)[1]))


def load_counts(folder: Path, n_groups: int) -> np.ndarray:
    """Counts of shape (jobs, groups, 4 settings, 4 outcomes) for (A0, B0)."""
    files = job_files(folder)
    counts = np.zeros((len(files), n_groups, 4, 4), dtype=np.int64)
    for j, f in enumerate(files):
        with f.open(newline="") as fh:
            reader = csv.DictReader(fh)
            cols = [c for c in reader.fieldnames if c and set(c) <= {"0", "1"} and len(c) == 6]
            idx = {c: outcome_index(c) for c in cols}
            for row in reader:
                q, i = int(row["q"]), int(row["i"])
                for c in cols:
                    v = row[c]
                    if v:
                        counts[j, q, i, idx[c]] += int(float(v))
    return counts
