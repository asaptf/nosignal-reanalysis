"""Load the raw counts published on Zenodo (record 13771265).

Each job file ``results_tests_<j>.csv`` has one row per (circuit, qubit pair)
with columns ``00, 01, 11, 10`` (counts per bit string), ``i`` (setting index)
and ``q`` (pair index). Bit strings are little-endian: the rightmost character
is classical bit 0, which is Alice; the leftmost is Bob. The setting index is
``i = a + 2 b`` (this is what makes the authors' ``bellan.py`` labels come
out as signalling rather than local differences, and it reproduces their
numbers exactly).
"""

from __future__ import annotations

import csv
import re
from dataclasses import dataclass
from pathlib import Path

import numpy as np

DEVICES = ("kyoto", "brisbane", "sherbrooke", "kyiv")
TESTS = ("a", "b", "c")

# (device, test) -> (extracted folder, authors' summary file)
RUNS: dict[tuple[str, str], tuple[str, str]] = {
    ("kyoto", "a"): ("results-ky1-aug24", "kyoto1-big.txt"),
    ("kyoto", "b"): ("results-ky1xx-aug24", "kyoto1-big00.txt"),
    ("kyoto", "c"): ("results-ky3xx-aug24", "kyoto3-big00.txt"),
    ("brisbane", "a"): ("results-br1-aug24", "brisbane1-big.txt"),
    ("brisbane", "b"): ("results-br1xx-aug24", "brisbane1-big00.txt"),
    ("brisbane", "c"): ("results-br3xx-aug24", "brisbane3-big00.txt"),
    ("sherbrooke", "a"): ("results-sh1-aug24", "sherbrooke1-big.txt"),
    ("sherbrooke", "b"): ("results-sh1xx-aug24", "sherbrooke1-big00.txt"),
    ("sherbrooke", "c"): ("results-sh3xx-aug24", "sherbrooke3-big00.txt"),
    ("kyiv", "a"): ("results-ki1-aug24", "kyiv1-big.txt"),
    ("kyiv", "b"): ("results-ki1xx", "kyiv1-big00.txt"),
    ("kyiv", "c"): ("results-ki3", "kyiv3-big00.txt"),
}

# outcome order used throughout: (A, B) = (+,+), (+,-), (-,+), (-,-),
# where + is readout 0. Bit string "ba" (little-endian).
OUTCOMES = ("00", "10", "01", "11")


@dataclass
class Run:
    device: str
    test: str
    pairs: list[tuple[int, ...]]
    """Qubits per pair as listed in the authors' header: (A, S, B) or (A, B)."""
    counts: np.ndarray
    """Shape (jobs, pairs, 4 settings i = a + 2b, 4 outcomes in ``OUTCOMES`` order)."""

    @property
    def names(self) -> list[str]:
        return ["-".join(map(str, p)) for p in self.pairs]


def parse_pairs(summary: Path) -> list[tuple[int, ...]]:
    """Read the qubit list from the third line of an authors' summary file."""
    line = summary.read_text(errors="replace").splitlines()[2]
    body = line.split(":", 1)[1] if ":" in line else line
    groups = re.findall(r"\[([\d,\s]+)\]", body)
    if groups:
        return [tuple(int(x) for x in g.split(",")) for g in groups]
    # "qubits 2, 8, 12 +-1": source qubit S with A = S - 1, B = S + 1
    nums = [int(x) for x in re.findall(r"\d+", body.split("+-")[0])]
    return [(s - 1, s, s + 1) for s in nums]


def job_files(folder: Path) -> list[Path]:
    files = list(folder.glob("results_tests_*.csv"))
    return sorted(files, key=lambda p: int(p.stem.rsplit("_", 1)[1]))


def load_run(data_dir: Path, device: str, test: str) -> Run:
    folder, summary = RUNS[(device, test)]
    pairs = parse_pairs(data_dir / "raw" / "zenodo-13771265" / summary)
    files = job_files(data_dir / "extracted" / folder)
    counts = np.zeros((len(files), len(pairs), 4, 4), dtype=np.int64)
    for j, f in enumerate(files):
        with f.open(newline="") as fh:
            for row in csv.DictReader(fh):
                q, i = int(row["q"]), int(row["i"])
                counts[j, q, i] += [int(row[o]) for o in OUTCOMES]
    return Run(device, test, pairs, counts)
