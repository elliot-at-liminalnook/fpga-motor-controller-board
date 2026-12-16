"""Fetch only the public, pinned telemetry CSVs. No model loading or device access."""
from __future__ import annotations

import argparse
import csv
from dataclasses import dataclass
import hashlib
from pathlib import Path
import re
import time

import requests

from . import HERE, OUT

# The authors' GitHub and Hugging Face copies have the same 485 CSV object IDs.
NAD = "541a93aac4368e73883e86a51f31a7add6bde059"
MIRROR = "88838bce278e381a830a71af83e27dfbb1dac414"
REACHY = "d9f5e315006482635a2effa34488715871d55c13"
SITES = {
    "pollen": (f"https://huggingface.co/datasets/pollen-robotics/anyskin_slip_detection/raw/{REACHY}/",),
    "nad": (
        f"https://raw.githubusercontent.com/Frank-ZY-Dou/Dynamics-Modeling/{NAD}/NeuralActuator/",
        f"https://huggingface.co/datasets/frankzydou/NAD/raw/{MIRROR}/",
    ),
}
LOCK = HERE / "public.csv"
CACHE = OUT / "public"


@dataclass(frozen=True)
class Recording:
    source: str
    path: str
    size: int
    oid: str
    sha256: str

    def __post_init__(self):
        if self.source not in SITES or not re.fullmatch(r"data/(?:[a-zA-Z0-9_-]+/)*[a-zA-Z0-9_-]+\.csv", self.path):
            raise ValueError(self.path)
        if not 0 < self.size <= 12_000_000 or not re.fullmatch("[0-9a-f]{40}", self.oid):
            raise ValueError(self.path)
        if self.sha256 and not re.fullmatch("[0-9a-f]{64}", self.sha256):
            raise ValueError("bad hash")

    @property
    def local(self):
        return CACHE / self.source / self.path

    def verify(self, raw: bytes):
        sig = b"blob %d\0" % len(raw)
        if len(raw) != self.size or hashlib.sha1(sig + raw).hexdigest() != self.oid:
            raise ValueError(f"wrong size or Git blob for {self.path}")
        if self.sha256 and hashlib.sha256(raw).hexdigest() != self.sha256:
            raise ValueError(f"wrong digest for {self.path}")
        return hashlib.sha256(raw).hexdigest()

    def acquire(self, session=None):
        if self.local.exists():
            return self.verify(self.local.read_bytes())
        if session is None:
            raise FileNotFoundError(f"{self.path} missing. Run python3 -B -m revc.force.affordable.public --fetch")
        problem = ""
        for trial in range(3):
            for site in SITES[self.source]:
                time.sleep(.15 + trial)
                try:
                    with session.get(site + self.path, timeout=(8,35), stream=True, allow_redirects=False) as r:
                        if r.status_code != 200:
                            if r.status_code == 429:
                                time.sleep(60)
                            raise IOError(f"HTTP {r.status_code}")
                        raw = r.raw.read(self.size+1, decode_content=True)
                    checksum = self.verify(raw)
                    self.local.parent.mkdir(exist_ok=True,parents=True)
                    part = self.local.with_suffix(".part")
                    part.write_bytes(raw)
                    part.replace(self.local)
                    return checksum
                except (requests.RequestException, IOError, ValueError) as err:
                    problem = str(err)
        raise IOError(self.path + " " + problem)


def records(lock=LOCK):
    with lock.open(newline="") as f:
        values = [Recording(row["source"],row["path"],int(row["bytes"]),row["oid"],row["sha256"])
                  for row in csv.DictReader(f)]
    if len({item.local for item in values}) != 502 or len(values)!=502 or any(not x.sha256 for x in values):
        raise ValueError("missing, duplicate or unpinned record")
    return values


def client():
    session=requests.Session()
    session.trust_env=False
    session.headers.update({"Accept-Encoding": "identity", "User-Agent": "OfflineActuationResearch/1.0"})
    return session


def run(fetch=False,source=None):
    subset = [r for r in records() if source is None or r.source==source]
    with client() as session:
        for file in subset:
            file.acquire(session if fetch else None)
    print("Verified",len(subset),"records,",sum(x.size for x in subset),"bytes")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--fetch",action="store_true")
    p.add_argument("--source",choices=SITES)
    args=p.parse_args()
    run(args.fetch,args.source)
