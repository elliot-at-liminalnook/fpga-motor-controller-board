"""Find time for input validation without hiding small-current errors.

Force a controlled speed history, observe the true winding, and charge
both emulated tasks on the same sensor data. This is an estimated schedule.
"""
import argparse
from contextlib import contextmanager
from dataclasses import dataclass,replace
from itertools import product
import math
import numpy as np
from . import arm_capture as link
from .held import HERE,EVIDENCE,digest,data_hash,canonical,need
from .baseline import rounded,tab,save

dc,arm,bench=link.dc,link.arm,link.bench
ROUTES={'H':(12,12.,.050,20.),'arm':(8,8.,.025,10.),'P':(10,2.,.005,2.)}
STUDY={'late7':(7,1680),'early7':(7,2080),'first7':(7,2480),
       'middle6':(6,2068),'slow6':(6,2064)}
WINDOW=1000


@dataclass(frozen=True)
class Run(dc.Run):
    fraction:int=0
    delta_ns:float=0.
    seed:int=645851
    path:str='full'
    state:str='trimmed'
    hold:int=1
    stray:float=0.
    tune:float=0.
    design:str='middle6'
    block:str='training'

    @property
    def label(self):return self.name

    def line(self):
        v=super().line().split()
        c=self.case
        need(self.fraction in (-2,-1,0,1,2) and abs(self.delta_ns)<=10. and self.path in link.MODES
             and c.feed==2 and c.motor in ROUTES and c.n in (6,7) and self.hold in (0,1,2)
             and c.lag>0. and self.stray>=0. and 0.<=self.tune<=2.,'Timing case')
        setup=link.joined.setup(c.motor,3,8 if c.motor=='H' else 'spread','zero',0.,0.,
                                'observed',self.state,self.seed)
        # Noise and conversion scale follow the actual channel bandwidth.
        setup=replace(setup,run=replace(setup.run,lag=c.lag),mode=self.hold,
                      nH=self.stray,tune=self.tune)
        other=link.joined.Trial(setup).line().split()
        need(len(other)==65 and v[20]==other[20] and all(v[i]==other[i] for i in (9,11,17,18,19,22,32)),
             'Supply fixture mismatch')
        if self.path=='full':
            # The selected finger shunt differs from the baseline. Keep
            # the total series resistance unchanged when splitting it out.
            v[15]=str(float(v[15])+float(v[16])-float(other[16]))
            v[16]=other[16]
        # Shift the entire switching train w.r.t. the 42 MHz ADC clock.
        # A separate offset probes how far propagation delay may move.
        delay=float(v[20])+self.fraction*1.e9/168.e6+self.delta_ns
        need(0.<=delay<=65.,'Switch timing')
        v[20]=str(delay)
        mode=link.MODES.index(self.path)
        return ' '.join(v+[str(mode),'0','0']+other[38 if mode==2 else -6:])+'\n'


def experiment(label,motor,design,speed=0.,request=0.,angle=41.,supply=37.8,L=None,
               lag=None,steps=1,frames=1600,window=WINDOW,**kwargs):
    need(motor in ROUTES and design in STUDY and 20<=window<=frames-150 and steps in (1,2,4)
         and len(label.split())==1 and label.strip()==label,'Stimulus')
    n,shift=STUDY[design]
    g=ROUTES[motor][0]
    if lag is None:lag=link.joined.f.AMP
    r=dc.ref.Run(motor,label,request=request,speed=speed,n=n,shift=shift,feed=2,lag=lag,
                 angle=angle,frames=frames,tail_n=window,steps=steps)
    return Run(r,g,supply,wire=arm.extra('region',motor),inductance=L,
               span=8.8 if motor=='P' else None,design=design,**kwargs)


@contextmanager
def fixture(enforce='change'):
    with dc.build('sample_time.cpp',link.EXTRA) as (wd,tool,base):
        core=bench.guard(wd,tool,enforce)
        collector=link.acquired.compile_collector(wd,tool,'m4/assemble.c')
        (wd/'collect.cost').write_text(link.earlier.table(tool('objdump','-d','collect.o')))
        collector['timing']=digest(wd/'collect.cost')
        tool(*dc.m4run.CXX,'m4/sample_time.cpp','-l:libunicorn.so.2','-o','simulation')
        adapted={p:digest(wd/p) for p in base['sources'] if digest(wd/p)!=digest(HERE/p)}
        yield wd,tool,dict(core=core,collector=collector,base=base,inputs=adapted)


def evaluate(r,t,a):
    row=dc.evaluate(r,t)
    c=r.case
    tail=slice(-c.tail_n,None)
    need(row['scored']==c.tail_n and a['total']==c.frames and
         a['last']==8400-4200//c.n-c.shift and a['midpoint']==round(4200-c.shift-c.lag*.168) and
         a['samples']==(3*c.frames*c.n if r.path=='full' else 0.) and
         row['busy_left']-204>=a['spare'] and a['usual']>=a['spare'] and
         (a['spare']<0.)==(a['late']>=0.),'Invalid sampling audit')
    # Cross-check the average on the requested interval even if disabled.
    control=np.array(t['request_uA'])[tail]
    need(np.all(control==round(c.request*1.e6)) and
         abs(1000.*(math.fsum(t['q'][tail])/c.tail_n-c.request)-row['mean_error_mA'])<.001,
         'Changed electrical task')
    lag=t['sensed'][tail]-t['q'][tail]
    return rounded(dict(**row,group=r.block,profile=r.design,phase_ticks=r.fraction,
        extra_ns=r.delta_ns,effective_ns=float(r.line().split()[20]),hold=r.hold,path=r.path,
        seed=r.seed,calibration=r.state,stray_nH=r.stray,tune=r.tune,
        sensor_bias_mA=float(lag.mean()*1000.),sensor_rms_mA=float(np.sqrt(np.mean(lag*lag))*1000.),
        order_error=int(abs(c.request)>0. and row['mean_A']*c.request<=0.),
        **{'adc_'+k:v for k,v in a.items()}))


def run(wd,tool,items,logs):
    results=[]
    for i in range(0,len(items),8):
        batch=items[i:i+8]
        signals,log=dc.packet(tool,wd,batch)
        audit,log['stream']=bench.extras(wd,'readout.log',link.AUDIT,batch)
        logs.append(dict(**log,names=[t.name for t in batch]))
        results.extend(evaluate(*x) for x in zip(batch,signals,audit,strict=True))
        print('Scored',len(results),'of',len(items),flush=True)
    return results

BASE={'H':('middle6',0),'P':('late7',0),'arm':('late7',0)}
NEXT={'H':('middle6',2),'P':('slow6',0),'arm':('slow6',0)}
JOBS=(('H',8.8),('H',16.),('arm',100.),('P',900.))


def training():
    i=0
    for speed,j in product((12.,24.,-24.),range(-2,3)):
        yield experiment(f'scan{i}','H','middle6',speed=speed,fraction=j,L=8.8,
                         frames=1000,window=800)
        i+=1
    for job,d,v in product(('P','arm'),STUDY,(0.,1.,-1.,2.)):
        yield experiment(f'scan{i}',job,d,speed=v*ROUTES[job][1],frames=1000,window=800)
        i+=1


def comparison():
    # Reserve angle, noise, very low supply and nonzero commands for tests
    # after choosing the proposed timing. No best-of-repeat selection.
    for j,((m,L),v,s,k) in enumerate(product(JOBS,(26.1,37.8),(0.,1.,-1.,2.,-2.),(-1,0,1))):
        for name,group in [('original',BASE),('candidate',NEXT)]:
            shape,phase=group[m]
            yield experiment(f'{name}{j}',m,shape,speed=s*ROUTES[m][1],
                         request=ROUTES[m][2]*k,angle=(131.+j*107.)%360.,supply=v,L=L,
                         fraction=phase,seed=5129843+j*7919,block=name)


def challenges():
    # Change one hypothesis at a time without moving any other input
    # including the pseudo-random sequence. The challenge set is distinct
    # from the five-phase timing scan and from the matched comparison.
    scale=link.joined.f.AMP
    changes={
        'reference':{},'faster':dict(lag=.8*scale),'slower':dict(lag=1.2*scale),
        'lead10':dict(delta_ns=-10.),'late10':dict(delta_ns=10.),
        'state':dict(hold=2),'plain_sensor':dict(hold=0),'warm':dict(state='drift60'),
        'initial':dict(state='initial'),'point1':dict(stray=.1),'point4':dict(stray=.4),
        'matched':dict(stray=.4,tune=1.),'reduced':dict(steps=2)}
    for ii,((m,L),ratio) in enumerate(product(JOBS,(1.,2.))):
        timing,phase=NEXT[m]
        for kind,params in changes.items():
            yield experiment(f'{kind}{ii}',m,timing,speed=ratio*ROUTES[m][1],angle=173.,
                         fraction=phase,L=L,seed=19485416+ii,block=kind,**params)


def working():
    # At higher current the hold window can overlap an otherwise quiet
    # sample. Score the applied current even if the average masks ripple.
    for j,((m,L),s,k) in enumerate(product(JOBS,(0.,1.,-1.),(1.,-1.))):
        a={'P':1.,'arm':10.,'H':20.}[m]*k
        for name,group in [('baseline_work',BASE),('candidate_work',NEXT)]:
            timing,phase=group[m]
            yield experiment(f'{name}{j}',m,timing,speed=s*ROUTES[m][1],request=a,
                       angle=(193.+71.*j)%360.,supply=26.1,L=L,fraction=phase,seed=2032583+j,block=name)


def testset():return [*training(),*comparison(),*challenges(),*working()]


def summary(rows):
    for block,m in product(('original','candidate','baseline_work','candidate_work'),ROUTES):
        r=[x for x in rows if x['group']==block and x['job']==m]
        need(len(r)==(6 if block.endswith('_work') else 30)*(1+(m=='H')),'Wrong count')
        worst=max(r,key=lambda a:abs(a['mean_error_mA']))
        served=[x for x in r if x['first_stop']<0 and x['analog']<0]
        yield rounded(dict(group=block,job=m,trials=len(r),stopped=len(r)-len(served),
            missed=sum(x['assessment']=='outside' for x in r) if m!='arm' else '',
            reversed=sum(x['order_error'] for x in served),spare=min(x['adc_spare'] for x in r),
            peak_mean_mA=abs(worst['mean_error_mA']),worst=worst['case'],
            peak_1ms_mA=max(x['max_1ms_mA'] for x in r),
            peak_frame_mA=max(x['max_frame_mA'] for x in r),
            peak_phase_A=max(x['peak_A'] for x in r),
            during_hold_pct=100.*sum(x['adc_held'] for x in r)/sum(x['adc_samples'] for x in r)))


def matched(rows):
    fields=('job','gear','supply_V','L_uH','ang_deg','speed','target_A','seed','frames','scored',
            'lag_ns','hold','calibration','stray_nH','mode','refinement','path')
    out=[]
    for x,y in [('original','candidate'),('baseline_work','candidate_work')]:
        a=[r for r in rows if r['group']==x]
        b=[r for r in rows if r['group']==y]
        for old,new in zip(a,b,strict=True):
            need(all(old[k]==new[k] for k in fields),'Unmatched timing comparison')
            out.append(rounded(dict(**{k:new[k] for k in fields},
                        baseline=old['case'],proposed=new['case'],
                        before_mA=old['mean_error_mA'],after_mA=new['mean_error_mA'],
                        before_spare=old['adc_spare'],after_spare=new['adc_spare'],
                        before_stop=old['first_stop'],after_stop=new['first_stop'])))
    need(len(out)==144,'Incomplete pair set')
    return out


def verify(record=False):
    items=testset()
    need(len(items)==447 and len({x.label for x in items})==len(items),'Schedule count')
    logs=[]
    with fixture() as (wd,tool,build):rows=run(wd,tool,items,logs)
    info=dict(build=build,logs=logs,steps=sum(2*x.case.frames for x in items),files={},
              inputs={k:digest(HERE/k) for k in ('sample_time.py','arm_capture.py','arm_trial.py',
              'arm_bench.py','joined.py','frontend.py','earlier.py','acquired.py','sensing.py',
              'quiet.py','evidence/arm-capture.json','evidence/count-drive.json')})
    for suffix,data in (('trials',rows),('summary',list(summary(rows))),('matched',matched(rows))):
        content=tab(data)
        info['files'][suffix]=dict(rows=len(data),sha256=data_hash(content.encode()))
        save(EVIDENCE/f'sample-time-{suffix}.csv',content,record)
    save(EVIDENCE/'sample-time.json',canonical(info),record)
    print(info['steps'],'emulated functions,',len(items),'cases')


if __name__=='__main__':
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument('--record',action='store_true')
    verify(**vars(args.parse_args()))
