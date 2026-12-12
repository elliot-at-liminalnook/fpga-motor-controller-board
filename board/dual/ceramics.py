"""Nominal ceramic capacitor selection. DC bias is evaluated separately."""
import csv
import hashlib
from pathlib import Path
import re
import subprocess

HERE = Path(__file__).resolve().parent
MURATA = "GRM21BZ71E106KE15L"
MURATA_TABLE = "https://www.murata.com/-/media/webrenewal/tool/library/common-pdf/dynamic-model/component-list-d-mlcc-2608.ashx?cvid=20260827010000000000&la=en#page=38"
YAGEO = "https://yageogroup.com/component-documentation/download/specsheet/"


def decode(mpn):
    """Return package, nominal pF, dielectric, volts and tolerance in percent."""
    if mpn == MURATA:
        return "0805", 10e6, "X7R", 25, 10
    m = re.fullmatch(r"CC(0603|0805|1210)([CJK])[RK](X7R|NPO)([06789])B[BN](\d[\dR]\d)", mpn)
    if not m:
        raise ValueError(mpn)
    size, tol, kind, voltage, code = m.groups()
    pf = float(code.replace("R", ".")) if "R" in code else int(code[:2])*10**int(code[2])
    v = {"0":100, "6":10, "7":16, "8":25, "9":50}[voltage]
    return size, pf, "C0G" if kind=="NPO" else kind, v, {"C":25/pf, "J":5, "K":10}[tol]


def catalogue():
    parts = {}
    with (HERE/"ceramics.csv").open() as f:
        for row in csv.DictReader(f):
            mpn = row["mpn"]
            maker = "murata-electronics" if mpn==MURATA else "yageo"
            assert f"/{maker}/{mpn}/" in row["source"] and mpn not in parts
            ladder = sorted((int(n),float(p)) for n,p in row.items() if n.isdigit() and p)
            assert ladder[0][0]==1 and all(0<b[1]<=a[1] for a,b in zip(ladder,ladder[1:]))
            parts[mpn] = dict(kind="snippet",ladder=ladder,source=row["source"],date="2026-12-12",
                              stock=f"{row['listed_quantity']} indexed {row['age_at_review']}, confirm")
    return parts


PARTS = catalogue()


def select(value, footprint):
    m = re.fullmatch(r"([\d.]+)([pnu]) (\d+)V (X7R|C0G)",value)
    if not m:
        raise ValueError(value)
    pf = round(float(m[1])*{"p":1,"n":1e3,"u":1e6}[m[2]],4)
    matches = []
    for mpn in PARTS:
        size, nominal, kind, volt, tol = decode(mpn)
        if (size==footprint.split("_")[1] and nominal==pf and kind==m[4]
                and volt>=int(m[3]) and tol <= (5 if kind=="C0G" else 10)):
            matches.append((volt,mpn))
    if not matches:
        raise ValueError((value,footprint,matches))
    return min(matches)[1]


def check_sheets(directory):
    for mpn in PARTS:
        if mpn==MURATA:
            print(mpn, "check Murata table manually", MURATA_TABLE)
            continue
        size, nominal, kind, volts, tol = decode(mpn)
        path = directory/(mpn+".pdf")
        raw = subprocess.check_output(["pdftotext","-layout",str(path),"-"]).decode()
        text = " ".join(raw.replace("\u200b","").split())
        assert mpn in text and f"Case Code (EIA / mm) {size} /" in text,mpn
        assert f"Temp. Coefficient {kind}" in text and f"Voltage DC {volts} VDC" in text,mpn
        tolerance = "+/-0.25 pF" if mpn[6]=="C" else f"{tol:g}%"
        assert "Tolerance "+tolerance in text,mpn
        m = re.search(r"Capacitance ([\d,.]+) ([pnu])F",text)
        assert m and abs(float(m[1].replace(",",""))*{"p":1,"n":1e3,"u":1e6}[m[2]]-nominal)<1e-5,mpn
        print(mpn,hashlib.sha256(path.read_bytes()).hexdigest()[:16])


if __name__=="__main__":
    check_sheets(HERE.parents[1]/"docs/datasheets")
