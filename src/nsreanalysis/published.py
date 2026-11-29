"""Numbers as published: the authors' summary files and the paper's tables.

The paper tables are parsed from ``pdftotext -layout`` output of
arXiv:2409.11348v2 (``data/paper/paper.txt``). Line ranges refer to that file.
"""

from __future__ import annotations

import re
from pathlib import Path

NUM = r"-?\d+(?:\.\d+)?(?:e-?\d+)?"


def authors_summary(path: Path) -> list[dict]:
    """Per pair: trials, Bell value and the four dP from ``bellan.py`` output."""
    out: list[dict] = []
    cur: dict | None = None
    order = {"00-01": 0, "10-11": 1, "00-10": 2, "01-11": 3}
    for line in path.read_text(errors="replace").splitlines():
        if line.startswith("qubit:"):
            cur = {"dp": [None] * 4}
            out.append(cur)
        elif cur is None:
            continue
        elif line.startswith("Trials:"):
            cur["trials"] = int(line.split()[1])
        elif line.startswith("Bell ="):
            cur["bell"] = float(line.split()[2])
        elif line[:5] in order:
            parts = line.split()
            cur["dp"][order[line[:5]]] = float(parts[2])
    return out


# (device, kind, first line, last line, column half) ; kind "ab" = Tables II-V
_TABLES = [
    ("kyoto", "ab", 297, 309, None),
    ("brisbane", "ab", 316, 327, None),
    ("sherbrooke", "ab", 362, 374, None),
    ("kyiv", "ab", 381, 393, None),
    ("kyoto", "c", 423, 430, "left"),
    ("kyiv", "c", 423, 430, "right"),
    ("brisbane", "c", 437, 444, "left"),
    ("sherbrooke", "c", 474, 481, "left"),
]


def _tol(token: str) -> float:
    """Half a unit in the last printed digit."""
    if "." in token:
        return 0.5 * 10 ** (-len(token.split(".")[1]))
    return 0.5


def paper_tables(paper_txt: Path) -> dict[tuple[str, str], dict[str, dict]]:
    """Return ``{(device, test): {pair: {"dp": [4 floats], "tol": [...], ...}}}``.

    dP values are in units of 1e-4, as printed.
    """
    # split on "\n" only: str.splitlines() also breaks on the form feeds that
    # pdftotext puts between pages, which would shift the line numbers
    lines = paper_txt.read_text().split("\n")
    out: dict[tuple[str, str], dict[str, dict]] = {}
    for device, _kind, first, last, half in _TABLES:
        for raw in lines[first - 1 : last]:
            if half is not None:
                rows = re.findall(rf"(\d+-\d+)\s+((?:{NUM}\s+){{4}}{NUM})", raw)
                rows = rows[:1] if half == "left" else rows[1:2]
                for pair, nums in rows:
                    toks = nums.split()
                    out.setdefault((device, "c"), {})[pair] = {
                        "dp": [float(t) for t in toks[:4]],
                        "tol": [_tol(t) for t in toks[:4]],
                        "f_ab_mhz": float(toks[4]),
                    }
                continue
            m = re.match(rf"\s*(\d+-\d+-\d+)\s+((?:{NUM}\s+){{10}}{NUM})\s*$", raw)
            if not m:
                raise ValueError(f"unparsed table line {raw!r}")
            pair, toks = m.group(1), m.group(2).split()
            out.setdefault((device, "a"), {})[pair] = {
                "chsh": float(toks[0]),
                "sigma_chsh": float(toks[1]),
                "dp": [float(t) for t in toks[2:6]],
                "tol": [_tol(t) for t in toks[2:6]],
                "f_ab_mhz": float(toks[10]),
            }
            out.setdefault((device, "b"), {})[pair] = {
                "dp": [float(t) for t in toks[6:10]],
                "tol": [_tol(t) for t in toks[6:10]],
                "f_ab_mhz": float(toks[10]),
            }
    return out


def calibration_frequencies(csv_path: Path) -> dict[int, float]:
    """Qubit -> drive frequency in MHz from an IBM calibration snapshot."""
    import csv

    with csv_path.open(newline="") as fh:
        return {int(r["Qubit"]): float(r["Frequency (GHz)"]) * 1e3 for r in csv.DictReader(fh)}
