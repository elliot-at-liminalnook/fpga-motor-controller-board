"""Independent DC current as a check on a common phase measurement fault."""
from dataclasses import dataclass
from statistics import fmean
import argparse
import math
from . import integrated as i,advance,ranges,drive
from .held import EVIDENCE,WORK,HERE,need,canonical,digest,data_hash
from .baseline import save,tab,rounded

SPEC=drive.Power('balance',3)
START=140
FRAMES=301
PERIOD=50.e-6
WIDTHS=(4,20)
FREQUENCY=60000
# A design target for the meter, not accuracy guaranteed by a component.
GAIN=.01
ZERO=.0005
# Include a second comparable error for the primary estimate. Check this
# allowance against current ripple and model discrepancy on healthy windows.
LINK=.00047
DV=.1
KEYS='dc estimate physical amplitude error gated'.split()


@dataclass(frozen=True)
class Case:
    motor:str
    label:str
    request:float
    speed:float
    b_fraction:float=-1.
    scale:float=1.
    both:bool=False
    direction_b:float=-1.
    angle:float=7.
    shape:int=0
    steps:int=1
    drift:float=0.

    @property
    def tag(self):return self.motor+'_'+self.label
    @property
    def rig(self):
        return ranges.Rig(self.motor,steps=self.steps,factor=1.+self.drift,
                          bias=self.drift*.1*ranges.PROF[self.motor]['span'])

    @property
    def fault(self):return self.scale!=1.

    def line(self):
        p=self.rig.params()
        need(0<self.scale<=1.5 and self.shape in (0,1) and abs(self.drift)<=.005,
             'Meter input range')
        a=advance.coefficient(p['Kt'],p['volts'])
        row=(self.tag,self.rig.line(SPEC),self.angle,FRAMES,a,self.speed,self.speed*self.direction_b,
             self.request,self.request*self.b_fraction,self.scale,self.scale if self.both else 1.,
             START,self.shape)
        return ' '.join(map(str,row))+'\n'

    def cap(self):
        p=self.rig.params()
        return 3*FREQUENCY*p['nF']*1e-9*p['volts']


def cases():
    for m in ('P','arm','H'):
        d=ranges.PROF[m]
        q=d['continuous']
        speed=d['speed']
        for name,amps,vel in [('zero',0.,0.),('drag',0.,speed),('tiny',ranges.TINY[m],speed),
                              ('rest',q,0.),('move',q,speed),('peak',d['peak'],speed),
                              ('negative',-q,speed)]:
            yield Case(m,name,amps,vel)
        yield Case(m,'reverse',q,speed,shape=1)
        yield Case(m,'drift',q,speed,drift=.005,angle=48.)
        yield Case(m,'drift_back',q,speed,drift=-.005,angle=79.,shape=1)
        for label,amps,w in [('small',q*.125,0.),('still',q/2,0.),('run',q/2,speed),
                             ('oppose',-q/2,speed),('tiny_gain',ranges.TINY[m],speed)]:
            yield Case(m,label,amps,w,scale=.5)
        yield Case(m,'smaller',q*.5,speed,scale=.8)
        yield Case(m,'larger',q*.5,speed,scale=1.25)
        # Both axes have the same faulty reference. B is externally driven.
        yield Case(m,'combined',q*.5,speed,scale=.5,both=True)
        yield Case(m,'mixed',q*.5,speed,scale=.5,both=True,direction_b=1.)
        yield Case(m,'brake',q*.5,3*speed,scale=.5,both=True,direction_b=1.)
    yield Case('H','cancel',15.,12.,scale=.5,both=True,direction_b=1.5)
    yield Case('H','cancel_control',15.,12.,direction_b=1.5)
    yield Case('H','power_back',-15.,36.,scale=.5)
    yield Case('H','power_back_control',-15.,36.)
    for angle in (0.,30.,60.,90.):
        yield Case('H',f'rest{int(angle)}',15.,0.,scale=.5,angle=angle)
    yield Case('H','fine',15.,12.,scale=.5,steps=4)
    yield Case('H','fine_hold',15.,0.,scale=.5,steps=4)


def read(batch,raw):
    lines=iter(raw.splitlines())
    traces={}
    for c in batch:
        frames=[]
        for j in range(1,FRAMES):
            label,index,live,fail,*data=next(lines).split()
            need(label==c.tag and int(index)==j and len(data)==12,'Out of order meter data')
            items=[dict(zip(KEYS,map(float,data[h:h+6]),strict=True)) for h in (0,6)]
            frames.append((int(live),int(fail),*items))
        need(c.tag not in traces,'Duplicate meter experiment')
        traces[c.tag]=frames
    need(next(lines,None) is None,'Excess rows')
    return traces


def run(batch):
    inp=''.join(a.line() for a in batch)
    raw,info=ranges.execute('meter','tools/balance.cpp',inp,extra=('plant/witness.hpp',),
                             rtl=i.logic(True),spec=SPEC,timeout=max(500,len(batch)*12))
    out=WORK/'balance'
    out.mkdir(exist_ok=True)
    (out/'instants.txt').write_text(raw)
    return read(batch,raw),info


def interval(real,estimate,span,n,charge,seconds,at_link):
    # Center, lower and upper residual at the three possible test inputs.
    # The bus reading can differ from the bridge current by the net change
    # in stored charge plus the independent meter's gain and offset error.
    extra=n*LINK*DV/seconds if at_link else 0.
    zero=ZERO*span*n
    sensor_error=GAIN*(abs(real)+extra)+zero+extra
    # The detector must be implementable from the observations, without
    # access to real current. The primary allowance is per motor, before
    # summing. The meter error uses only the signed measured total.
    prediction=sum(estimate)
    primary=GAIN*sum(map(abs,estimate))+zero
    def limits(z):
        tol=primary+(GAIN*abs(z)+zero)/(1.-GAIN)+extra
        delta=z-prediction
        return delta-tol-charge, -delta-tol
    up,down=limits(real)
    # Both inequalities are monotonic in measured current. Find the
    # largest margin that survives the full range of independent errors.
    lower=limits(real-sensor_error)[0]
    upper=limits(real+sensor_error)[1]
    possible_up=limits(real+sensor_error)[0]
    possible_down=limits(real-sensor_error)[1]
    return ((up,down),(lower,upper),(possible_up,possible_down))


def score(c,frames,width,mode):
    n=2 if mode!='separate' else 1
    dt=PERIOD*width
    channels=range(2,2+n)
    charge=c.cap()*n
    span=c.rig.p['span']
    largest_healthy=-math.inf
    peak_divergence=-math.inf
    peak_meter=0.
    first=['','','']
    after=[]
    live=next((j for j,r in enumerate(frames,1) if j>=START and r[0]!=3),0)
    # Slide each window one frame at a time. Two non-overlapping windows
    # must agree on direction. Discard comparisons spanning a digital stop.
    checks={}
    for end in range(width+10,FRAMES):
        subset=frames[end-width:end]
        if any(r[0]!=3 for r in subset):
            continue
        def values(k):return [fmean(r[h][k] for r in subset) for h in channels]
        real=sum(values('dc'))
        estimate=values('estimate')
        physical=sum(values('physical'))
        delta=real-sum(estimate)
        margins=interval(real,estimate,span,n,charge,dt,mode=='remote')
        checks[end]=margins
        prior=checks.get(end-width)
        if prior is None:continue
        match=[max(min(up,prev_up),min(down,prev_down))
               for (up,down),(prev_up,prev_down) in zip(margins,prior,strict=True)]
        if end<START or not c.fault:
            largest_healthy=max(largest_healthy,match[2])
        if end<START+2*width or not c.fault:continue
        elapsed=(end+1680/1800.-START)*PERIOD*1000
        for k,z in enumerate(match):
            if z>0 and first[k]=='':first[k]=elapsed
        peak_divergence=max(peak_divergence,match[1])
        peak_meter=max(peak_meter,abs(real))
        after.append((real,sum(estimate),delta,real-physical))
    need(math.isfinite(largest_healthy),'No eligible reference interval')
    def mean(j):return fmean(row[j] for row in after[-20:]) if after else ''
    return rounded(dict(case=c.tag,motor=c.motor,test=c.label,scope=mode,width_us=width*50,
        command_A=c.request,speed_rad_s=c.speed,scale_a=c.scale,scale_b=c.scale if c.both else 1.,
        direction_b=c.direction_b,live_until_frame=live,healthy_margin_A=largest_healthy,
        current_check_stop=int(any(x[1] for x in frames)),
        nominal_ms=first[0],all_meter_errors_ms=first[1],some_meter_errors_ms=first[2],
        post_checks=len(after),peak_robust_margin_A=peak_divergence if after else '',
        peak_dc_A=peak_meter if after else '',mean_dc_A=mean(0),prediction_A=mean(1),
        gap_A=mean(2),using_true_phase_gap_A=mean(3),charging_allowance_A=charge,
        storage_allowance_A=n*LINK*DV/dt if mode=='remote' else 0.))


def summarize(batch,traces):
    return [score(c,traces[c.tag],width,mode) for c in batch
            for width in WIDTHS for mode in ('separate','shared','remote')]


def validate(rows):
    by={(r['case'],r['scope'],r['width_us']):r for r in rows}
    need(len(by)==len(rows)==len(list(cases()))*6,'Incomplete meter comparison')
    # A 30 A rotating vector, 39 mOhm winding plus 1 mOhm harness,
    # 0.5 mOhm shunt and 1.23 mOhm switches. The approximation assumes
    # three complete pole charges per carrier cycle, ignoring ripple.
    heat=1.5*.04173*30**2
    q=3*60000*3.6e-9*48
    for key,w in [('H_still',0.),('H_run',12.),('H_oppose',-12.)]:
        target=(heat+.08*8*30*w)/48+q
        result=by[key,'separate',1000]
        need(abs(target-result['mean_dc_A'])<.02,'DC charge balance '+key)
        need(result['all_meter_errors_ms']!='','Gross gain escape '+key)
    pair=by['H_cancel','shared',1000]
    target=(2*heat+.08*8*30*(12-18))/48+2*q
    need(abs(pair['mean_dc_A']-target)<.02,'Cancellation balance')
    for n in (200,1000):
        need(by['H_cancel','shared',n]['nominal_ms']=='' and
             by['H_cancel','separate',n]['all_meter_errors_ms']!='','Cancellation counterexample')
        need(by['H_small','separate',n]['all_meter_errors_ms']=='','Inspect low hold blind region')
    for ref,fine in [('H_still','H_fine_hold'),('H_run','H_fine')]:
        need(abs(by[ref,'separate',1000]['gap_A']-by[fine,'separate',1000]['gap_A'])<.002,
             'Refine meter average')
    need(all(r['healthy_margin_A']<=0 and r['live_until_frame']==0 for r in rows),
         'Unexpected modeled nuisance or independent interruption')


def verify(record=False):
    batch=list(cases())
    traces,info=run(batch)
    rows=summarize(batch,traces)
    for mode in ('separate','shared','remote'):
        for width in WIDTHS:
            group=[r for r in rows if r['scope']==mode and r['width_us']==width*50]
            print(mode,width,'false stop possible',sum(r['healthy_margin_A']>0 for r in group),
                  'detected',sum(r['all_meter_errors_ms']!='' for r in group),
                  'nominal',sum(r['nominal_ms']!='' for r in group),
                  'cases with earlier stops',sum(bool(r['live_until_frame']) for r in group))
    validate(rows)
    table=tab(rows)
    info.update(script=digest(HERE/'balance.py'),record=data_hash(table.encode()),
                assumed_gain_error=GAIN,offset_fraction=ZERO,link_F=LINK,uncertain_delta_V=DV)
    save(EVIDENCE/'phase-power.csv',table,record)
    save(EVIDENCE/'phase-power.json',canonical(info),record)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    verify(ap.parse_args().record)
