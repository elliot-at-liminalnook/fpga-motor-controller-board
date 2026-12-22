"""Digitize manufacturer test points on two inverters without distributing the PDFs."""
from collections import Counter
import argparse
import csv
import re
import subprocess as sp
import tempfile
from pathlib import Path
from xml.etree import ElementTree
import numpy as np

from . import sources,coast_compare as cc
from .records import EVIDENCE,OUT,ROOT,check,receipt

INPUTS=[__file__,sources.__file__,cc.__file__,'docs/rev-e/SURFACE-TEST.md',
        'reve/reference/surface.tsv',EVIDENCE/'surface-sources.json']
FILES=[('epc91124',8,8,'steady',26.),('epc91202',9,9,'steady',24.),
       ('epc91124',10,11,'repeat',26.),('epc91202',10,10,'ten',26.)]
# Left, right, top, bottom in page points. Values from the axes and grid
# ticks, not fitted to any reported performance.
RECTANGLES={
    ('epc91124',8):(337.62,571.396,537.81,669.392,0.,40.,0.,80.),
    ('epc91202',9):(337.406,570.612,397.14,528.332,0.,45.,0.,70.),
    ('epc91124',10):(186.188,450.134,74.49,222.758,10.,35.,10.,75.),
    ('epc91202',10):(60.787,293.968,77.92,208.679,40.,75.,0.,35.)}


def paths(pdf,page):
    OUT.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=OUT) as tmp:
        file=Path(tmp)/'axes.svg'
        sp.run(['pdftocairo','-svg','-f',str(page),'-l',str(page),pdf,file],check=True)
        root=ElementTree.parse(file).getroot()
    check(root.get('viewBox')=='0 0 612 792','letter page expected')
    return [x.attrib for x in root.iter('{http://www.w3.org/2000/svg}path')]


def markers(items):
    for a in items:
        fill=a.get('fill','')
        if not fill.startswith('rgb('):continue
        r,g,b=[float(v.strip('%'))for v in fill[4:-1].split(', ')]
        if max(r,g,b)-min(r,g,b)<20.:continue
        form=a['d'].split(' Z')[0]
        if form.count('C')==4:
            shape='circle'
        elif form.count('L')==2:shape='triangle'
        else:continue
        raw=np.array([float(v) for v in form.split() if v not in ('M','C','L')]).reshape(-1,2)
        matrix=a.get('transform','matrix(1, 0, 0, 1, 0, 0)')
        dx,_,_,dy,ox,oy=[float(x) for x in matrix[7:-1].split(', ')]
        pts=raw*[dx,dy]+[ox,oy]
        if not np.all((np.ptp(pts,axis=0)>1.) & (np.ptp(pts,axis=0)<5.)):continue
        xy=(pts.max(axis=0)+pts.min(axis=0))*.5
        yield shape,float(xy[0]),float(xy[1]),(100,20,50)[int(np.argmax([r,g,b]))]


def graph(board,page,fig,test,ambient):
    L,R,U,D,x0,x1,y0,y1=RECTANGLES[board,page]
    data=[]
    for shape,x,y,f in markers(paths(sources.CACHED/(board+'.pdf'),page)):
        if not L<x<R or not U<y<D:continue
        if test=='ten' and y<107. and x<150.:continue  # top left legend
        if test=='steady' and x<(376. if board=='epc91124' else 359.):continue
        percent=test=='repeat'
        value=round(x0+(x1-x0)*(x-L)/(R-L),2)
        rise=round(y0+(y1-y0)*(D-y)/(D-U),2)
        if percent:
            sink=int(f==50)
            f=100
        elif board=='epc91124':
            # Four solid points followed by four dashed for each color.
            sink=int(sum(q['kHz']==f for q in data)>=4)
        elif test=='steady':sink=int(shape=='triangle')
        else:sink=int(shape=='circle')
        data.append(dict(board=board,figure=fig,page=page,experiment=test,ambient_C=ambient,
               sink=sink,kHz=f,x_pt=round(x,2),y_pt=round(y,2),unit='duty_pct' if percent else 'A_rms',
               abscissa=value,rise_K=rise))
    return sorted(data,key=lambda x:(x['sink'],x['kHz'],x['abscissa']))


def samples():
    for block in FILES:
        yield from graph(*block)


def run(record=False):
    sources.verify('surface',local=True)
    data=list(samples())
    tally=Counter((q['board'],q['experiment'],q['sink'],q['kHz']) for q in data)
    check(len(tally)==20 and len(data)==78,'coverage')
    for (_,category,_,_),k in tally.items():check(k in (4,5) if category=='steady' else k==3,'series')
    for _,g in cc.group(data,['board','experiment','sink','kHz']):
        check(min(np.diff([q['abscissa']for q in g]))>3. and min(np.diff([q['rise_K']for q in g]))>0.,
              'marker order')
    files=cc.write('benchmarks',[('case',data,False)],record)
    receipt('benchmarks',INPUTS,dict(markers=len(data),
         renderer=sp.run(['pdftocairo','-v'],capture_output=True,text=True,check=True).stderr.splitlines()[0]),
         record,files)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
