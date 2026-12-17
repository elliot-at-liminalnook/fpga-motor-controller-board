"""Closing motion can lift or lower a carried object and feed load back to the motor."""
from __future__ import annotations
from dataclasses import replace
import argparse
import numpy as np
from . import study as T, fixture as F, coupled as C, assembly as A, polymer as V
from revc.force.affordable import pairs as P

SEED=372613821
MOUNTS=['ideal','above','below','bisect','load','inverted','rise','down','opposed','misbuilt']
LAYOUT={'pivot':A.SEAT,'strip':A.WIDE}


def guide(style,center=0.,sign=1.,tilt=0.):
    """Vertical coordinate increases when the surface rises."""
    if style=='ideal': return F.Guide()
    if style=='pivot': return F.Guide(sign/.035,center,1,tilt)
    if style=='strip': return F.Guide(sign*1.2/.040,center,0,tilt)
    raise ValueError('unknown guide')


def mount(style,index,code,seed=SEED):
    T.require(code in MOUNTS,'mount')
    if code=='ideal': return (F.Guide(),F.Guide())
    sign=-1 if code in ('below','inverted','down') else 1
    center=dict(bisect=.004,load=.005,inverted=.005,rise=-.003,down=-.003,misbuilt=.005).get(code,0.)
    gen=np.random.default_rng([seed,index,71384])
    pitch=gen.normal(0.,.005)
    def axis(side):
        offset=gen.normal(0.,.00012)
        slope=pitch+gen.normal(0.,.004)
        if code=='misbuilt': slope+=.055*side
        if code=='opposed': return guide(style,center+offset,side,slope)
        return guide(style,center+offset,sign,slope)
    return axis(1.),axis(-1.)


def outcome(ps,i,seed,args,*,placing=True):
    def trace(drop=1.,delay=-1.):
        return F.grip(ps,i,seed,drop=drop,delay=delay,rate=440.,**args)
    o=P.bank(seed)
    target=4.7+1.2*((37*i+11)%101)/100.
    frac=min(1.,o['m'][i]*9.80665/(target*sum(o['mu'][i])))
    z=trace()
    carry=P.carry(z)
    row=dict(carry=carry['success'],lift_mm=carry['height_mm'],loaded_shift_mm=float(
         500*(z.guideL[P.EVENT-1]+z.guideR[P.EVENT-1])),standard=0,rescue=0,
         control_slide=carry['slide_mm'],early=0,release=0,wrong=int(z.alarm.max()))
    maxima=dict(reaction=0.,peak_N=0.,trip=0.,work_uJ=0.,balance_nJ=0.,travel_mm=0.,tilt_mm=0.)
    def update(y):
        def both(k,*signals,factor=1.):
            maxima[k]=max(maxima[k],factor*max(float(abs(v).max()) for v in signals))
        both('reaction',y.reactionL,y.reactionR)
        both('work_uJ',y.work_error,factor=1.e6)
        both('balance_nJ',y.balance,factor=1.e9)
        both('peak_N',y.peak)
        both('trip',y.trip)
        both('travel_mm',y.travel,factor=1000.)
        both('tilt_mm',y.guideL-y.guideR,factor=1000.)
    update(z)
    for label,drop in [('standard',.55),('rescue',frac)]:
        y=trace(drop)
        update(y)
        t=P.traction(y,z)
        row[label]=int(t['success'] and t['detected'] and t['moved'])
        row[label+'_moved']=t['moved']
        row[label+'_peak']=t['peak_N']
        row[label+'_mm']=t['slide_mm']
        row[label+'_min']=1000.*float(min(y.height[P.EVENT:]))
    if placing:
        checks=[]
        for delay in (0.,.16):
            a=trace(delay=delay)
            update(a)
            checks.append(P.place(a))
        row['release']=int(all(x['success'] for x in checks))
        row['early']=int(any(x['early'] for x in checks))
    return row|maxima


def configs():
    for i in range(96):
        for key in LAYOUT:
            yield (i,key,'medium',4.,2,MOUNTS)
            # Crossover on another layer and object surface stiffness.
            yield (i,key,'silicone',1.,2,['ideal','above','below','load','rise'])


def job(item):
    i,style,layer,k,r,names=item
    devices=[C.unit(SEED,j,LAYOUT[style]) for j in (2*i,2*i+1)]
    ps=[p for p,b in devices]
    rows=[]
    for name in names:
        args=V.options(layer,k)|dict(guides=mount(style,i,name),refine=r,weakening=(35.e-6,.03))
        label=dict(pair=i,support=style,layer=layer,ratio=k,refine=r,mount=name,
                   station_error=int(any(b.trip or b.travel_mm>8. for p,b in devices)))
        try:
            rows.append(label|outcome(ps,i,SEED,args))
        except (ValueError,RuntimeError,FloatingPointError) as e:
            rows.append(label|dict(exception=str(e)))
    return rows


def table(rows):
    for s in LAYOUT:
        for layer in ('medium','silicone'):
            print(s,layer,'successful execution, carry, place, standard, diagnostic, trips, reaction N p95, work uJ p95')
            for name in MOUNTS:
                q=[r for r in rows if r['support']==s and r['layer']==layer and r['mount']==name]
                if not q: continue
                good=[r for r in q if 'exception' not in r]
                print(name,len(good),*[sum(int(r[k]) for r in good) for k in
                    ('carry','release','standard','rescue','trip')],
                    *[round(float(np.percentile([r[k] for r in good],95)),5) if good else '-'
                        for k in ('reaction','work_uJ')])


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    ap.add_argument('--summary',action='store_true')
    opt=ap.parse_args()
    if opt.summary: rows=T.data('guides')
    else:
        V.R.I.build()
        F.build()
        rows=T.collect(job,list(configs()),every=12)
        T.evidence('guides',rows,opt.record)
    table(rows)
