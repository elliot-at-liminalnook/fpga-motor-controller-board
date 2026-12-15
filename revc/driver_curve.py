"""Compare digitized driver current curves with separate switching-time tests."""
import argparse
from dataclasses import dataclass,asdict
import math
from pathlib import Path
import re
import subprocess as sp
import tempfile
from xml.etree import ElementTree as xml
import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq,least_squares
from . import spice
from .held import ROOT,HERE,WORK,EVIDENCE,need,digest,data_hash,canonical
from .baseline import rounded,tab,save

DIRECTORY=ROOT/'docs/datasheets/revc'
TI='bf61f8480388e65d8bd8865db921f56bcdf2f00d869ad9881e3940848b7e352a'
UPI='c67fcfe8cf88a6a3ebeeb8ec124d4bba1ed67e2dd727b1a70535d8bf1e0a80f7'
URL='https://www.ti.com/lit/ds/symlink/lmg1210.pdf'
EXAMPLE='https://www.upi-semi.com/wp-content/uploads/2022/01/uP1966E-DS-P0100.pdf'


@dataclass(frozen=True)
class PathIV:
    saturation:float
    voltage:float
    slope:float

    def __post_init__(self):
        need(0.<self.saturation<25. and 0.<self.voltage<10. and
             0.<=self.slope<5.,'Gate characteristic bounds')

    def current(self,x):
        return self.saturation*np.tanh(x/self.voltage)+self.slope*x

    def expression(self,x):
        return (f'({self.saturation:.12g}*tanh(({x})/{self.voltage:.12g})'
                f'+{self.slope:.12g}*({x}))')

    def duration(self,nf=1.,bias=5.):
        # dt = C dV / I(V), time in ns. Only the specified 10-90% region.
        return nf*quad(lambda v:1./self.current(v),bias*.1,bias*.9,epsabs=1.e-11)[0]

    def strength(self,factor):
        return PathIV(self.saturation*factor,self.voltage,self.slope*factor)


def locate():
    f=DIRECTORY/'lmg1210.pdf'
    need(digest(f)==TI and digest(DIRECTORY/'up1966e.pdf')==UPI,'Driver reference changed')
    WORK.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=WORK) as wd:
        output=Path(wd)/'driver.svg'
        sp.run(['pdftocairo','-f','8','-l','8','-svg',str(f),str(output)],check=True,timeout=20)
        tree=xml.parse(output)
    lines=[p for p in tree.iter() if p.tag.endswith('path') and p.get('stroke-width','').startswith('10.') and p.get('d')]
    data=[]
    for j,entry in enumerate(lines):
        if len(entry.get('d'))<5000:continue
        frame=lines[j-1]
        need(frame.get('transform')==entry.get('transform') and
             'Z' in frame.get('d') and frame.get('d')==lines[j+1].get('d'),'Plot axes')
        def xy(x):
            s=x.get('d')
            need(re.fullmatch(r'[.MLZ 0-9]+',s) is not None,'Unknown PDF path')
            return np.fromstring(re.sub('[LMZ]','',s),sep=' ').reshape(-1,2)
        pts,axes=xy(entry),xy(frame)
        need(len(pts)==250 and np.all(np.diff(pts[:,0])>0.),'Digitization')
        x,y=((pts-axes.min(axis=0))/np.ptp(axes,axis=0)).T
        need(min(x)>.0 and max(x)<1. and min(y)>0. and max(y)<1.,'Frame')
        data.append((x,y))
    need(len(data)==2 and data[0][1][0]>.90 and data[1][1][0]<.05,'Driver chart orientation')
    return [(5.*(1.-data[0][0]),1.75*data[0][1]),(5.*data[1][0],4.*data[1][1])]


def ti(v,current):
    y=least_squares(lambda x:PathIV(*x).current(v)-current,[1.8,1.,.07],
                    bounds=([.02,.02,0.],[10.,9.,3.]),xtol=1.e-12,ftol=1.e-12,gtol=1.e-12)
    need(y.success,'Curve fit')
    return PathIV(*y.x)


def upi(ohm,ns):
    # Half-amp voltage drop and timing into 3 nF are the only constraints.
    # Treat rise/fall time as 10-90%, an explicit interpretation.
    def curve(s):return PathIV(s,.5*ohm/math.atanh(.5/s),0.)
    return curve(brentq(lambda s:curve(s).duration(3.)-ns,.50001,6.))


def reference():
    return {'upi':(upi(.7,8.),upi(.4,4.)), 'ti':tuple(ti(v,i) for v,i in locate())}


def reuse(name):
    data=json_load()
    return tuple(PathIV(**x) for x in data['paths'][name])


def json_load():
    import json
    x=json.loads((EVIDENCE/'driver-curve.json').read_text())
    need(x['source']==digest(HERE/'driver_curve.py') and x['ti_pdf']==TI and x['upi_pdf']==UPI,
         'Recheck curve parameters')
    return x


def integrate(curve,rise,nf,xyce):
    # A single driver path operates between the rails. Use a capacitor
    # initialized at its opposite endpoint, independent of any FET model.
    drop='V(drive,test)'
    start,end=(0,5) if rise else (5,0)
    body=(f'Cload test 0 {nf:g}n\n'
          f'Vdrive drive 0 PWL(0 {start} 1n {start} 1.01n {end} 30n {end})\n'
          f'.nodeset V(test)={start}\n'
          f'Bpull drive test I={{ {curve.expression(drop)} }}')
    data,meta=spice.solve('driver into known capacitor',body,['V(test)'],30.e-9,10.e-12,xyce,
                          initial=False,method='gear',reltol=1.e-6)
    t,v=np.array(data).T
    y=v if rise else 5.-v
    need(np.min(np.diff(y))>=-1.e-6 and y[0]<.2 and y[-1]>4.8,'Driver charge')
    a,b=np.interp([.5,4.5],y,t)
    return float((b-a)*1.e9),meta

def verify(record=False,local=False):
    if not all((DIRECTORY/f).is_file() for f in ('lmg1210.pdf','up1966e.pdf')):
        need(not record and not local,'Missing original gate-driver documents')
        print('SKIP local driver curve reading')
        return
    rows=[]
    logs=[]
    fit=reference()
    paths={k:[asdict(c) for c in v] for k,v in fit.items()}
    evidence=locate()
    for driver,curves in fit.items():
        ti_device=driver=='ti'
        for k,curve in enumerate(curves):
            if ti_device:
                v,current=evidence[k]
                delta=curve.current(v)-current
                hold=ti(v[::2],current[::2])
                score=dict(points=len(v),rms_A=np.mean(delta**2)**.5,max_A=np.max(abs(delta)),
                           unseen_A=np.max(abs(hold.current(v[1::2])-current[1::2])),
                           typical_peak_A=(1.58,3.1)[k])
                nf=1.
                nominal=(3.5,2.3)[k]
            else:
                score=dict(points=2,rms_A='',max_A='',unseen_A='',typical_peak_A='')
                nominal=(8.,4.)[k]
                nf=3.
                need(abs(curve.current((.7,.4)[k]*.5)-.5)<1.e-9,'Resistance at 0.5 A')
            duration=curve.duration(nf)
            for solver in (False,True):
                result,log=integrate(curve,k==0,nf,solver)
                need(abs(result-duration)<.001 and not log['warnings'],'Gate charge integration')
                logs.append(log)
                rows.append(rounded(dict(driver=driver,direction=('source','sink')[k],
                         fit='static plot' if ti_device else 'time and resistance',nF=nf,
                         typical_ns=nominal,model_ns=duration,typical_minus_fit_ns=nominal-duration,
                         solver=log['solver'],integrated_ns=result,
                         calc_difference_ps=(result-duration)*1000.,peak_A=curve.current(5.),
                         time_factor=duration/nominal,**score)))
                if ti_device:need(score['unseen_A']<.2 and score['rms_A']<.05,'Driver shape')
    log=dict(source=digest(HERE/'driver_curve.py'),paths=paths,ngxyce=spice.validate()[0],
             harness=digest(HERE/'spice.py'),ti_pdf=TI,upi_pdf=UPI,
             citations=[['Texas Instruments',URL,'SNOSD12D pp. 5–9'],
                        ['uPI Semiconductor',EXAMPLE,'DS-P0100 pp. 8–9']],
             values=data_hash(tab(rows).encode()),simulations=logs)
    print(tab(rows))
    save(EVIDENCE/'driver-curve.csv',tab(rows),record)
    save(EVIDENCE/'driver-curve.json',canonical(log),record)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true')
    parser.add_argument('--local',action='store_true')
    a=parser.parse_args()
    verify(a.record,a.local)
