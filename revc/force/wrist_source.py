"""Load only pinned public CSV records. No downloaded program is executed.

Source: Aleksander Skrede, NTNU (2024), DOI 10.5281/zenodo.11075230,
CC BY 4.0, https://creativecommons.org/licenses/by/4.0/. Original data
not redistributed. Our analyses use selected columns, new alignment,
calibration, combinations, and simulated loads. See the study source log.
"""
import csv
import hashlib
import io
import subprocess
from dataclasses import dataclass
from . import EVIDENCE, ROOT
from ..held import digest, need
import numpy as np

LOCATION = ROOT/"docs/datasheets/revc/force"
SOURCE = "https://zenodo.org/api/records/11075230/files/"
MANIFEST = EVIDENCE/"wrist_inputs.csv"
TITLES = ("baseline", "vibrations", "vibrations-contact")
CHANNELS = ("accel", "wrench", "orientations")
ACCEL = "ax,ay,az"
WRENCH = "fx,fy,fz,tx,ty,tz"
ROTATION = ",".join(f"r{1+i//3}{1+i%3}" for i in range(9))
STATIC = f"{WRENCH},{ACCEL},gx,gy,gz,{ROTATION}"


def layout():
    yield "0-calibration_fts-accel.csv", STATIC
    for i, title in enumerate(TITLES, 1):
        for channel, columns in zip(CHANNELS, [ACCEL, WRENCH, ROTATION], strict=True):
            yield f"{i}-{title}_{channel}.csv", "t,"+columns


def read(path, byte_count, expected_hash, upstream, fetch=False):
    if fetch and not path.exists():
        need(not path.is_symlink() and 0 < byte_count < 400000, "bad wrist file")
        path.parent.mkdir(parents=True, exist_ok=True)
        part = subprocess.run(["curl", "-q", "--proto", "=https", "--fail", "--silent",
                               "--show-error", "--max-filesize", str(byte_count),
                               "--max-time", "90", "--retry", "2",
                               SOURCE+path.name+"/content"], capture_output=True, check=True).stdout
        need(len(part) == byte_count and hashlib.sha256(part).hexdigest() == expected_hash,
             "wrist download changed")
        with path.open("xb") as f:
            f.write(part)
    need(path.is_file() and not path.is_symlink() and path.stat().st_size == byte_count and
         digest(path) == expected_hash, "missing or changed public wrist data. Use --fetch once")
    data = path.read_bytes()
    # Zenodo's additional integrity field. SHA-256 above is the local pin.
    need("md5:"+hashlib.md5(data, usedforsecurity=False).hexdigest() == upstream,
         "provider digest mismatch")
    return data


def load_array(data, header):
    first, *lines = data.decode("ascii").splitlines()
    need(first == header, "unexpected units or column order")
    a = np.loadtxt(io.StringIO("\n".join(lines)), delimiter=",", comments=None, ndmin=2)
    need(a.shape[1] == header.count(",")+1 and np.all(np.isfinite(a)), "invalid wrist value")
    if header == STATIC:
        need(len(a) == 24, "missing static pose")
    else:
        t = a[:, 0]
        need(np.max(abs(t)) < 2**53 and np.all(t == t.round()) and np.all(np.diff(t) > 0),
             "invalid sensor clock")
    if header.endswith(ROTATION):
        R = a[:, -9:].reshape(-1, 3, 3)
        need(np.max(abs(R.transpose(0, 2, 1)@R-np.eye(3))) < 5e-6 and
             np.max(abs(np.linalg.det(R)-1.)) < 5e-6, "invalid coordinate transform")
    return a


@dataclass
class Take:
    title: str
    accel: np.ndarray
    wrench: np.ndarray
    orientations: np.ndarray


def load(fetch=False):
    inventory = list(csv.DictReader(MANIFEST.read_text().splitlines()))
    need([r["file"] for r in inventory] == [k for k, _ in layout()], "wrist manifest incomplete")
    cols = {}
    for (k, header), row in zip(layout(), inventory, strict=True):
        content = read(LOCATION/k, int(row["bytes"]), row["sha256"], row["provider"], fetch)
        cols[k] = load_array(content, header)
    takes = [Take(label, *(cols[f"{i}-{label}_{s}.csv"] for s in CHANNELS))
             for i, label in enumerate(TITLES, 1)]
    return cols["0-calibration_fts-accel.csv"], takes
