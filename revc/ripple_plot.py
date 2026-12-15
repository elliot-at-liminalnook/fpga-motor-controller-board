"""Estimate inductor-current ripple from EPC90156 Figures 12 to 14."""
import argparse
from pathlib import Path
import subprocess as sp
import tempfile
import numpy as np
from scipy.optimize import least_squares
from . import edge_reference as ref,edge_fit as fit
from .held import HERE,WORK,EVIDENCE,need,digest,data_hash,canonical
from .baseline import tab,save,rounded

WAVEFORMS={4:0,6:10,12:30}


def triangle(t,period,start,fraction):
    phase=np.mod((t-start)/period,1.)
    return np.minimum(phase/fraction,(1.-phase)/(1.-fraction))


def extract(image,threshold=35,trim=0):
    # At 10 A/division each overview has 100 A full scale vertically.
    # The magenta trace is distinct from the blue switching node.
    pixels=np.asarray(image,dtype=float)
    h,w,_=pixels.shape
    need(410<h<650 and 660<w<1030,'Unknown overview')
    dark=np.minimum(pixels[:,:,0],pixels[:,:,2])-pixels[:,:,1]
    weight=np.maximum(dark-threshold,0.)**2
    y=(weight*np.arange(h)[:,None]).sum(axis=0)/np.maximum(weight.sum(axis=0),1.)
    middle=np.arange(w)
    keep=(middle>max(24,.055*w))&(middle<.955*w)&(weight.sum(axis=0)>400.)
    need(np.sum(keep)>.80*w,'Lost current trace')
    x=(middle[keep]-.505*w)/(w*.193)
    a=-y[keep]*100./(h-4)
    # Fit voltage-independent current ramps, allowing the pulse width
    # and plot scale to differ slightly from ideal 48 to 12 V operation.
    def residual(p):
        base,swing,period,start,fraction=p
        return base+swing*triangle(x,period,start,fraction)-a
    estimate=[np.median(a)-7.,14.,1.,.01,.25]
    if trim:
        keep=np.abs(x-(trim-3))>.49
        x=x[keep];a=a[keep]
    solution=least_squares(residual,estimate,bounds=([-110.,5.,.95,-.06,.2],[0.,25.,1.06,.08,.3]),
                          loss='soft_l1',f_scale=.18)
    need(solution.success,'Overview fit')
    _,swing,period,start,fraction=solution.x
    error=residual(solution.x)
    need(np.percentile(abs(error),95)<.8,'Non-triangular waveform')
    return dict(ripple_A=swing,period_px=period*w*.193,high_fraction=fraction,
        minimum_at_px=start*w*.193+.505*w,rms_A=np.mean(error**2)**.5,
        error95_A=np.percentile(abs(error),95),n=x.size,
        inferred_rising_uH=36.*(4.*fraction)/swing,
        inferred_falling_uH=12.*(4.*(1.-fraction))/swing)


def measurements():
    from PIL import Image
    need(digest(ref.SOURCE)==ref.SHA,'Changed EPC guide')
    WORK.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=WORK) as temp:
        sp.run(['pdfimages','-f','9','-l','10','-png',str(ref.SOURCE),'plot'],cwd=temp,check=True)
        for i,load in WAVEFORMS.items():
            with Image.open(Path(temp)/f'plot-{i:03d}.png') as picture:
                base=extract(picture)
                sides=[extract(picture,level,k)['ripple_A'] for level in (15,35,60) for k in range(6)]
            delta=max(abs(v-base['ripple_A']) for v in sides)
            r=base['ripple_A']
            yield rounded(dict(average_A=load,up_A=load-.5*r,down_A=load+.5*r,
                **base,variation_A=delta,inductor_A=fit.RIPPLE,change_A=(r-fit.RIPPLE)*.5))

def verify(record=False,local=False):
    if not ref.SOURCE.is_file():
        need(not record and not local,'Missing EPC half-bridge guide')
        print('SKIP local digitization of current. Supply the original EPC guide.')
        return
    rows=list(measurements())
    need(all(r['variation_A']<.05 and .24<r['high_fraction']<.26 and
             13.<r['ripple_A']<16. and r['error95_A']<.4 for r in rows),'Check image scale')
    info=dict(source=ref.SHA,objects=list(WAVEFORMS),executable=digest(HERE/'ripple_plot.py'),
              upstream={k:digest(HERE/k) for k in ('edge_fit.py','edge_reference.py')},
              method='Magenta centroid and robust fit to two straight ramps. 10 A/div over ten divisions.',
              data=data_hash(tab(rows).encode()))
    save(EVIDENCE/'ripple-plot.csv',tab(rows),record)
    save(EVIDENCE/'ripple-plot.json',canonical(info),record)
    print(tab(rows))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true')
    parser.add_argument('--local',action='store_true')
    a=parser.parse_args()
    verify(a.record,a.local)
