"""Remove a hidden constraint on rotation. Repeat selection on cylinders."""
from __future__ import annotations
import argparse
import numpy as np
from . import guides as J,fixture as F,study as T

P=J.P
MODES={'locked':F.Cylinder(),'body':F.Cylinder(.022,.5),
       'hoop':F.Cylinder(.022,1.),'lossy':F.Cylinder(.022,.5,4.)}
MOUNTS=['ideal','bisect','above','opposed','misbuilt']
NEW=83561931


def trial(ps,idx,seed,style,tag,mount,refine,ratio=4.,layer='medium',place=False):
    disk=MODES[tag]
    a=J.V.options(layer,ratio)|dict(guides=J.mount(style,idx,mount,seed),roll=disk,
             refine=refine,weakening=(35.e-6,.03))
    def run(drop=1.,delay=-1.):
        return F.grip(ps,idx,seed,drop=drop,delay=delay,rate=440.,**a)
    z=run()
    info=P.carry(z)
    row={'carry':info['success'],'false':int(z.alarm.max())}
    o=P.bank(seed)
    target=4.7+1.2*((37*idx+11)%101)/100.
    q=min(1.,o['m'][idx]*9.80665/(target*sum(o['mu'][idx])))
    def report(y,key):
        row[key+'_angle']=np.degrees(abs(y.angle[18000:]).max())
        row[key+'_spin']=np.degrees(abs(y.spin[P.EVENT+5000:]).max())
        row[key+'_residual_nJ']=1.e9*abs(y.balance).max()
        row[key+'_accumulated']=np.degrees(np.sum(abs(np.diff(y.angle))))
    report(z,'base')
    for key,drop in (('standard',.55),('rescue',q)):
        y=run(drop)
        report(y,key)
        t=P.traction(y,z)
        row[key]=int(t['success'] and t['detected'] and t['moved'])
        row[key+'_moved']=t['moved']
        row[key+'_hold']=int(min(y.height[P.EVENT:])>=.018)
        row[key+'_peak']=t['peak_N']
        row[key+'_mm']=t['slide_mm']
        row[key+'_torque_mNm']=abs(y.shearR-y.shearL).max()*22.
        row[key+'_trip']=t['trip']
        # Additional task, not a new definition of the earlier score.
        row[key+'_steady']=int(row[key] and row[key+'_angle']<=2.
                           and row[key+'_spin']<=5.)
    if place:
        placed=[run(delay=d) for d in (0.,.16)]
        results=[P.place(x) for x in placed]
        row['place']=int(all(x['success'] for x in results))
        row['early']=int(any(x['early'] for x in results))
        row['release_angle']=max(np.degrees(abs(y.angle).max()) for y in placed)
    return row


def job(task):
    seed,style,i,methods,mounts,refine,place=task
    axes=[J.C.unit(seed,j,J.LAYOUT[style]) for j in (2*i,2*i+1)]
    ps=[p for p,m in axes]
    out=[]
    for tag in methods:
        for mount in mounts:
            row=dict(seed=seed,support=style,pair=i,disk=tag,mount=mount,refine=refine,
                     screen=int(all(not r.trip and r.travel_mm<=8. for p,r in axes)))
            try:
                row.update(trial(ps,i,seed,style,tag,mount,refine,place=place))
                T.pack(row)
            except (RuntimeError,ValueError,FloatingPointError) as e:
                row.update(exception=str(e))
            out.append(row)
    return out


def rows():
    for i in range(96):
        for style in J.LAYOUT:
            yield J.SEED,style,i,('locked','body'),MOUNTS,2,False
        yield NEW,'strip',i,('locked','body','hoop','lossy'),('bisect','opposed'),2,True
        if i<32:yield NEW,'strip',i,('body',),('bisect','opposed'),8,False


def audit(data):
    original={(v['pair'],v['support'],v['mount']):v for v in T.data('guides') if v['layer']=='medium'}
    T.require(len(data)==2752 and all('exception' not in x for x in data),'roll campaign incomplete')
    for x in data:
        if x['seed']==J.SEED and x['disk']=='locked':
            q=original[x['pair'],x['support'],x['mount']]
            T.require(all(x[k]==q[k] for k in ('standard','rescue','carry','standard_peak',
                          'standard_mm','rescue_mm','rescue_peak')),'translation replay drift')
    print('peak residual nJ',max(x[k+'_residual_nJ'] for x in data for k in ('base','standard','rescue')))
    print('standard, additional stillness, rescue, additional stillness, carry, placed, p95 angle')
    for key in dict.fromkeys((v['seed'],v['support'],v['mount'],v['refine'],v['disk']) for v in data):
        selected=[v for v in data if (v['seed'],v['support'],v['mount'],v['refine'],v['disk'])==key]
        print(*key,len(selected),*[sum(x.get(k,0) for x in selected) for k in
              ('standard','standard_steady','rescue','rescue_steady','carry','place')],
              round(float(np.percentile([x['base_angle'] for x in selected],95)),4))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--record',action='store_true')
    p.add_argument('--summary',action='store_true')
    args=p.parse_args()
    if args.summary: data=T.data('roll')
    else:
        F.build()
        data=T.collect(job,list(rows()),every=10)
        T.evidence('roll',data,args.record)
    audit(data)
