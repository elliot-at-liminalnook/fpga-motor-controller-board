"""Reads licence notes out of the actual board and code files, because a file can carry other terms than its repository.
SPDX-License-Identifier: MIT     bin/light python3 -I openstack/path/licences.py  -> licences.json   (from independent/commercial)
Reads bytes only. Runs nothing it finds. A missing note is not proof of permission."""
import json, re
from pathlib import Path
HERE = Path(__file__).resolve().parent; TOP = HERE.parents[1]; RAW = TOP / "data/raw"
MARK = {"CC BY-SA": rb"Creative Commons (Attribution[- ])?Share-?Alike|CC[- ]BY[- ]SA", "CC BY-ND": rb"CC[- ]BY[- ]ND|NoDerivatives", "CC BY-NC": rb"CC[- ]BY[- ]NC|Non-?Commercial",
        "all rights reserved": rb"All rights reserved", "Apache-2.0 note": rb"Apache (License|2\.0)", "design exception": rb"Design Exception 1\.0", "SnapEDA part": rb"SnapEDA|SnapMagic", "GPL": rb"GNU General Public", "MPL": rb"Mozilla Public"}
KIND = {".kicad_sch", ".kicad_pcb", ".sch", ".brd", ".lbr", ".kicad_mod", ".kicad_sym", ".lib", ".step", ".stp", ".dcm"}


def marks(b): return [k for k, r in MARK.items() if re.search(r, b, re.I)]


def scan(root):
    out = {}
    for p in sorted(root.rglob("*")):
        if p.is_file() and not p.is_symlink() and p.suffix.lower() in KIND and ".git" not in p.parts:
            m = marks(p.read_bytes())
            if m: out[str(p.relative_to(root))] = m
    return out


def main():
    roots = {"moteus hw": TOP / "vendor/moteus/hw"}
    roots |= {d.name: d for d in sorted((RAW / "buildopen/repos").glob("*")) if d.is_dir() and "moteus" not in d.name.lower()}
    r = {n: scan(d) for n, d in roots.items() if d.is_dir()}
    (HERE / "licences.json").write_text(json.dumps(dict(label="read from the files", command="bin/light python3 -I openstack/path/licences.py", files=r), indent=1) + "\n")
    for n, x in r.items(): print(n, {k: sum(k in v for v in x.values()) for k in MARK if any(k in v for v in x.values())})


if __name__ == "__main__": main()
