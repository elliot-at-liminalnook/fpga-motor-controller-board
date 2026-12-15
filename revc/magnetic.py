"""Reverse the roles of the two kinds of current sensor on the heavy drive."""
import argparse
import csv
from dataclasses import replace,dataclass
import math
from . import frontend as f,joined as j,quiet,extrema
from .baseline import rounded,save,tab
from .held import EVIDENCE,HERE,need,digest,data_hash,canonical

SOURCE=EVIDENCE/'hall-response.csv'
EXTRA=(*j.EXTRA,'m4/magnetic.hpp')
# Keep fixed timing independent from which observed response is closer.
OPTIONS={'6fixed':(6,2068),'6fast':(6,2080),'6slow':(6,2060),
         '7':(7,1680),'12':(12,2016),'14':(14,2016),'15':(15,2016),
         '20':(20,2016),'20early':(20,2436),'14early':(14,2616)}
# 12 groups divide 2100 into 175-clock intervals, giving half-tick rounding.
# The hardware timing hypothesis uses equal inter-group spacings.

def characteristic(which):
    with SOURCE.open() as fd:
        x=next(r for r in csv.DictReader(fd) if r['model']==which)
    return tuple(float(x[k]) for k in ('first_ns','second_ns','shelf_kHz','lift'))


class Hall(f.Test):
    @property
    def primary_limit(self):return f.HALL_LIMIT[self.run.motor]


@dataclass(frozen=True)
class Trial(j.Trial):
    model:str='tone'
    pulse:float=0.
    width:float=200.

    def line(self):
        need(self.analog.run.motor=='H' and self.model in ('tone','step') and self.width>0.,
             'Unsupported magnetic path')
        return super().line().strip()+' '+' '.join(map(str,(*characteristic(self.model),
                                                    self.pulse,self.width)))+'\n'

    def read(self,lines):
        result=super().read(lines)
        name,inside,suppressed,n,held,disturbed,count=next(lines).split()
        r=self.analog.run
        need(name==self.name and int(n)==2*r.n*r.frames and int(inside)<=int(n)
             and result['during']==0,'Magnetic readings')
        a,b,g,h=characteristic(self.model)
        return rounded(dict(**result,model=self.model,fast_ns=a,second_ns=b,shelf_kHz=g,lift=h,
                    pulse_mV=self.pulse,decay_ns=self.width,disturbance_A=float(disturbed),
                    perturbed=int(count),check_during=int(inside),check_skipped=int(suppressed),
                    check_samples=int(n),check_held_A=float(held),check_inductance_nH=self.analog.other_nH,
                    check_ratio=self.analog.other_tune,primary_gain=self.analog.gain,
                    rms_A=self.analog.sigmas()[0],check_rms_A=self.analog.sigmas()[1]))


def setup(opt,model,kind,speed,angle,tag,delta=0.,offset=0.,nH=0.,tune=0.,seed=645851,pulse=0.,
          width=200.,level=1.,test='ok',steps=1):
    n,shift=OPTIONS[opt]
    label=f'{tag}_{opt}_{model}_{kind}_{speed}_{angle}'
    x=f.drive('H',label,3,kind,'spread',speed,angle,steps=steps)
    x=replace(x,n=n,shift=shift,lag=190.,test=test)
    a,b,g,h=characteristic(model)
    # White noise referred to input, integrated through two first-order
    # poles. Include the full high-frequency shelf as a cautious estimate.
    r=f.SHUNT['H']
    multiplier=level*130.e-6*r/39.e-9*math.sqrt(x.lag/(a+b))*(1+h)
    t=Hall(x,mode=0,other_nH=nH,other_tune=tune,conductor=.0007,
              noise=multiplier,witness=level,adc=.5*level,other_lag=f.AMP,
              other_density=39.e-9/r,other_limit=2.30/(r*50.),gain=1.+delta,offset=offset,seed=seed)
    expected=level*(1+h)*130.e-6/math.sqrt((a+b)*4.e-9)
    need(abs(t.sigmas()[0]-expected)<1.e-10,'Magnetic noise')
    return Trial(t,model=model,pulse=pulse,width=width)


def run(tests,tag,recipe=()):
    rows,info=j.execute(tests,tag,main='magnetic.cpp',extra=EXTRA,
                        recipe=(*recipe,'magnetic.py','joined.py'))
    info.update(response=digest(SOURCE))
    return rows,info


def screen():
    for key in OPTIONS:
        for model in ('tone','step'):
            for k in ('zero','pos','neg','work'):
                for speed in (0.,1.,2.,3.,4.):
                    yield setup(key,model,k,speed,38.,'screen')


def summary(rows):
    for name in OPTIONS:
        for model in ('tone','step'):
            label=f'screen_{name}_{model}_'
            group=[r for r in rows if r['label'].startswith(label)]
            need(len(group)==20,'Screen coverage')
            slow=[r for r in group if abs(r['speed_rad_s'])<31.]
            def worst(part,small):
                pool=[abs(r['error_A']) for r in part if (r['command_A']<1.)==small and r['stop']==-1]
                return 1000.*max(pool) if pool else ''
            yield rounded(dict(trigger=name,model=model,misses=sum(r['grade']!='mean-in' for r in group),
                regular_misses=sum(r['grade']!='mean-in' for r in slow),stops=sum(r['stop']>=0 for r in group),
                early=sum(r['early_busy'] for r in group),spare=min(r['spare_busy'] for r in group),
                regular_small_mA=worst(slow,True),max_small_mA=worst(group,True),work_mA=worst(group,False),
                wrong=sum(r['wrong_direction'] for r in group),
                largest_rms_mA=max(r['ripple_A']*1.e3 for r in group if r['command_A']<=.05)))


def verify(record=False):
    tests=list(screen())
    rows,info=run(tests,'magnetic')
    results=list(summary(rows))
    print(tab(results))
    need(len(tests)==400 and len(results)==20,'Magnetic schedule coverage')
    by={(r['trigger'],r['model']):r for r in results}
    for method,other in (('tone','step'),('step','tone')):
        check='6slow' if method=='tone' else '6fast'
        # The corrected time interpolation exposed a fast-mode miss on
        # zero demand at 47.74 rad/s. Preserve the miss in the regression.
        need(by[check,method]['misses']==(1 if method=='step' else 0) and
             by[check,method]['regular_misses']==0 and by[check,other]['wrong']>0 and
             by['7',method]['misses']==by['20early',method]['misses']==0,'Hall sensitivity')
        need(by['20',method]['spare']<0 and by['20early',method]['spare']>300 and
             by['14early',method]['spare']>500,'Converter timing moved')
    charts={'magnetic':rows,'magnetic-screen':results}
    info.update(reports={k:data_hash(tab(z).encode()) for k,z in charts.items()})
    for key,z in charts.items():save(EVIDENCE/(key+'.csv'),tab(z),record)
    save(EVIDENCE/'magnetic.json',canonical(info),record)


if __name__=='__main__':
    options=argparse.ArgumentParser(description=__doc__)
    options.add_argument('--record',action='store_true')
    verify(options.parse_args().record)
