"""Independent signed phase-window screen, including the detector's own in-band noise."""
from dataclasses import dataclass,replace,asdict
from functools import lru_cache
from itertools import product
import argparse
import csv
import gzip
import math
from revc import trip_pair as prior
from . import crest_noise as n
from .crest_noise import EVIDENCE,cc,check,np,receipt

INPUTS=[*n.INPUTS,n.__file__,__file__,prior.__file__,prior.trip.__file__,
        'revc/evidence/trip-pair-limits.csv',EVIDENCE/'crest_noise.json',EVIDENCE/'push-fixtures.csv',
        EVIDENCE/'replacement-long.csv.gz',EVIDENCE/'replacement-motions.csv.gz',
        EVIDENCE/'replacement.json','reve/reference/motors.psv']
LIMIT=72.
# Provisional path allowance of 70 mΩ includes hot resistance and joint/lead.
# Reserve K ceiling beyond nominal magnet strength and nonsinusoidal variation.
PARAM={'H':(16.,.088),'D50':(16.,.0372),'D63':(24.,.066),'M83':(9.9,.0996)}
CONFIG={
     'Hhold':('H',8,0.,.55),'Hbase':('H',12,12.,.55),'Hmove':('H',8,24.,.55),
     'Hnom':('H',8,24.,1.),'M83':('M83',8,24.,.55),'M83nom':('M83',8,24.,1.),
     'M83all':('M83',8,32.,.55),'D50':('D50',8,24.,.55),'D63':('D63',8,24.,.55)}
DETECTORS={'standard':(55.,20.,10.7,.005),'fast':(4.5,50.,11.,5.)}
CLOCK=1.e6/60.


@dataclass(frozen=True)
class Assumptions:
    part:str='standard'
    sensor:float=150.
    pickup:float=25.
    width:float=100.
    veto:float=120.
    noise:float=1.
    gain:float=.015
    offset:float=.1765
    legs:float=.003
    ref:float=.002
    bias:float=0.
    def __post_init__(self):
        check(self.part in DETECTORS and 0<self.sensor<=1000 and 0<=self.width<=CLOCK
              and min(self.pickup,self.veto,self.noise,self.gain,self.offset,self.legs,self.ref,self.bias)>=0.,
              'detector scope')


NORMAL=Assumptions()
CONDITIONS={'quiet_math':replace(NORMAL,noise=0.),'expected':NORMAL,
     'lag':replace(NORMAL,sensor=500.),'twice':replace(NORMAL,noise=2.),
     'common':replace(NORMAL,pickup=200.,width=1000.),'wide':replace(NORMAL,width=200.),
     'tight':replace(NORMAL,pickup=5.,gain=.005,offset=.08,legs=.001,ref=.001),
     'worse':replace(NORMAL,sensor=500.,gain=.02,offset=.25,bias=10.,width=200.,noise=2.)}


def slope(motor,gear,speed,scale,span=55.,path=.070):
    L,K=PARAM[motor]
    check(0<scale<=1.5 and gear>=1 and span>0 and path>=0,'winding')
    return ((span+K*gear*abs(speed))*2./3.+path*LIMIT)/(L*scale)


@lru_cache(maxsize=128)
def levels(v):
    # Independent conductance solve, loaded towards either rail.
    offset=2.5
    delay,overdrive,other,leak=DETECTORS[v.part]
    pairs=[]
    for a,b in product(prior.LARGE,prior.SMALL):
        if not .75<=a/(a+b)<=.85:continue
        readings=[]
        for pos in (True,False):
            top,base=(b,a) if pos else (a,b)
            y=[]
            for which in (-1.,1.):
                u=which if pos else -which
                supply=5.*(1.+u*v.ref)
                up=1./(top*(1.-u*v.legs))
                down=1./(base*(1.+u*v.legs))
                volts=(up*supply+u*leak*.001)/(up+down)
                y.append(abs(volts-offset)*1000.)
            readings+=y
        # Preserve C's small extra upper bound on TLV320x bias voltage.
        if v.part=='standard':
            readings=list(prior.thresholds(a,b,v.ref,v.legs))
        pairs.append([a,b,*readings])
    return np.array(pairs).T


def signals(v,width):
    # One bounded interval of pickup in every sliding carrier. Use the
    # fastest filter for peak pickup, slowest for lag.
    slow,od,add,_=DETECTORS[v.part]
    shape=1. if not width else math.expm1(-v.width/(.85*width))/math.expm1(-CLOCK/(.85*width))
    pulse=0. if v.width==0 else v.pickup*shape
    reserve=n.statistics(.85*width)['reserve_A']*v.noise
    err=25.*(reserve+v.offset)+add+pulse+v.bias
    ns=slow+v.sensor+v.veto+1.15*width
    return pulse,reserve,err,ns,od


def frontier(v,rate,width):
    check(rate>0 and width>=0,'limits')
    a,b,p,q,u,w=levels(v)
    pulse,reserve,err,ns,od=signals(v,width)
    fast=25.*(1+v.gain)
    slow=25.*(1-v.gain)
    normal=(np.minimum(p,u)-err)/fast
    last=(np.maximum(q,w)+err+od)/slow+rate*ns*.001
    return normal,last


def row(v,rate,width,j):
    a,b,p,q,u,w=levels(v)[:,j]
    pulse,reserve,err,ns,od=signals(v,width)
    fast=25.*(1+v.gain)
    slow=25.*(1-v.gain)
    early=(min(p,u)-err)/fast
    late=(max(q,w)+err+od)/slow+rate*ns*.001
    return dict(filter_ns=width,pair=int(j),large_k=a,small_k=b,nominal_A=100.*(a-b)/(a+b),
        reserve_A=reserve,interference_mV=pulse,half_mV=err,delay_ns=ns,slope=rate,overdrive=od,
        first=early,last=late,reaching=late-rate*ns*.001,
        plus_E=(p-err)/fast,minus_E=(u-err)/fast,plus_L=(q+err+od)/slow+rate*ns*.001,
        minus_L=(w+err+od)/slow+rate*ns*.001,spare_ns=(72.-late)*1000/rate)


def pick(v,rate):
    best=None;attempts=0
    for w in n.FILTERS:
        first,last=frontier(v,rate,w)
        allowed=np.where(last<=LIMIT)[0]
        if len(allowed):
            attempts+=len(allowed)
            j=allowed[np.argmax(first[allowed])]
            probe=row(v,rate,w,j)
            if best is None or probe['first']>best['first']:best=probe
    return dict(best,candidates=attempts) if best is not None else {}


def crosscheck():
    control=prior.Case(sensor=150.)
    previous=prior.score(control)
    v=CONDITIONS['quiet_math']
    rate=slope(*CONFIG['Hbase'])
    check(abs(previous['rate_A_us']-rate)<1.e-8,'previous slope')
    N,L=frontier(v,rate,100.)
    j=int(np.argmax(np.minimum((N-63.)*25*(1.+v.gain),(LIMIT-L)*25*(1-v.gain))))
    exact=row(v,rate,100.,j)
    check(abs(exact['first']-previous['first_A'])<1.e-10 and
          abs(exact['last']-previous['last_A'])<1.e-10,'C transfer')
    return exact


def grid():
    for name,case in CONFIG.items():
        motor,g,speed,fraction=case
        rate=slope(*case)
        for (label,v),part in product(CONDITIONS.items(),DETECTORS):
            choice=replace(v,part=part)
            q=pick(choice,rate)
            if q:
                yield dict(family=name,motor=motor,gear=g,speed=speed,uH=PARAM[motor][0]*fraction,
                     scenario=label,**asdict(choice),**q)


def tables(filename):
    path=EVIDENCE/(filename+'.csv')
    with (path.open()if path.exists() else gzip.open(str(path)+'.gz','rt'))as fp:
        return list(csv.DictReader(fp))


def portfolio():
    # Require a single signed setting at the largest declared slew in each class.
    peak=pick(NORMAL,slope(*CONFIG['M83all']))
    for section in ('push-fixtures','replacement-long','replacement-motions'):
        for number,v in enumerate(tables(section)):
            if section=='push-fixtures':
                if v['scenario'] not in ('original','nominal','thin','shaped'):continue
                shaft,ratio,omega,L,I=v['motor'],int(v['gear']),float(v['velocity']),float(v['factor_L']),float(v['peak_A'])
                if v['applied']!=v['attempted']:continue
                profile=v['scenario']
            else:
                shaft,ratio,omega,L,I=v.get('motor','M83'),int(v.get('gear',8)),float(v['speed']),.55,float(v['peak'])
                profile=v.get('task',v.get('bank'))
            rate=slope(shaft,ratio,omega,L)
            pick1=hypothesis(shaft,ratio,abs(omega),L)
            shared=row(NORMAL,rate,peak['filter_ns'],peak['pair'])
            yield dict(evidence=section,index=number,motor=shaft,regime=profile,gear=ratio,speed=omega,
                fraction=L,peak=I,service=v.get('normal',v.get('allowed',v.get('correct',''))),
                rate=rate,personal_first=pick1['first'],shared_first=shared['first'],
                shared_last=shared['last'],shared=int(I<shared['first'] and shared['last']<=LIMIT),
                separate=int(I<pick1['first']))


@lru_cache(maxsize=None)
def hypothesis(m,g,v,fraction):
    return pick(NORMAL,slope(m,g,v,fraction))


def run(record=False):
    proof=crosscheck()
    cases=list(grid())
    check(len(cases)==len(CONFIG)*len(CONDITIONS)*2,'missing design')
    panel=list(portfolio())
    # If relying on OC alone, to spend no more than 72 A the latest
    # 120% trigger plus detection, fixed logic and veto must still fit.
    for case in cases:
        rate=case['slope']
        level=(LIMIT-.001*rate*(250.+case['veto']))/(1.2*1.1)
        case.update(direct_nominal=level,direct_first=.9*level)
    files=cc.write('crest',[('settings',cases,False),('jobs',panel,True)],record)
    receipt('crest',INPUTS,dict(cases=len(cases),jobs=len(panel),C=proof),record,files)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
