"""Download the 2025 follow-up data (Zenodo 15633320) without looking at results.

    python -I scripts/fetch_data_2025.py data

Files go to data/raw/zenodo-15633320, each checked against the record's md5.
Zip archives are unpacked into data/extracted/obj2025 after a path check.
Nothing is printed from the result files: until the pre-registration for this
data set is committed, only the scripts and calibration files may be read.
The authors' Python scripts are kept as data and never executed.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import zipfile
from pathlib import Path

RECORD = "https://zenodo.org/api/records/15633320"


def get(url: str) -> bytes:
    # curl, not urllib: python.org builds on macOS ship without the system CA store
    return subprocess.run(
        ["curl", "-sSfL", "--max-time", "300", url], check=True, capture_output=True
    ).stdout


def main(data_dir: Path) -> int:
    raw = data_dir / "raw" / "zenodo-15633320"
    raw.mkdir(parents=True, exist_ok=True)
    record = json.loads(get(RECORD))
    (data_dir / "raw" / "zenodo-15633320.record.json").write_text(json.dumps(record, indent=1))
    for f in record["files"]:
        name = f["key"]
        if "/" in name or name.startswith("."):
            raise ValueError(f"unexpected file name {name!r}")
        path = raw / name
        if not path.exists():
            path.write_bytes(get(f["links"]["self"]))
        md5 = "md5:" + hashlib.md5(path.read_bytes()).hexdigest()
        if md5 != f["checksum"]:
            raise ValueError(f"{name}: checksum {md5} != {f['checksum']}")
    out = data_dir / "extracted" / "obj2025"
    out.mkdir(parents=True, exist_ok=True)
    for z in sorted(raw.glob("*.zip")):
        with zipfile.ZipFile(z) as zf:
            for n in zf.namelist():
                p = Path(n)
                if p.is_absolute() or ".." in p.parts:
                    raise ValueError(f"{z.name}: unsafe member {n!r}")
            zf.extractall(out / z.stem)
    print(f"{len(record['files'])} files verified; archives unpacked into {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1] if len(sys.argv) > 1 else "data")))
