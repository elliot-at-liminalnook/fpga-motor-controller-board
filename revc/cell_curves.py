"""Recover selected numerical points from the maker's discharge plots without tracing past their ends."""
import argparse
from dataclasses import asdict, dataclass
import math
from pathlib import Path
import subprocess as sp
from tempfile import TemporaryDirectory

from PIL import Image
import numpy as np

from .held import HERE, ROOT, EVIDENCE, canonical, data_hash, digest, need
from .baseline import tab, save


@dataclass(frozen=True)
class Graph:
    pdf: str
    url: str
    sha256: str
    version: str
    x_zero: float
    px_per_Ah: float
    top_V: float
    y_ref: float
    px_per_V: float
    index: int
    size: tuple
    amps: tuple
    last_Ah: tuple
    palette: tuple
    roi: tuple
    color_limit: float
    capacity_Ah: float
    max_g: int
    dc_mohm_half: float
    discharge_A_at_cutoff: float


HOST = 'https://www.molicel.com/wp-content/uploads/'
SOURCES = {
    'P45B': Graph('moli45', HOST+'INR21700P45B_1.4_Product-Data-Sheet-of-INR-21700-P45B-80109.pdf',
        '54832eb1684991f097578f02dd9ecfc3ba49cbc8bea40beacd7103092b717e69', '1.4',
        57.85, 90.45, 4.5, 41.93, 136.4, 3, (556,362),
        (4.5,10,20,30,45), (4.25,)*5,
        ((176,40,41),(83,33,77),(69,165,201),(196,46,191),(91,64,38)),
        (75,310,431,209), 70., 4.5,70,15.,45.),
    'P50B': Graph('moli50', HOST+'Product-Data-Sheet-of-INR-21700-P50B-80122.pdf',
        '867a4873b71a7c5b758be83f8371daf5ca5cb624675ac85b405dc227504df20c', '1.1',
        75.,99.9,4.2,23.52,153.52,1,(665,372),
        (5,10,20,30,50,60), (4.4,4.4,4.4,4.4,2.5,2.0),
        ((20,20,215),(20,127,122),(156,153,40),(133,133,133),(18,105,157),(240,141,26)),
        (27,282,523,180), 62.,5.,71,12.8,60.)
}


def data(spec):
    source=ROOT/'docs/datasheets/revc'/(spec.pdf+'.pdf')
    need(source.is_file() and digest(source)==spec.sha256,'Missing or changed official sheet '+spec.url)
    with TemporaryDirectory() as folder:
        base=Path(folder)/'plot'
        sp.run(['pdfimages','-f','1','-l','1','-png',str(source),str(base)],check=True,
               capture_output=True,timeout=15)
        with Image.open(f'{base}-{spec.index:03d}.png') as img:
            need(img.size==spec.size, 'Changed graph dimensions')
            return np.array(img.convert('RGB')).astype(float)


def trace(d, spec, q, j):
    x = round(spec.x_zero + spec.px_per_Ah*q)
    y = np.arange(d.shape[0])
    start,end,left,bottom=spec.roi
    ok=(y>=start)&(y<=end)&((x<left)|(y>bottom))
    # Never accept a pixel from the legend. The median tolerates vertical grid
    # lines and JPEG artifacts. Demand agreement among at least four columns.
    delta=np.linalg.norm(d[:,x-3:x+4,:]-spec.palette[j], axis=2)
    delta[~ok,:]=np.inf
    ys=delta.argmin(axis=0)[delta.min(axis=0)<spec.color_limit]
    need(len(ys)>=4, 'Insufficient pixels for '+spec.pdf)
    center=float(np.median(ys))
    need(np.sum(abs(ys-center)<5)>=4,'Disputed stroke location')
    v=spec.top_V-(center-spec.y_ref)/spec.px_per_V
    need(2.5<=v<=4.2 and math.isfinite(v), 'Discharge outside plot range')
    return center, round(v,2)


def digitize(spec, name):
    pixels=data(spec)
    levels=[.1]+[j*.25 for j in range(1,18)]
    if max(spec.last_Ah)>4.25:
        levels.append(max(spec.last_Ah))
    rows=[]
    for q in levels:
        before=4.21
        for j,(amp,limit) in enumerate(zip(spec.amps,spec.last_Ah,strict=True)):
            if q>limit:
                continue
            center,v=trace(pixels,spec,q,j)
            need(v<=before,'Crossed traces')
            before=v
            rows.append(dict(cell=name,discharged_Ah=q,amps=amp,row_px=center,estimated_V=v))
    # Compare independently transcribed values at printed grid lines.
    anchors={
        'P45B':[(1.,10,3.83),(2.,20,3.53),(3.,30,3.25),(4.,45,2.82)],
        'P50B':[(1.,60,3.35),(2.,50,3.30),(3.,20,3.33),(4.,10,3.08)]
    }
    for q,i,v in anchors[name]:
        observed,=[r['estimated_V'] for r in rows if r['discharged_Ah']==q and r['amps']==i]
        need(abs(observed-v)<=.020001, f'Check {name} at {q} Ah and {i} A')
    return rows


def verify(record=False):
    rows=[r for k,spec in SOURCES.items() for r in digitize(spec,k)]
    output=tab(rows)
    info=dict(script=digest(HERE/'cell_curves.py'),sources={k:asdict(v) for k,v in SOURCES.items()},
              plot='page 1, Discharge Rate Characteristics',samples=len(rows),
              digest=data_hash(output.encode()),reference_read_V=.02)
    save(EVIDENCE/'cell-curves.csv',output,record)
    save(EVIDENCE/'cell-curves.json',canonical(info),record)
    print(len(rows),'plot points and eight independent visual checks. Characteristic curves only.')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--record',action='store_true')
    verify(p.parse_args().record)
