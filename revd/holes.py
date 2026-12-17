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
    ("6491fc27-d5b3-441d-a12b-028536135691", 6465661, "1476f3e585285b09b876881d47518b9580ee928d42158b2eff19cbbf76343812"),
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
