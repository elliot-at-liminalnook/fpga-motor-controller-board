"""Where the raw public files live, and small readers. SPDX-License-Identifier: MIT"""
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
RAW = HERE.parents[1] / "data" / "raw" / "motors"


def lvm(path, columns):
    """Numeric rows of a LabVIEW text file. Headers repeat inside the file."""
    out = []
    with open(path, errors="replace") as f:
        for line in f:
            cell = line.split("\t")
            if len(cell) < columns:
                continue
            try:
                out.append([float(x) for x in cell[:columns]])
            except ValueError:
                continue
    return np.array(out)


def u8(volts, rpm, amps, kind):
    """One U8Lite record. Parsed copies are cached beside the raw files."""
    root = RAW / "u8-dyno"
    cache = root / "cache" / f"{volts}V_{rpm}_{amps}_{kind}.npy"
    if not cache.exists():
        cache.parent.mkdir(exist_ok=True)
        x = lvm(root / f"{volts}V" / f"{rpm}RPM{amps}A_{kind}.lvm", {"daq": 9, "trq": 3, "celcius": 2}[kind])
        np.save(cache, x.astype(np.float32))
    return np.load(cache).astype(float)
