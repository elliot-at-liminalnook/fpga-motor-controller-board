"""Read the reviewed candidate list. Validate against exact Yageo sheets on request."""
import csv
import hashlib
from pathlib import Path
import re
import subprocess

HERE=Path(__file__).resolve().parent
SOURCE='https://yageogroup.com/component-documentation/download/specsheet/'


def decode(mpn):
    match=re.fullmatch(r'(RT0603BRD07|RC0603FR-07)(\d+)([RKM])(\d*)L',mpn)
    if not match:
        raise ValueError(mpn)
    prefix,a,unit,b=match.groups()
    return round(float(a+'.'+b)*{'R':1,'K':1000,'M':1000000}[unit],5),(.1 if prefix.startswith('RT') else 1.)


def catalogue():
    out={}
    with (HERE/'resistors.csv').open() as f:
        for row in csv.DictReader(f):
            mpn=row['mpn']
            key=decode(mpn)
            assert key not in out and '/yageo/'+mpn+'/' in row['source'],mpn
            ladder=sorted((int(n),float(p)) for n,p in row.items() if n.isdigit() and p)
            assert ladder[0][0]==1 and all(0<b[1]<=a[1] for a,b in zip(ladder,ladder[1:])),mpn
            entry=dict(kind='snippet',ladder=ladder,source=row['source'],date='2026-12-12',
                       stock=f"{row['listed_quantity']} indexed {row['age_at_review']}, confirm")
            out[key]=(mpn,entry)
    return out


PARTS=catalogue()


def check_sheets(directory):
    for (res,tol),(mpn,_) in PARTS.items():
        path=directory/(mpn+'.pdf')
        text=subprocess.check_output(['pdftotext','-layout',str(path),'-']).decode().replace('\u200b','')
        text=' '.join(text.split())
        assert mpn in text and '0603 / 1608' in text
        assert f'Resistance Tolerance {tol:g}%' in text,mpn
        assert 'Power 0.1 W (70C)' in text and 'Voltage DC 75 V' in text,mpn
        m=re.search(r'Resistance ([\d.]+) ([kM]?)Ohm',text)
        assert m and abs(float(m[1])*{'':1,'k':1000,'M':1e6}[m[2]]-res)<1e-6,mpn
        print(mpn,hashlib.sha256(path.read_bytes()).hexdigest()[:16])


if __name__=='__main__':
    check_sheets(HERE.parents[1]/'docs/datasheets')
