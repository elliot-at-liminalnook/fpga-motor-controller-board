"""Read six plotted transitions on a manufacturer half bridge. No image redistribution."""
import argparse
import math
import subprocess as sp
import tempfile
import numpy as np
from scipy.optimize import least_squares
from .held import ROOT,HERE,EVIDENCE,WORK,need,digest,canonical
from .stage import read
from .ring import Circuit
from .baseline import rounded,save,tab

SHA='39b01188fd8ac6875842473e7c6bc32bfd18f427c2c82e98e32983f3e82e29b5'
SOURCE=ROOT/'docs/datasheets/revc/epc90156.pdf'
TABLE=HERE/'reference/epc90156-times.csv'
# Object list order in the pinned PDF, using only pages 9 and 10.
RECORDS={0:(0,'up'),2:(0,'down'),8:(10,'up'),10:(10,'down'),14:(30,'up'),16:(30,'down')}


def measure(image,load,direction,threshold=22):
    # Raw edge plots have a grid of ten divisions on each axis. The
    # rendered overlay text and scale legends are separate PDF objects.
    a=np.asarray(image,dtype=float)
    y,x,_=a.shape
    need(510<=x<=580 and 320<=y<=360,'Unknown plot geometry')
    luminance=a.mean(axis=-1)
    mid=x//2
    center=mid-25+int(np.argmin(luminance[:,mid-25:mid+26].mean(axis=0)))
    ns=(np.arange(x)-center)*100./(x-13)
    # Remove axis lines by estimating local white level per row and
    # column. Do not use either the origin or the outside frame.
    base=np.minimum(np.median(luminance,axis=0),np.median(luminance,axis=1)[:,None])
    ink=np.maximum(base-threshold-luminance,0.)**2
    ink[:15]=0.
    ink[-13:]=0.
    rows=np.arange(y)[:,None]
    level=(ink*rows).sum(axis=0)/np.maximum(1.,ink.sum(axis=0))
    sign=1 if direction=='up' else -1
    trace=level*(-sign*100/(y-2))
    keep=(np.abs(ns)<42.) & (np.abs(np.arange(x)-center)>1) & (ink.sum(axis=0)>50.)
    # Avoid grid artifacts in isolated columns by taking a median
    # of three adjacent columns at the original measurement spacing.
    t=ns[keep]
    data=trace[keep]
    v=np.median([np.roll(data,-1),data,np.roll(data,1)],axis=0)
    floor=np.median(v[t<-18])
    high=np.median(v[t>25])
    span=high-floor
    need(43.<span<53.,'Scale from scope plot')
    v-=floor
    def time(f):
        idx=np.flatnonzero((v>span*f)&(t>-14.))[0]
        return float(np.interp(f*span,v[idx-1:idx+1],t[idx-1:idx+1]))
    rise=time(.9)-time(.1)
    mid_time=time(.5)
    select=np.where((t>mid_time)&(t<mid_time+7.))[0]
    top=select[np.argmax(v[select])]
    peak=v[top]-span
    result=dict(load_A=load,transition=direction,
                span_V=float(span),swing_V=float(peak),t10_90_ns=rise)
    if direction=='down':
        return result
    # Estimate the complex pole pair on the decaying part of each
    # upward edge. Use a robust loss to limit occasional grid pixels.
    sel=(t>=t[top])&(t<t[top]+23.)
    phase=t[sel]-t[top]
    noise=v[sel]-span
    def error(p):
        amp,decay,w,phi=p
        return amp*np.exp(-decay*phase)*np.cos(w*phase+phi)-noise
    m=least_squares(error,[peak,.13,1.51,0.],
                   bounds=([.8,.001,1.,-.9],[20.,1.,2.1,.9]),loss='soft_l1',f_scale=.4)
    amp,decay,w,phi=m.x
    need(m.success and 1.15<w<1.95,'Unknown ring mode')
    return dict(**result,period_ns=float(math.tau/w),decay_per_ns=float(decay),
                residual_V=float(np.sqrt(np.mean(m.fun**2))))


def records():
    from PIL import Image
    need(digest(SOURCE)==SHA,'Unexpected manufacturer revision')
    WORK.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=WORK) as temp:
        sp.run(['pdfimages','-f','9','-l','10','-j',str(SOURCE),'trace'],cwd=temp,check=True)
        for ix,(load,direction) in RECORDS.items():
            from pathlib import Path
            with Image.open(Path(temp)/f'trace-{ix:03d}.jpg') as image:
                r=measure(image,load,direction)
                for value in (12,35):
                    trial=measure(image,load,direction,value)
                    need(abs(r['t10_90_ns']-trial['t10_90_ns'])<.4 and
                         abs(r['swing_V']-trial['swing_V'])<.5,'Sensitive to pixel threshold')
                    if direction=='up':
                        need(abs(r['period_ns']-trial['period_ns'])<.1,'Sensitive ring period')
                yield {k:round(v,3) if isinstance(v,float) else v for k,v in r.items()}


def predict(source):
    from scipy.optimize import brentq
    # Infer damping and LC product only from the no-load curve. The fixed
    # capacitance is the typical 50 V differential value, one EPC2361.
    ref=source[0]
    need(ref['transition']=='up' and float(ref['load_A'])==0.,'Reference waveform')
    alpha=float(ref['decay_per_ns'])
    ring=math.tau/float(ref['period_ns'])
    lc=1./(ring*ring+alpha*alpha)
    L=lc/1.019
    circuit=Circuit(L,1.019,2*alpha*L)
    t=np.arange(0.,16.,.008)
    def width(T):
        u=circuit.response(T,t)[0][:,0]
        def cross(f):
            idx=int(np.argmax(u>f))
            need(idx>0,'Missing crossing')
            return np.interp(f,u[idx-1:idx+1],t[idx-1:idx+1])
        return cross(.9)-cross(.1),u
    # This imposed current is a diagnostic sensitivity only. Its value
    # does not identify a particular physical cause of the extra ringing.
    current=None
    for r in source:
        if r['transition']=='down':
            continue
        rise=float(r['t10_90_ns'])
        span=float(r['span_V'])
        measured=float(r['swing_V'])
        T=brentq(lambda duration:width(duration)[0]-rise,1.,5.)
        _,u=width(T)
        V=u*span
        v=circuit.response(.08,np.maximum(t-T,0.))[0][:,1]
        def extra(i):
            return float(max(V+i*v)-span)
        if current is None:
            current=brentq(lambda i:extra(i)-measured,0.,30.)
        yield rounded(dict(A=int(r['load_A']),inferred_nH=L,assumed_nF=circuit.C,R_ohm=circuit.R,
                  fitted_ramp_ns=T,measured_rise_ns=rise,measured_add_V=measured,
                  predicted_add_V=extra(0.),discrepancy_V=extra(0.)-measured,
                  extra_A=current,with_extra_V=extra(current),residual_V=extra(current)-measured,
                  result='fit' if not int(r['load_A']) else
                         'within_1V' if abs(extra(current)-measured)<=1 else 'disagreement'))


def verify(record=False,local=False):
    if local:
        text=tab(list(records()))
        save(TABLE,text,record)
    values=read(TABLE)
    need(len(values)==6,'Missing switch transitions')
    results=list(predict(values))
    need([r['result'] for r in results]==['fit','within_1V','disagreement'],'Recheck curve transfer')
    save(EVIDENCE/'edge-fit.csv',tab(results),record)
    save(EVIDENCE/'edge-fit.json',canonical(dict(guide=SHA,
        source=digest(TABLE),program=digest(HERE/'edge_reference.py'),loop=digest(HERE/'ring.py'))),record)
    print('Six EPC transitions,', 'PDF checked' if local else 'using retained data only',
          '30 A overshoot discrepancy after fitting the no-load curve',results[-1]['residual_V'],'V')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true')
    parser.add_argument('--local',action='store_true')
    args=parser.parse_args()
    verify(args.record,args.local)
