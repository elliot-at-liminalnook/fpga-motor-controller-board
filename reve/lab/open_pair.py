"""Model the short transition interval of two opposing branch switches."""
from dataclasses import dataclass,asdict,replace
from . import ktt as k,freewheel as fw
from .ktt import check,receipt,o,np,cc
from .records import EVIDENCE
import argparse
import csv

INPUTS=[*k.INPUTS,k.__file__,fw.__file__,__file__,EVIDENCE/'ktt.json',
    EVIDENCE/'ktt-screen.csv',EVIDENCE/'branch-sources.json',
    'reve/reference/branch.tsv',EVIDENCE/'weight.json']
TRACK='V(a) V(b) V(x) V(ga) V(gb) I(Via) I(Vib) I(Llead) I(Vpul) V(buf) I(Lsn) V(ka)'.split()
VARS='a b x ga gb i_a i_b lead sink pin sn clamp'.split()


@dataclass(frozen=True)
class Open:
    tag:str='base'
    amps:float=-96.    # positive into drive. Negative opens against a remote short.
    volts:float=0.
    temp:float=25.
    nH:float=2.
    nF:float=0.
    li:float=1.
    rg:float=2.7
    step:float=.5
    slow:bool=False
    aux:bool=True     # alternate output charge, adding a linear parallel term
    uH:float=1.812
    line:float=.00205
    esr:float=.004
    limit:float=350.
    fall:float=10.
    storage:str='supplier'


def installed(p,xyce):
    base=k.model(p.temp,xyce)
    if p.storage=='supplier':return base
    choices={'internal':('5 10 10 5','8 10 10 8'),
             'terminal':('2 1 1 2','3 1 1 3'),
             'drain':('5 10 10 8','8 10 10 8')}
    check(p.storage in choices,'model style')
    gate,out=choices[p.storage]
    for original,change in [('xcgd 5 10 1 3','xcgd '+gate),
                            ('xcds 8 10 1 3','xcds '+out)]:
        check(base.count(original)==1,'device mapping')
        base=base.replace(original,change)
    return base


def deck(p,xyce):
    check(p.temp in (25.,125.) and .05<=p.step<=2. and abs(p.amps)<=100.
          and min(p.li,p.nH,p.rg,p.uH,p.line)>0. and p.nF>=0. and 0.<=p.volts<=42.,
          'unsupported condition')
    with (EVIDENCE/'ktt-screen.csv').open()as stream:
        match=[r for r in csv.DictReader(stream) if float(r['temperature'])==p.temp]
    check(len(match)==6,'device measurements')
    rd=max(float(r['resistance_mohm'])*.001 for r in match)
    extra=(335.-float(match[0]['charge_nC']))/50. if p.aux else .000001
    clamp=fw.Limit.suppressor(p.temp,not p.slow)
    v=42.+p.amps*(p.esr+p.line+2.*rd)
    # The remote generator first establishes the specified DC current
    # without forcing a hidden initial current inside the switch model.
    # Change to the fault level before the gate begins to discharge.
    return installed(p,xyce)+f"""
Vpack source 0 PWL(0 {v:.10g} 5n {v:.10g} 15n {p.volts:g})
Rlead source wire {p.line:.10g}
Llead wire a {p.uH:g}u
Vbulk local 0 42
Rbulk local term {p.esr:.10g}
Lpcb term b {p.li:g}n
Via a pleft 0
Vib b pright 0
Xleft pleft ga x csd19536ktt
Xright pright gb x csd19536ktt
Cleft pleft x {extra:.10g}n
Cright pright x {extra:.10g}n
Vpul pull x PWL(0 10 30n 10 {30.+p.fall:g}n 0)
Rpull pull buf 1.35
Ra buf ga {p.rg:g}
Rb buf gb {p.rg:g}
Lsn a pad {p.nH:g}n
Rtrace pad ka 0.005
Btv ka 0 I={{max(v(ka)-{clamp.positive:.10g},0)/{clamp.slope:.10g} -
+ max(-v(ka)-{clamp.negative:.10g},0)/{clamp.rise:.10g}}}
Rbleed ka 0 1e8
Cpad ka 0 750p
Rfast a snub .04
Cfast snub 0 {max(.2,p.nF):g}n
Cbypass b 0 200p
"""


def solve(p,xyce):
    net=deck(p,xyce)
    result,log=o.spice.solve('E branch transfer',net,TRACK,p.limit*1.e-9,
                 p.step*1.e-9,xyce,initial=False,method='gear',reltol=1.e-5)
    ts,*channels=np.asarray(result).T
    arr=dict(zip(VARS,channels,strict=True))
    for node in ('ga','gb','pin'):
        arr[node]=arr[node]-arr['x']
    for node in ('a','b'):arr['ds_'+node]=arr[node]-arr['x']
    return ts,arr,log


def read(p,xyce):
    t,z,log=solve(p,xyce)
    active=t>=30.e-9
    rec=dict(**asdict(p),solver=log['solver'],first=z['lead'][0],
           start=np.interp(30.e-9,t,z['lead']),brim=max(abs(z['lead'])),
           pull=max(z['sink']),pin_min=min(z['pin']),pin_max=max(z['pin']),points=len(t))
    for node in ('a','b','x','ds_a','ds_b','ga','gb'):
        v=z[node]
        rec[node+'_min']=min(v);rec[node+'_max']=max(v)
        if node in ('a','b'):
            x=np.arange(30.,p.limit,.25)*1.e-9
            e=np.interp(x,t,v)
            rec[node+'_rate']=max(abs(e[4:]-e[:-4]))*1.e3
    for node in ('a','b'):
        amps=z['i_'+node]
        loss=z['ds_'+node]*amps
        rec[node+'_mJ']=np.trapezoid(np.maximum(0.,loss[active]),t[active])*1.e3
        rec[node+'_A']=max(abs(amps))
        rec[node+'_W']=max(loss)
    flow=z['i_a']
    t0=t[active & (abs(flow)>.1*abs(p.amps))]
    rec['busy_ns']=(t0[-1]-30.e-9)*1.e9 if len(t0) else 0.
    rec['residual']=max(abs(flow[t>(p.limit-20.)*1.e-9]))
    check(np.isfinite(list(v for v in rec.values()if not isinstance(v,str))).all(),
            'nonfinite result')
    return rec,t,z,log


def probe():
    with k.solvers():
        for style in ('internal','terminal','drain','supplier'):
          for p in (Open(storage=style),Open(amps=38.,volts=42.,storage=style)):
            for xyce in (False,True):
                print('start',style,p.amps,xyce,flush=True)
                try:
                    r,t,a,log=read(p,xyce)
                    print('data',r,log,flush=True)
                except (ValueError,RuntimeError) as err:
                    print('failed',str(err)[:720]if xyce else str(err)[-352:],flush=True)


if __name__=='__main__':probe()
