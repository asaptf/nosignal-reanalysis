"""Download the Zenodo record and the paper, verify, unpack.

    python -I scripts/fetch_data.py data

Zenodo 13771265 (CC BY 4.0) goes to data/raw/zenodo-13771265, every file
checked against the record's md5. Zip archives are unpacked into
data/extracted after a path check. The authors' Python scripts are kept as
data and never executed. The paper (arXiv:2409.11348v2) goes to data/paper
and is converted with ``pdftotext -layout``; the table parser in
``nsreanalysis.published`` relies on that exact layout.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import zipfile
from pathlib import Path

RECORD = "https://zenodo.org/api/records/13771265"
PAPER = "https://arxiv.org/pdf/2409.11348v2"


def get(url: str) -> bytes:
    # curl, not urllib: python.org builds on macOS ship without the system CA store
    return subprocess.run(
        ["curl", "-sSfL", "--max-time", "300", url], check=True, capture_output=True
    ).stdout


def main(data_dir: Path) -> int:
    raw = data_dir / "raw" / "zenodo-13771265"
    raw.mkdir(parents=True, exist_ok=True)
    record = json.loads(get(RECORD))
    (data_dir / "raw" / "zenodo-13771265.record.json").write_text(json.dumps(record, indent=1))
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
    out = data_dir / "extracted"
    out.mkdir(exist_ok=True)
    for z in sorted(raw.glob("*.zip")):
        with zipfile.ZipFile(z) as zf:
            for n in zf.namelist():
                p = Path(n)
                if p.is_absolute() or ".." in p.parts:
                    raise ValueError(f"{z.name}: unsafe member {n!r}")
            zf.extractall(out)
    paper = data_dir / "paper"
    paper.mkdir(exist_ok=True)
    pdf = paper / "2409.11348.pdf"
    if not pdf.exists():
        pdf.write_bytes(get(PAPER))
    subprocess.run(["pdftotext", "-layout", str(pdf), str(paper / "paper.txt")], check=True)
    print(f"{len(record['files'])} files verified; archives unpacked; paper converted")
    return 0


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1] if len(sys.argv) > 1 else "data")))
