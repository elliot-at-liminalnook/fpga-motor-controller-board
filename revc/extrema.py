"""Estimate a timing correction from a shunt step response, before motion."""
from dataclasses import dataclass,replace
import argparse
import math
from scipy.optimize import brentq
from . import joined as j,frontend as f
from .held import HERE,EVIDENCE,need,digest,data_hash,canonical
from .baseline import save,tab,rounded

# All response times below are in ns. One heavy carrier uses exactly 2800
# processor ticks. The model opens at command plus propagation delay and
# closes a further 10 processor ticks later.
PERIOD=1.e6/60.
CENTER=14.+5.e3/168.
ADC=1.e3/42.


def weight(tau,t,period):
    # At 50% duty each carrier extremum is a quarter period from a
    # transition. Differentiate the periodic pole output against duty.
    q=period/(4.*tau)
    # q/sinh(q)*exp(-t/tau), written to avoid overflow for a fast pole
    return 2.*q*math.exp(-q-t/tau)/(-math.expm1(-2.*q))


def slope(t,zero,pole,amp=f.AMP,period=PERIOD):
    """Derivative of average indicated ripple vs duty divided by bus/L."""
    need(zero>=0. and pole>=0. and amp>0. and abs(t)<period/4.,'Bad transfer')
    def one(u):
        if u==0.:return 0.
        return u*(1.-weight(u,t,period))
    # i_measured / i = (1+s*zero) / [(1+s*pole)*(1+s*amp)].
    if zero==pole:return one(amp)-t
    if abs(amp-pole)<=amp*1.e-7:
        # The removable singularity is a derivative of one(u).
        q=period/(4.*amp)
        derivative=1.-weight(amp,t,period)*(q/math.tanh(q)+t/amp)
        return one(amp)+(amp-zero)*derivative-t
    return (one(pole)*(zero-pole)+one(amp)*(amp-zero))/(amp-pole)-t


def offset(zero,pole,amp=f.AMP,period=PERIOD):
    # The root nearest to the nominal delay matters. Ignore solutions
    # near a switch which violate the quiet-interval assumption.
    centers=[x*period/128 for x in range(-16,17)]
    y=[slope(t,zero,pole,amp,period) for t in centers]
    roots=[brentq(slope,a,b,args=(zero,pole,amp,period))
           for a,b,lo,hi in zip(centers,centers[1:],y,y[1:]) if lo>=0>=hi]
    need(roots,'No stationary sample pair near center')
    return min(roots,key=lambda x:abs(x-amp))


@dataclass(frozen=True)
class Filter:
    nH:float
    ratio:float
    bias:float=0.
    lag:float=f.AMP

    @property
    def zero(self):return self.nH/.0005

    @property
    def pole(self):return self.zero*self.ratio

    def timing(self,mode):
        # bias denotes a relative error in the inferred zero time, with
        # the fitted filter pole and amplifier lag otherwise known.
        estimated=self.zero*(1.+self.bias)
        if mode=='fixed':return 8
        if mode=='direct':shift=self.lag+self.pole-estimated
        elif mode=='periodic':shift=offset(estimated,self.pole,self.lag)
        else:raise ValueError(mode)
        return round((shift+CENTER)/ADC)

    def at(self,k,speed,angle,tag,mode,steps=1):
        t=j.setup('H',3,self.timing(mode),k,speed,angle,tag)
        return j.Trial(replace(t,run=replace(t.run,lag=self.lag,steps=steps),
                               nH=self.nH,tune=self.ratio))


def trials():
    for x in (.10,.25,.50,1.,2.90):
        for m in (.8,.95,1.05,1.2):
            cfg=Filter(x,m)
            for label in ('fixed','direct','periodic'):
                for v in (1.,2.,3.):
                    yield cfg.at('zero',v,38.,f'screen_{x}_{m}_{label}',label)
    for x in (.10,.50,1.,2.90):
        for m in (.8,1.2):
            for delta in (-.05,0.,.05):
                cfg=Filter(x,m,delta)
                for v,angle in ((-1.,255.),(2.5,205.),(4.,45.)):
                    for k in ('pos','neg','work'):
                        yield cfg.at(k,v,angle,f'test_{x}_{m}_{delta}','periodic')
    for x,m in ((.5,.8),(1.,1.2),(2.9,.8)):
        cfg=Filter(x,m)
        for v in (-1.,2.5):
            for steps in (1,4):
                yield cfg.at('neg',v,17.,f'step{steps}_{x}_{m}','periodic',steps)


def groups(rows):
    for name in ('screen','test'):
        for method in (('fixed','direct','periodic') if name=='screen' else ('-.05','0','.05')):
            for x in (.1,.25,.5,1.,2.9):
                if x==.25 and name=='test':continue
                def match(a):
                    label=a['label'].split('_')
                    return (label[0]==name and a['signal_nH']==x and
                            (label[3]==method if name=='screen' else float(label[3])==float(method)))
                part=[r for r in rows if match(r)]
                need(len(part)==(12 if name=='screen' else 18),'Offset coverage')
                small=[abs(r['error_A'])*1000 for r in part if abs(r['command_A'])<=.05 and r['stop']==-1]
                normal=[r for r in part if abs(r['speed_rad_s'])<32.]
                yield rounded(dict(subset=name,rule=method,transfer_nH=x,cases=len(part),
                    min_tick=min((2100-r['shift'])//4 for r in part),
                    max_tick=max((2100-r['shift'])//4 for r in part),max_mA=max(small) if small else '',
                    misses=sum(r['grade']!='mean-in' for r in part),normal_cases=len(normal),
                    normal_misses=sum(r['grade']!='mean-in' for r in normal),
                    backward=sum(r['wrong_direction'] for r in part),stops=sum(r['stop']>=0 for r in part),
                    reserve=min(r['spare_busy'] for r in part)))


def verify(record=False):
    raw=list(trials())
    detail,info=j.execute(raw,'extrema',recipe=('extrema.py','joined.py'))
    report=list(groups(detail))
    print(tab(report),flush=True)
    steps=[]
    by={r['case']:r for r in detail}
    for k,r in by.items():
        if 'step1_' not in k:continue
        w=by[k.replace('step1_','step4_')]
        steps.append(rounded(dict(case=k,base=r['grade'],fine=w['grade'],
                     delta_mA=(w['mean_A']-r['mean_A'])*1000.,delta_peak_A=w['peak_A']-r['peak_A'])))
    print(tab(steps),flush=True)
    need(len(raw)==408 and len(steps)==6 and len(report)==27,'Extrema cases')
    def count(rule,field='misses'):
        return sum(r[field] for r in report if r['rule']==rule)
    need(count('fixed')==40 and count('direct')==26 and count('periodic')==6 and
         count('periodic','normal_misses')==1 and count('0')>12 and count('.05','backward')>0,
         'Timing challenge changed')
    need(all(x['base']==x['fine'] and abs(x['delta_mA'])<3. and abs(x['delta_peak_A'])<.001
             for x in steps),'Timing convergence')
    tables={'extrema':detail,'extrema-groups':report,'extrema-steps':steps}
    info.update(reports={k:data_hash(tab(rows).encode()) for k,rows in tables.items()})
    for name,rows in tables.items():save(EVIDENCE/(name+'.csv'),tab(rows),record)
    save(EVIDENCE/'extrema.json',canonical(info),record)


if __name__=='__main__':
    arguments=argparse.ArgumentParser(description=__doc__)
    arguments.add_argument('--record',action='store_true')
    verify(arguments.parse_args().record)
