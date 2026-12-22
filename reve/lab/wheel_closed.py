"""Repeat a push with Hall sectors and counts on the same loaded machines."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace,dataclass
import json
import numpy as np

from . import hall_integrated as h,height_control as k,wheel_bridge as w
from .hall_integrated import b,d,check,hc,RAD,sc,EVIDENCE
from .records import receipt

INPUTS=[*w.INPUTS,*h.INPUTS,*k.INPUTS,h.__file__,w.__file__,k.__file__,__file__,
        'docs/rev-e/WHEEL-CLOSED-TEST.md',EVIDENCE/'mount_selection.json',
        EVIDENCE/'wheel_feedback.json']
LOCKED=range(8200,8208)
TARGET='confirmation'


@dataclass(frozen=True)
class Tuned:
    winner:k.Choice
    table:dict

    def pack(self):
        return self.winner.pack(self.table)


def laws():
    config=json.loads((EVIDENCE/'mount_selection.json').read_text())['results']['winner']
    winner=next(law for law in k.grid() if law.code==config)
    choices=k.policies()
    options={key:choices[key] for key in ('gyro','height')}
    options['tuned']=Tuned(winner,choices)
    for program in options.values():program.pack()
    return options


def score(t,z):
    n=len(z['torque_Nm'])
    check(n==t['n'] and (n or t['fault']),'trace length')
    if not n:return {}
    err=abs(h.hr.sectors.difference(z['reported_rad'],z['true_rad']))/RAD
    negative=z['command_A']*z['torque_Nm']<0.
    wrong=negative & (abs(z['command_A'])>1.) & (abs(z['torque_Nm'])>.1)
    def where(indices):return int(indices[0]) if len(indices) else ''
    start=where(np.flatnonzero(z['changes']))
    after=err[start+100:] if start!='' else np.empty(0)
    frozen=z['count'][1:]==z['count'][:-1]
    # Available during a run. Counter unchanged over 2 ms while the
    # voltage observer reports angular displacement. No trip credit.
    pos=np.r_[0,np.cumsum(~frozen)]
    sums=np.r_[0.,np.cumsum(z['emf_rad_tick'])]
    w0=40
    residual=np.where(pos[w0:]==pos[:-w0],abs(sums[w0:-1]-sums[:-w0-1]),0.)
    return dict(peak_deg_error=float(max(err)),first_deg=float(err[0]),crossing=start,
                end_source_deg=float(err[-1]),after_deg=float(max(after)) if len(after) else '',
                high=int(sum(err>90.)),wrong=int(np.count_nonzero(wrong)),
                reverse_at=where(np.flatnonzero(wrong)),reverse_deg=where(np.flatnonzero(err>90.)),
                peak_residual_rad=float(max(residual,default=0.)),
                denied_ms=n*1.e3*d.T if t['fault'] else '',n=n,changes=int(z['changes'][-1]))


def cases():
    for a in ('stock','tall'):
        for mode in ('gyro','height','tuned'):
            for method in ('absolute',*hc.METHODS):yield a,mode,method,'clean'
    for issue in h.FAULTS[1:]:yield 'stock','gyro','refine',issue


def trials(index,reader,drivers,plans):
    link,raw=drivers
    base=b.sample(TARGET,index)
    tall=k.scenario(TARGET,index,'tall')[0]
    noise=b.noise(TARGET,index)
    x,y=h.prepare(reader,TARGET,index,base)
    data=[];traces=[]
    for side,mode,method,fault in cases():
        item=dict(index=index,mount=side,mode=mode,source=method,fault=fault)
        m=base if side=='stock' else tall
        m=replace(m,K=x.d.plant.machine.K,subdiv=10)
        if method=='absolute':
            q,t=d.run(raw,x,m,plans[mode],noise)
            detail={}
        else:
            q,t,z=h.run(link,y,m,plans[mode],noise,method,fault)
            detail=score(t,z)
            if ((index in [8200,8205] and mode=='gyro' and side=='stock') or
                 (fault!='clean' and len(z['command_A']))):
                n=len(z['command_A'])
                for j in sorted(set(range(0,n,50))|set(range(max(n-40,h.EVENT),n))):
                    traces.append(dict(**item,slot=j,**{k:round(float(v[j]),10) for k,v in z.items()}))
        result=b.score(m,q,item)
        result.update(detail)
        data.append(dict(**result,height_m=m.lever,live_ticks=int(t['n']),
                         shaft_J=float(t['shaft']),issue=int(t['fault']),
                         accepted=int(x.d.accepted if method=='absolute' else 1)))
    print(index,len(data),sum(r['passed'] for r in data),flush=True)
    return data,traces


def summary(rows):
    for group,values in b.cc.group(rows,['mount','mode','source','fault']):
        def worst(k):return max((x[k] for x in values if x.get(k,'')!=''),default='')
        yield dict(**group,n=len(values),completed=sum(v['passed'] for v in values),
             withdraw=sum(v['issue']!=0 for v in values),delay_end=worst('denied_ms'),
             cut=sum(v['cut']!=-1 for v in values),tilt_deg=worst('peak_deg'),
             current_A=worst('current_A'),error_deg=worst('peak_deg_error'),
             after=worst('after_deg'),peak_residual_rad=worst('peak_residual_rad'),
             reversed=sum(v.get('wrong',0)>0 for v in values),geometric=sum(v.get('high',0)>0 for v in values),
             max_wrong=worst('wrong'),mean_loss_J=np.mean([v['winding_J'] for v in values]))


def run(record=False,workers=1):
    check(1<=workers<=4,'workers')
    decoder,wire=sc.wire.library()
    shaft,raw=d.library()
    wheel,source=h.library()
    sock=sc.wire.connect(decoder)
    engines=h.connect(wheel),d.wheel(shaft)
    codes=laws()
    with ThreadPoolExecutor(workers) as pool:
        outcomes=list(pool.map(lambda i:trials(i,sock,engines,codes),LOCKED))
    data=sum((r for r,_ in outcomes),[])
    traces=sum((r for _,r in outcomes),[])
    stats=list(summary(data))
    cols=dict.fromkeys(dict.fromkeys(k for x in data for k in x),'')
    outputs=b.cc.write('wheel_counters',[('cases',[cols|row for row in data],False),
                     ('compare',stats,False),('signals',traces,True)],record)
    receipt('wheel_counters',INPUTS,dict(wire=wire,absolute=raw,driver=source,
                            tasks=len(data),tuned=codes['tuned'].winner.code),record,outputs)


if __name__=='__main__':
    prog=argparse.ArgumentParser(description=__doc__)
    prog.add_argument('--record',action='store_true')
    prog.add_argument('--workers',type=int,default=1)
    run(**vars(prog.parse_args()))
