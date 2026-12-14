"""Revision C power-stage screening. Charge accounting, not a part rating."""
import argparse
import csv
from dataclasses import dataclass,replace
import json
import math
import numpy as np

from .held import HERE,ROOT,EVIDENCE,canonical,digest,need
from .baseline import rounded,save,tab

REF=HERE/'reference'
SOURCES=REF/'stage-sources.csv'
PRICES=REF/'stage-prices.csv'
PARTS=REF/'stage-switches.csv'
GRAPH=REF/'epc9194-fig10.csv'
PROFILES=ROOT/'revb/profiles.json'
PROF=json.loads(PROFILES.read_text())


def read(p):
    with p.open() as f:
        return list(csv.DictReader(f))


COST={r['part']:(float(r['USD_1']),float(r['USD_100'])) for r in read(PRICES)}
SW={r['part']:{k:float(v) for k,v in r.items() if k not in {'file','part'}} for r in read(PARTS)}


@dataclass(frozen=True)
class Stage:
    part:str
    driver:str
    devices:int
    drivers:int
    dead_ns:float
    edge_ns:float     # Half of combined equivalent overlap time
    reverse_V:float   # Placeholder over the whole current sweep
    parallel:int=1

    @property
    def sw(self):
        return SW[self.part]

    @property
    def si(self):
        return self.driver=='DRV8353SRTAR'

    def hot(self,worst=False):
        r25=self.sw['Rmax_mohm' if worst else 'R_mohm']
        return .001*r25*self.sw['factor125_graph']/self.parallel

    def cost(self,tier=1):
        return self.devices*COST[self.part][tier]+(self.drivers*COST[self.driver][tier] if self.drivers else 0.)


def silicon(part,n=1):
    # Typical gate-drain charge shared across 0.5 A source and 1 A sink.
    return Stage(part,'DRV8353SRTAR',6*n,1,194.444444,1.5*n*SW[part]['Qgd_nC'],.9,n)


CHOICES={
    'small':silicon('CSD19532Q5B'),
    'twin':silicon('CSD19532Q5B',2),
    'large':silicon('CSD19536KTT'),
    'integrated':Stage('LMG2100R044RARR','',3,0,55.555556,2.,2.5),
    'gan23':Stage('EPC2302','LMG1210RVRR',6,3,55.555556,5.,2.5),
    'gan36':Stage('EPC2361','LMG1210RVRR',6,3,55.555556,5.,2.5)
}


def drive(s,V,hz):
    """Supply power and required charge per bank. Count external gates once."""
    bank=3*hz*s.parallel*s.sw['Qg_nC']*1e-9
    high=3*hz*s.parallel*s.sw['Qgmax_nC']*1e-9
    if s.si:
        # Dual rail. Use TI's nominal example bias plus a drain term
        # at the 48 V test current as a separate planning allowance.
        return bank*(V+30.)+15*.0095+V*.0019,high*1.e3
    if s.drivers:
        # Loaded drive losses above the quiescent values are uncertain.
        return 5*(2*bank+3*(.000300+.000520+.000150)),high*1.e3
    return 5*(2*bank+3*(.000460+.000230))+3*2e-9*V*hz,high*1.e3


@dataclass(frozen=True)
class Conditions:
    speed_scale:float=1.
    rr_ratio:float=1.
    worst:bool=False
    qscale:float=1.
    dead_scale:float=1.
    reverse_scale:float=1.


SCENARIOS={
    'nominal':Conditions(),
    'no_extra_rr':Conditions(rr_ratio=0.),
    'reduced_overlap':Conditions(speed_scale=.5,rr_ratio=0.),
    'stress':Conditions(2.,2.,True,1.25,2.,1.2)
}


def losses(s,V,hz,peak,conditions=SCENARIOS['nominal'],angle=None,points=2880):
    """Integrate one hard transition per phase plus unfinished passive commutation.

    Fixed signed phase currents within each period. No ripple credit or
    penalty. The two devices are identical except for the averaged module.
    """
    c=conditions
    td=s.dead_ns*1e-9*c.dead_scale
    need(hz>0 and V>0 and peak>=0 and 2*td*hz<1 and points>0,'Stage operating point')
    need(min(c.speed_scale,c.qscale,c.dead_scale,c.reverse_scale)>0 and c.rr_ratio>=0,'Stage assumptions')
    # Time-equivalent capacitance at 50 V. Include both switches' charge
    # in passive transition time, one switch in hard transition energy.
    q=s.sw['Qoss_nC']*s.parallel*1.e-9*V/50.*c.qscale
    rr=s.sw['Qrr_nC']*s.parallel*1.e-9*c.rr_ratio
    theta=np.arange(points)*math.tau/points if angle is None else np.atleast_1d(angle)
    mag=np.abs(peak*np.cos(theta[:,None]-np.arange(3)*math.tau/3))
    on=mag**2*s.hot(c.worst)*(1.-2*td*hz)
    charge=mag*td
    residual=np.maximum(1.-charge/(2*q),0.)
    caps=V*q*hz*(1.+residual**2)
    overlap=V*mag*s.edge_ns*1.e-9*c.speed_scale*hz
    reverse=(charge+np.maximum(charge-2*q,0.))*s.reverse_V*c.reverse_scale*hz
    # Book a single complete reference event per active hard edge as
    # one scenario. Qrr depends on operating point. Never scale by Id.
    active=np.ones_like(mag) if angle is None and peak else (mag>1.e-8)
    recovery=active*V*rr*hz
    aux,bank=drive(s,V,hz)
    phase=on+caps+overlap+reverse+recovery
    def watts(a):
        return float(a.sum(axis=1).mean())
    total=watts(phase)+aux
    return dict(on_W=watts(on),cap_W=watts(caps),overlap_W=watts(overlap),
                reverse_W=watts(reverse),recovery_W=watts(recovery),gate_W=aux,
                bridge_W=total,max_phase_W=float(phase.mean(axis=0).max()),
                bank_mA=bank,charge_review='exceeds' if s.si and bank>25 else
                'inside_at_10V' if s.si else 'bootstrap',unit100_USD=s.cost())


def budget(s,hz,duty=.95,*,vstart=4.5,minimum=3.8,diode_nC=1.,max_leak=True):
    """Charge removed before refresh. Returns nF effective, not nameplate."""
    need(0<duty<1 and hz>0 and not s.si and vstart>minimum>0 and diode_nC>=0,'Bootstrap assumptions')
    if s.drivers:
        g=s.sw['Qgmax_nC'] if max_leak else s.sw['Qg_nC']
        ma=(9.+.850) if max_leak else (.15+.520)
        loss=g+.5+diode_nC+ma*1.e6*duty/hz
    else:
        g=s.sw['Qgmax_nC'] if max_leak else s.sw['Qg_nC']
        loss=g+2.+(4.5 if max_leak else .23)*1.e6*duty/hz
    return dict(nC=loss,effective_nF=loss/(vstart-minimum),off_us=1.e6*(1-duty)/hz,
                mean_refresh_mA=loss*1.e-6*hz/(1-duty))


def thermal_graph():
    points=read(GRAPH)
    out=[]
    for h in ['no','yes']:
        for k in [50,100]:
            data=[(float(r['A_rms']),float(r['rise_K'])) for r in points
                  if r['heatsink']==h and int(r['kHz'])==k]
            i,t=map(np.asarray,zip(*data))
            need(len(i)==5 and min(np.diff(i))>0 and min(np.diff(t))>0,'EPC curve')
            for load in [20.,30/math.sqrt(2),25.,60/math.sqrt(2)]:
                ok=i[0]<=load<=i[-1]
                out.append(rounded(dict(sink=h,kHz=k,Arms=load,
                    interpolated_K=float(np.interp(load,i,t)) if ok else 'outside',
                    measurement='base' if h=='yes' else 'case')))
    return out


def thermal_prediction():
    """Fit a single slope on each 50 kHz curve. Check only at 100 kHz."""
    s=replace(CHOICES['gan23'],dead_ns=50.)
    for sink in ['no','yes']:
        curve=[r for r in read(GRAPH) if r['heatsink']==sink]
        def watts(r):
            i=float(r['A_rms'])
            return losses(s,48.,int(r['kHz'])*1000.,math.sqrt(2.)*i)['bridge_W']+3*.001*i*i
        train=[r for r in curve if r['kHz']=='50']
        rise=np.array([float(r['rise_K']) for r in train])
        power=np.array(list(map(watts,train)))
        slope=float(power@rise/(power@power))
        for r in curve:
            measured=float(r['rise_K'])
            predicted=watts(r)*slope
            error=predicted-measured
            allowance=max(3.,.1*measured)
            yield rounded(dict(**r,model_W=watts(r),fit_K_W=slope,predicted_K=predicted,
                     error_K=error,tolerance_K=allowance,
                     result='fit' if r in train else
                     'within_screen' if abs(error)<=allowance else 'disagreement'))


def check_analytic():
    # Full sinusoidal cycle, one hard edge per nonzero phase. Compare
    # total conduction, overlap and recovery against their exact means.
    errors=[]
    for name,s in CHOICES.items():
        for hz in [20000,100000]:
            for amps in [.05,2.,30.,60.]:
                p=losses(s,48.,hz,amps)
                r=losses(s,48.,hz,amps,points=23040)
                hand=1.5*amps**2*s.hot()*(1.-2*s.dead_ns*1.e-9*hz)
                need(math.isclose(p['on_W'],hand,rel_tol=1.e-12),'Balanced conduction')
                hard=6/math.pi*48*amps*s.edge_ns*1.e-9*hz
                need(math.isclose(p['overlap_W'],hard,rel_tol=1.e-5),'Voltage overlap')
                rr=3*s.parallel*s.sw['Qrr_nC']*1.e-9*48*hz
                need(math.isclose(p['recovery_W'],rr,rel_tol=1.e-12),'Reference recovery')
                errors.append(abs(p['bridge_W']-r['bridge_W']))
    need(max(errors)<1.e-4,'Refine switching quadrature')
    return max(errors)


def key_cases():
    for job in ['P','arm','H']:
        j=PROF[job]
        for amp in [j['continuous'],j['peak']]:
            for hz in (20000,40000,100000):
                yield job,j['bus'],amp,hz
    for v in (33.6,42.,50.4):
        for i in [30.,60.]:
            yield 'H',v,i,40000


def compare():
    modes=[('running',None),('hold',0.)]
    for tag,s in CHOICES.items():
        for job,v,i,hz in key_cases():
            for mode,th in modes:
                for key,c in SCENARIOS.items():
                    if not s.si and key=='no_extra_rr':
                        continue
                    row=losses(s,v,hz,i,c,angle=th)
                    yield rounded(dict(stage=tag,job=job,V=v,peak_A=i,kHz=hz//1000,
                           motion=mode,estimate=key,**row))


def charge_rows():
    for tag,s in CHOICES.items():
        if s.si:
            continue
        for k in (20,40,100):
            for duty in [.8,.95,.99]:
                for high in [False,True]:
                    vmin=3.8 if s.drivers else 4.
                    r=budget(s,k*1e3,duty,minimum=vmin,max_leak=high)
                    yield rounded(dict(stage=tag,kHz=k,duty=duty,high_leak=int(high),
                                       start_V=4.5,min_V=vmin,**r))


def verify(record=False,local=False):
    sources=read(SOURCES)
    need({r['file'] for r in read(PARTS)}<={r['file'] for r in sources},'Switch without source')
    if local:
        for r in sources:
            path=ROOT/'docs/datasheets/revc'/r['file']
            need(digest(path)==r['sha256'],'Changed source '+r['file'])
    meta=dict(inputs={p.name:digest(p) for p in (PARTS,SOURCES,PRICES,GRAPH,PROFILES,HERE/'stage.py')},
              local_source_checks='Use --local to verify PDF digests',
              angular_convergence_max_W=float(f'{check_analytic():.5g}'),
              costs={tag:[round(s.cost(k),4) for k in (0,1)] for tag,s in CHOICES.items()})
    rows=list(compare())
    need(len(rows)==1008 and len(list(charge_rows()))==54,'Lost comparison')
    save(EVIDENCE/'stage.json',canonical(meta),record)
    save(EVIDENCE/'stage.csv',tab(rows),record)
    save(EVIDENCE/'bootstrap.csv',tab(list(charge_rows())),record)
    save(EVIDENCE/'epc9194.csv',tab(thermal_graph()),record)
    tmp=list(thermal_prediction())
    need(any(r['result']=='disagreement' for r in tmp),'Investigate changed bare board discrepancy')
    save(EVIDENCE/'epc9194-prediction.csv',tab(tmp),record)
    print(len(rows),'power estimates, 54 bootstrap cases,',len(sources) if local else 0,
          'PDFs checked. Part ratings and thermal feasibility remain open.')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true')
    parser.add_argument('--local',action='store_true')
    args=parser.parse_args()
    verify(args.record,args.local)
