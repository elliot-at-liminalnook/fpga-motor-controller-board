"""Rebuild the structured extract from Popescu's CC BY 4.0 hole measurements."""
from __future__ import annotations
import argparse
import hashlib
import io
from pathlib import Path
import urllib.parse
from xml.etree import ElementTree as ET
import zipfile

ROOT = Path(__file__).parent
API = "https://data.mendeley.com/public-api/datasets/4h6ttzh9bf/files/"
HOST = "prod-dcd-datasets-public-files-eu-west-1.s3.eu-west-1.amazonaws.com"
FILES = (
    ("a173433a-9aae-4a7c-a69c-67ec9e478673", 25344668, "985108f284a12e3b7fb07c91491afbe597e5385c1551e2199f950619ce8f3ded"),
)


def source(index, download=False):
    fid, length, expected = FILES[index]
    target = ROOT/"out"/f"hole{index}.xlsx"
    if download and not target.exists():
        import requests
        ticket = requests.get(API + fid + "/file_downloaded", timeout=20)
        ticket.raise_for_status()
        url = ticket.json()["url"]
        u = urllib.parse.urlsplit(url)
        if (u.scheme, u.netloc) != ("https", HOST):
            raise ValueError("unexpected download origin")
        buf = bytearray()
        with requests.get(url, stream=True, timeout=90, allow_redirects=False) as res:
            if res.status_code != 200:
                raise ValueError("source returned "+str(res.status_code))
            for piece in res.iter_content(131072):
                buf.extend(piece)
                if len(buf)>length:
                    raise ValueError("source larger than archive manifest")
    else:
        buf = target.read_bytes()
    if len(buf)!=length or hashlib.sha256(buf).hexdigest()!=expected:
        raise ValueError("source hash or size mismatch")
    if download and not target.exists():
        target.parent.mkdir(exist_ok=True)
        target.write_bytes(buf)
    return zipfile.ZipFile(io.BytesIO(buf))


def xml(archive,path):
    # Use only named, bounded worksheet XML. Never evaluate formulae or open links.
    if archive.getinfo(path).file_size > 4_000_000:
        raise ValueError(path)
    return ET.fromstring(archive.read(path))


def sheet(archive,number):
    string_table = ["".join(t.itertext()) for t in xml(archive, "xl/sharedStrings.xml")]
    data = xml(archive,"xl/worksheets/sheet%d.xml"%number)
    cells = {}
    for c in data.findall(".//{*}c"):
        v = c.find("{*}v")
        if v is None or not v.text:
            continue
        cells[c.attrib["r"]]=string_table[int(v.text)] if c.get("t")=="s" else v.text
    return cells

# Nominal features from the 15 counterbores. The two sides alternate in
# the site table, with the same ordering used by each paired X/Y sheet.
NOMINAL = [10,6, 8,6, 10,8, 10,6, 10,8, 8,6, 10,6, 10,6, 10,8, 8,6, 8,6, 10,8, 8,6, 10,8, 10,6]
DATA = ROOT/"inputs"


def extract(archive):
    import numpy as np
    samples = ["part,position,nominal_mm,x_mm,y_mm"]
    for part in range(1,13):
        d = sheet(archive,part)
        ary = np.array([[float(d[f"{c}{r}"]) for c in "BCDE"] for r in range(5,20)]).reshape(30,2)
        for k,b in enumerate((10,8,6)):
            average = ary[np.array(NOMINAL)==b].mean(0)
            for j,a in enumerate(average):
                if abs(a-float(d[f'C{25+2*k+j}']))>1e-9:
                    raise ValueError((part,b,j,a))
        for j,(x,y) in enumerate(ary):
            samples.append(f'{part},{j+1},{NOMINAL[j]},{x:.3f},{y:.3f}')
    other = ["site,position,nominal_mm,mean_mm"]
    d = sheet(archive,14)
    for i,c in enumerate("EFGHI",1):
        for j,b in enumerate(NOMINAL):
            y=float(d[f"{c}{j+7}"])
            if abs(y-b)>=.6:
                raise ValueError((i,j,b,y))
            other.append(f'{i},{j+1},{b},{y:.4f}')
    return {"bores.csv":samples,"sites.csv":other}


def measurements():
    import numpy as np
    xy=np.loadtxt(DATA/"bores.csv",delimiter=",",skiprows=1)
    sites=np.loadtxt(DATA/"sites.csv",delimiter=",",skiprows=1)
    return (xy[:,3:]-xy[:,[2]]).reshape(12,30,2),(sites[:,3]-sites[:,2]).reshape(5,30)


if __name__=="__main__":
    from .study import check_or_save
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--fetch",action="store_true")
    cli.add_argument("--record",action="store_true")
    opt=cli.parse_args()
    with source(0,opt.fetch) as archive:
        for name,lines in extract(archive).items():
            check_or_save(DATA/name,"\n".join(lines)+"\n",opt.record)
