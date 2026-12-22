"""Signed branch interruption with local isolated pull-down. No hardware driver macro-model."""
from dataclasses import dataclass,asdict,replace
import csv
import subprocess
from hashlib import sha256
from . import open_pair as m,interrupt_branch as b
from .open_pair import k,np,check,receipt,EVIDENCE,cc

INPUTS=[*b.INPUTS,m.__file__,b.__file__,__file__,'reve/reference/island.tsv',
        EVIDENCE/'island-sources.json',EVIDENCE/'interrupt_branch.json',
        'docs/rev-e/ISLAND-TEST.md']
PROBES={'a':'V(a)','b':'V(b)','x':'V(x)','xa':'V(xa)','xb':'V(xb)','buf':'V(buf)',
        'ga':'V(ga)','gb':'V(gb)','ds1':'V(d1)','ds2':'V(d2)','gs1':'V(g1)','gs2':'V(g2)',
        'ia':'I(Via)','ib':'I(Vib)','lead':'I(Llead)','sink':'I(Vpul)','sn':'I(Lsn)',
        'ka':'V(ka)','drive':'V(drv)'}


@dataclass(frozen=True)
class Trip:
    tag:str='design'
    amps:float=-72.          # signed lead target just before disturbance
    case:str='external'      # external, local, ordinary
    temp:float=25.
    uH:float=1.812
    supply:float=12.
    nH:float=5.              # suppressor path
    nF:float=100.            # local bypass at cable port
    esl:float=1.             # bypass loop
    esr:float=.04
    bulk_nH:float=1.
    common_nH:float=.25      # additional inductance from each package source to return
    gate_nH:float=1.
    rg:float=6.8
    sink:float=.26
    endpoint:float=0.
    fall:float=22.
    slow:bool=False
    aux:bool=True
    storage:str='internal'
    power:str='ok'
    reverse:str='diode'
    step:float=.5
    limit:float=1050.


def model(a,xyce):
    """Observe internal voltages with ideal buffers. Preserve internal package elements."""
    p=m.Open(temp=a.temp,storage=a.storage)
    source=m.installed(p,xyce)
    name='.subckt csd19536ktt 1 2 3'
    check(source.count(name)==1 and 'M1 10 11 12 12' in source,'source drift')
    source=source.replace(name,name+' 4001 4002\nEobserveD 4001 0 10 12 1\nEobserveG 4002 0 11 12 1')
    return source


def terminal(a):
    check(a.case in ('local','external','ordinary') and (a.case=='external')==(a.amps<0)
          and a.temp in (25.,125.) and abs(a.amps)<=100 and a.power in ('ok','clamp','open')
          and a.reverse in ('diode','loss','absent'),'branch scope')
    lower=0. if a.case=='local' else 42.
    rail=0. if a.case=='external' else 42.
    with (EVIDENCE/'ktt-screen.csv').open()as stream:
        match=[w for w in csv.DictReader(stream) if float(w['temperature'])==a.temp]
    rd=max(float(w['resistance_mohm'])*.001 for w in match)
    extra=(335.-float(match[0]['charge_nC']))/50. if a.aux else .000001
    current=a.amps
    # Set up the inductor by a short initial DC balance. The actual start
    # is measured in each run. 10 V Rdson does not fix the 12 V value.
    seed=lower+current*(.00205+.004+2*rd+.0005)
    return lower,rail,seed,extra


def deck(a,xyce):
    bulk,rail,seed,extra=terminal(a)
    # The power-supply midpoint is a separate node from both switch packages.
    clamp=m.fw.Limit.suppressor(a.temp,not a.slow)
    v=clamp.positive
    slope=clamp.slope
    forward={'diode':(.68,.005333333333) if a.temp==25. else (.53,.006),
             'loss':(.60,.00367),'absent':(v,slope)}[a.reverse]
    # Unbiased clamp represented by a 1.8 or 2.5 V floor with small effective
    # resistance. Open instead disconnects the driver entirely at 30 ns.
    check(a.supply>0 and (a.endpoint==0. if a.power!='clamp' else 1.<=a.endpoint<=2.5)
          and min(a.fall,a.sink,a.gate_nH,a.common_nH,a.esl,a.esr,a.nF)>0,'gate path')
    if a.power=='open':
        pull=f"""Vpul buf wet 0
Bfloat wet x I={{(V(wet,x)-{a.supply:g})*(1.e-9+max(0,min(1,31-time*1.e9))/{a.sink:g})}}
Vread drv x 0
Rread drv x 1e9"""
    else:
        pull=f"""Vref drv x PWL(0 {a.supply:g} 30n {a.supply:g} {30+a.fall:g}n {a.endpoint:g})
Rpull drv wet {a.sink:g}
Vpul buf wet 0"""
    return model(a,xyce)+f"""
Vpack source 0 PWL(0 {seed:.12g} 5n {seed:.12g} 15n {rail:g})
Rlead source wire 0.00205
Llead wire a {a.uH:g}u
Vbulk storage 0 {bulk:g}
Rbulk storage term .004
Lpcb term b {a.bulk_nH:g}n
Via a pleft 0
Vib b pright 0
Xleft pleft ga xa d1 g1 csd19536ktt
Xright pright gb xb d2 g2 csd19536ktt
Robserve1 d1 0 1e9
Robserve2 g1 0 1e9
Robserve3 d2 0 1e9
Robserve4 g2 0 1e9
Cleft pleft xa {extra:.12g}n
Cright pright xb {extra:.12g}n
Lsa xa saa {a.common_nH:g}n
Lsb xb sbb {a.common_nH:g}n
Rsa saa x .00025
Rsb sbb x .00025
Cbarrier x 0 4.7p
{pull}
Rga buf gate1 {a.rg:g}
Rgb buf gate2 {a.rg:g}
Lga gate1 ga {a.gate_nH:g}n
Lgb gate2 gb {a.gate_nH:g}n
Rpa ga xa 22000
Rpb gb xb 22000
Cout buf x 25p
Lsn a pad {a.nH:g}n
Rtrace pad ka .005
Btv ka 0 I={{max(v(ka)-{v:.10g},0)/{slope:.10g} -
+ max(-v(ka)-{forward[0]:.10g},0)/{forward[1]:.10g}}}
Rleak ka 0 1e8
Cpad ka 0 750p
Lfast a cable {a.esl:g}n
Rfast cable snub {a.esr:g}
Cfast snub 0 {a.nF:g}n
Cbypass b 0 200p
"""


def solve(a,xyce):
    body=deck(a,xyce)
    values,log=k.o.spice.solve('E isolated gate',body,list(PROBES.values()),
              a.limit*1.e-9,a.step*1.e-9,xyce,initial=False,method='gear',reltol=1.e-5)
    t,*channels=np.asarray(values).T
    z=dict(zip(PROBES,channels,strict=True))
    z['pin']=z['buf']-z['x']
    for side in ('a','b'):
        z['ds'+side]=z[side]-z['x'+side]
        z['gs'+side]=z['g'+side]-z['x'+side]
    return t*1.e9,z,log


def grade(a,t,z):
    current=z['ia']
    start=float(np.interp(30.,t,z['lead']))
    active=t>=30.
    ok=active & (np.maximum(abs(current),abs(z['ib']))>.10*abs(a.amps))
    end=t[ok][-1]-30. if ok.any() else 0.
    across=np.arange(0.,a.limit,.25)
    common=np.interp(across,t,z['x'])
    def span(part):return max(abs(z[part]))
    def block(side):return max(z['ds'+side])
    def heat(side):
        watts=z['ds'+side]*z['i'+side]
        return np.trapezoid(np.maximum(watts,0.)[active],t[active])*1.e-6
    def extremes(group,fn):return fn(fn(z[key]) for key in group)
    oxides=('gsa','gsb','gs1','gs2')
    rec=dict(first=z['lead'][0],start_A=start,peak_A=span('lead'),pin_low=min(z['pin']),pin_high=max(z['pin']),
           pull_A=span('sink'),gate_low=extremes(oxides,min),gate_high=extremes(oxides,max),
           gate_post=max(max(z[key][t>a.limit-100]) for key in oxides),
           block_V=max(block('a'),block('b')),die_V=max(block('1'),block('2')),
           common_min=min(z['x']),common_max=max(z['x']),rectifier_V=max(z['ka']),
           slew_V_ns=max(abs(common[4:]-common[:-4])),reverse_path_A=span('sn'),
           work_mJ=heat('a')+heat('b'),device_A=max(span('ia'),span('ib')),busy_ns=end,
           tail_A=max(max(abs(z[key][t>a.limit-30])) for key in ('ia','ib')))
    rec.update(can_block=int(max(rec['block_V'],rec['die_V'],rec['rectifier_V'])<=100),
        can_pull=int(rec['pull_A']<=5 and rec['pin_low']>=-.3 and rec['pin_high']<=a.supply+.3),
        oxide=int(rec['gate_low']>=-20 and rec['gate_high']<=20),
        rate=int(rec['slew_V_ns']<=100),choke=int(rec['peak_A']<=100),
        clear=int(end<=1000 and rec['tail_A']<=.1*abs(a.amps)))
    # The local surface comparison deliberately does not claim SOA,
    # condition of the supply, current-dependent C or diode recovery.
    rec['bounds']=int(all(rec[k] for k in ('can_block','can_pull','oxide','rate','choke','clear')))
    return rec


def trial(a,xyce,keep=False):
    solver='xyce' if xyce else 'ngspice'
    record=dict(**asdict(a),solver=solver)
    try:t,z,log=solve(a,xyce)
    except (ValueError,RuntimeError,subprocess.TimeoutExpired)as fail:
        reason=('step' if 'imestep too small' in str(fail) else
                'timeout' if isinstance(fail,subprocess.TimeoutExpired) else 'result')
        return dict(record,completed=0,reason=reason),[],dict(error=reason,sha=sha256(deck(a,xyce).encode()).hexdigest())
    check(log['solver']==solver,'simulator')
    if log['warnings']:
        return dict(record,completed=0,reason='warning'),[],dict(
            error='warning',sha=log['sha256'],warning_count=len(log['warnings']))
    row=dict(record,completed=1,reason='',**grade(a,t,z))
    signals=[]
    if keep:
        grid=np.arange(0.,a.limit+.1,.5)
        trace={key:np.interp(grid,t,val) for key,val in z.items()}
        signals=[dict(tag=a.tag,case=a.case,solver=solver,t_ns=s,
                      **{name:x[j] for name,x in trace.items()}) for j,s in enumerate(grid)]
    return row,signals,log
