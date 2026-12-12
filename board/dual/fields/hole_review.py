"""Compare Rev A hole counts with exported solder-mask and paste artwork.

A cost sensitivity only. Never change hole-treatment.csv with these results.
"""
import argparse
import csv
import hashlib
import json
import re
from pathlib import Path

import numpy as np


def artwork(text,kind,side,expected):
    for tag in ['%FSLAX46Y46*%','%MOMM*%',f'%TF.FileFunction,{kind},{side}*%',
                '%TF.FilePolarity,'+('Positive' if kind=='Paste' else 'Negative')+'*%']:
        assert tag in text
    assert not re.search('G36|G37|%LP[C]|%SR|%L[MRS]|D01|D02',text)
    ap={}
    pads=[]
    name=None
    for line in text.splitlines():
        if line.startswith('%ADD'):
            code,shape,values=re.fullmatch(r'%ADD(\d+)(\w+),([^*]+)\*%',line).groups()
            vals=list(map(float,values.split('X')))
            if shape=='C':
                d,=vals
                box=(0.,0.,d/2)
            elif shape=='R':
                w,h=vals
                box=(w/2,h/2,0.)
            else:
                assert shape=='RoundRect' and len(vals)==10 and vals[-1]==0
                offsets=np.array(vals[1:9]).reshape(4,2)
                x,y=abs(offsets[0])
                assert set(map(tuple,offsets))=={(i*x,j*y) for i in (-1,1) for j in (-1,1)}
                box=(x,y,vals[0])
            ap[code]=box
        elif line.startswith('D'):
            shape=ap[line[1:-1]]
        elif line.startswith('%TO.C,'):
            name=line[6:-2]
        elif line=='%TD*%':
            name=None
        elif line.startswith('X'):
            x,y=re.fullmatch(r'X(-?\d+)Y(-?\d+)D03\*',line).groups()
            assert name,line
            pads.append((name,int(x)*1e-6,-int(y)*1e-6,*shape))
    assert len(pads)==text.count('D03*')==expected
    return pads


def gaps(holes,pads):
    # Signed Euclidean distance to the rectangular core minus the
    # rounding radius and the hole radius. Negative means overlap.
    x,y,dx,dy,r=np.array([p[1:] for p in pads]).T
    for offset in range(0,len(holes),32):
        a,b,h=np.array(holes[offset:offset+32]).T[:,:,None]
        u,v=abs(x-a)-dx,abs(y-b)-dy
        dist=np.hypot(u.clip(0),v.clip(0))+np.minimum(np.maximum(u,v),0)-r-h
        for row in dist:
            k=row.argmin()
            yield (pads[k][0],round(float(row[k]),6))


def verify():
    # Rectangle core 6 by 8, rounded by 2. 3-4-5 triangle outside corner.
    hits=list(gaps([(6,8,1),(0,0,1),(6,4,1)],[('A',0,0,3,4,2)]))
    assert hits==[('A',2.),('A',-6.),('A',0.)]
    assert list(gaps([(3,4,2)],[('B',0,0,0,0,1)]))==[('B',2.)]


def study(cam):
    hashes={line[66:]:line[:64] for line in (cam/'SHA256SUMS').read_text().splitlines()}
    def file(name):
        p=cam/'fabrication'/name
        assert hashlib.sha256(p.read_bytes()).hexdigest()==hashes['fabrication/'+name]
        return p.read_text()
    report=json.loads((cam/'audit.json').read_text())
    rows=list(csv.DictReader(file('hole-treatment.csv').splitlines()))
    def holes(treatment):
        return [(float(r['X_mm_right']),float(r['Y_mm_down']),float(r['drill_mm'])/2)
                for r in rows if r['treatment']==treatment]
    fill=holes('PTH fill and cap')
    leave=holes('PTH leave open')
    assert (len(fill),len(leave),len(holes('NPTH')))==(3498,68,10)
    assert len(set(fill))==len(fill)
    results={}
    by_layer={}
    for layer,kind,side,n in [('F_Mask','Soldermask','Top',1824),('B_Mask','Soldermask','Bot',68),
                              ('F_Paste','Paste','Top',2663)]:
        pads=artwork(file(f'dual-{layer}.gbr'),kind,side,n)
        # All connector and terminal holes must have an opening on both sides.
        if kind=='Soldermask':
            assert max(d for _,d in gaps(leave,pads))<0
        hits=list(gaps(fill,pads))
        by_layer[layer]=[d for _,d in hits]
        results[layer]=dict(flashes=n,overlap=sum(d<0 for _,d in hits),
                            nearest_mm=min(by_layer[layer]),
                            components=sorted({p for p,d in hits if d<0}))
    min_gap=np.min(list(by_layer.values()),axis=0)
    tests=[]
    for margin in [0,.05,.10,.15,.20,.25,.30,.50]:
        keep=[x[2] for x,d in zip(fill,min_gap) if d<=margin or x[2]==.1]
        tests.append(dict(clearance_mm=margin,holes=len(keep),drill_020=keep.count(.1),
                          drill_030=keep.count(.15),outside=len(fill)-len(keep)))
    return dict(sha256=report['source_sha256']['dual.kicad_pcb'],as_drawn=len(fill),
                warning='Cost sensitivity only. Keep all specified fills and caps.',
                layers=results,combined=tests)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('manufacturing',type=Path)
    cli.add_argument('out',type=Path)
    args=cli.parse_args()
    verify()
    doc=study(args.manufacturing)
    args.out.write_text(json.dumps(doc,indent=2)+'\n')
    for k,v in doc['layers'].items():
        print(k,v['overlap'],v['nearest_mm'],len(v['components']))
    for test in doc['combined']:
        print(test)
