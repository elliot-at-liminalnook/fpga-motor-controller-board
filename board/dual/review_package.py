#!/usr/bin/env python3
"""Build or verify a HOLD-only archive. Never upload, sign off, or flash it."""
import argparse
import csv
import gzip
import hashlib
import json
import re
from pathlib import Path
import shutil
import subprocess
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[2]
NOTICE = "ENGINEERING REVIEW ONLY. NOT RELEASED FOR FABRICATION OR ASSEMBLY."


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inventory(root):
    items = {}
    for f in sorted(root.rglob("*")):
        require(not f.is_symlink(), f"unexpected link {f}")
        if f.is_dir():
            continue
        path = f.relative_to(root).as_posix()
        require(f.is_file() and not any(c in path for c in "\n\r\\"), path)
        require(f.name not in (".DS_Store",) and "__pycache__" not in f.parts, path)
        if path!="SHA256SUMS":
            items[path] = sha(f)
    require(len(set(p.casefold() for p in items))==len(items),"case collision")
    return "".join(f"{digest}  {name}\n" for name,digest in items.items())


def validate(root, complete=True):
    if complete:
        require(inventory(root)==(root/"SHA256SUMS").read_text(),"archive contents changed")
    cam = root/"manufacturing"
    require(inventory(cam)==(cam/"SHA256SUMS").read_text(),"CAM manifest mismatch")
    for folder in (root,cam,cam/"fabrication",cam/"assembly"):
        require(NOTICE in (folder/"HOLD.txt").read_text(),str(folder))
    design = root/"source/board/dual"
    report = json.loads((cam/"audit.json").read_text())
    for file,digest in report["source_sha256"].items():
        require(digest==sha(design/"kicad"/file),file)
    drc = json.loads((cam/"drc.json").read_text())
    for key in ("unconnected_items","violations","schematic_parity"):
        require(drc[key]==[],f"DRC {key}")
    erc = json.loads((cam/"erc.json").read_text())
    warnings = [v for sheet in erc["sheets"] for v in sheet["violations"]]
    require(len(warnings)==len(report["erc_warning_pairs"])==6 and
            all(v["severity"]=="warning" for v in warnings),"ERC warning scope")
    board_hash = report["source_sha256"]["dual.kicad_pcb"]
    require(sha(design/"kicad/dual.kicad_pcb")==board_hash,"PCB")
    for file in ("CAM.md","MANUFACTURING.md","TEST-POINTS.md"):
        require(sha(design/file)==sha(cam/file),file)
    for file in ("BRINGUP.md","BOM.md","BATTERY.md","BRAKING.md","COOLING.md",
                 "HARNESS.md","TRIP.md","REV-A-PLAN.md","fields/README.md"):
        require((design/file).stat().st_size>0,file)
    with (cam/"assembly/positions.csv").open() as f:
        places = list(csv.DictReader(f))
    require(report["placed"]==len({r["Ref"] for r in places})==len(places),"placement count")
    geom = root/"studies/geometry/R"
    with gzip.open(geom/"filled.json.gz") as f:
        require(json.load(f)["sha256"]==board_hash,"geometry digest")
    require(board_hash in (root/"Board.html").read_text(),"viewer digest")
    # Reject mixed geometry even if someone recomputes the outer manifest.
    # Legacy current mesh files are tied to the revision via filled.json.gz
    # and the archive manifest. Later tables have their own digest column.
    for path in geom.rglob("*.csv"):
        with path.open() as f:
            rows=csv.DictReader(f)
            require(bool(rows.fieldnames),str(path))
            if "sha256" in rows.fieldnames:
                require({row["sha256"] for row in rows}=={board_hash},f"stale {path}")
    for name in ("loops.csv","whole-plane.csv","eddy-board.csv"):
        with (geom/name).open() as f:
            require({r['sha256'] for r in csv.DictReader(f)}=={board_hash},name)
    for file in ("results.csv","maps/phase.png","switching/commutation.csv",
                 "switching/brake-edge.csv","switching/commutation.png"):
        require((geom/file).stat().st_size>0,file)
    for file in ("REVIEW.md","REVISION.txt","evidence/INDEX.md"):
        require((root/file).stat().st_size>0,file)
    for file in ("REVIEW.md","evidence/INDEX.md"):
        doc=root/file
        for url in re.findall(r"\]\(([^)]+)\)",doc.read_text()):
            if url.startswith(("https://","#")):
                continue
            path=(doc.parent/url.split("#")[0]).resolve()
            require(path.is_relative_to(root.resolve()) and path.exists(),f"broken {file} link {url}")
    print("Integrity verified",board_hash,report["placed"],"placements")
    print(NOTICE)


def build(stage, output):
    require(output.suffix==".zip" and not output.exists(),"choose a new .zip")
    require(not stage.is_symlink(),"use a standalone staging directory")
    inventory(stage)
    allowed = {"manufacturing","studies","evidence","Board.html","REVIEW.md"}
    require({f.name for f in stage.iterdir()}==allowed,"unexpected or missing review items")
    rev = subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()
    with tempfile.TemporaryDirectory() as d:
        base = Path(d)/"RevA-HOLD"
        shutil.copytree(stage,base)
        source = base/"source"
        source.mkdir()
        # Only committed project files. Excludes untracked locks, local
        # configuration, downloaded data sheets and compiler scratch.
        archive = Path(d)/"design.tar"
        subprocess.run(["git","archive","--output",str(archive),rev],cwd=ROOT,check=True)
        subprocess.run(["tar","xf",str(archive),"-C",str(source)],check=True)
        design = source/"board/dual"
        with tempfile.TemporaryDirectory() as scratch:
            work = Path(scratch)
            # Check a fresh BOM and reconstruct the complete viewer, including
            # its BOM references. Do not leave generated files in source/.
            (design/"out").mkdir(exist_ok=True)
            for cmd in (["bom.py"],["viewer.py",str(base/"manufacturing"),
                         str(base/"studies/geometry/R/filled.json.gz"),str(work/"viewer.html")]):
                subprocess.run(["python3","-B",str(design/cmd[0]),*cmd[1:]],
                               cwd=source,stdout=subprocess.DEVNULL,check=True)
            require(sha(design/"out/bom.csv")==sha(base/"manufacturing/assembly/bom.csv"),"stale assembly list")
            require(sha(base/"Board.html")==sha(work/"viewer.html"),"stale viewer")
            (design/"out/bom.csv").unlink()
        (base/"HOLD.txt").write_text(NOTICE+"\nRead REVIEW.md before using any file. Owner review required.\n")
        (base/"REVISION.txt").write_text(f"Committed source {rev}\n"+NOTICE+"\n")
        (base/"SHA256SUMS").write_text(inventory(base))
        validate(base)
        tmp = Path(d)/"review.zip"
        with zipfile.ZipFile(tmp,"x",zipfile.ZIP_DEFLATED,compresslevel=5) as z:
            for f in sorted(base.rglob("*")):
                if f.is_file():
                    z.write(f,f.relative_to(base.parent))
        with zipfile.ZipFile(tmp) as z:
            require(z.testzip() is None,"ZIP CRC")
            for f in base.rglob("*"):
                if f.is_file():
                    require(z.read(f.relative_to(base.parent).as_posix())==f.read_bytes(),str(f))
        with output.open("xb") as dst, tmp.open("rb") as src:
            shutil.copyfileobj(src,dst)
        require(sha(output)==sha(tmp),"copy mismatch")
    print(sha(output),output)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory",type=Path,help="staging directory, or extracted RevA-HOLD for verification")
    parser.add_argument("--build",type=Path,metavar="OUTPUT.zip")
    args=parser.parse_args()
    if args.build:
        build(args.directory.resolve(),args.build)
    else:
        validate(args.directory.resolve())
