"""Exercise independent electrical permission against plausible, wrong readings."""
from dataclasses import dataclass,replace
from statistics import fmean
import argparse
import math
from . import magnetic as m,joined as j,ranges
from .baseline import save,tab,rounded
from .held import EVIDENCE,need,digest,canonical,data_hash

FIELDS=('name frame active stop hard applied winding peak estimate grant u v x y count valid '
        'amplitude q d warning immediate latched datum jitter').split()
INTS='frame active stop hard applied count valid warning immediate latched datum'.split()
HEALTHY=('ok','reversal','step','flip')
FAULTS=('once','zero','common','shared','attenuate','half','wrong','double',
        'angle','sector','observer','timeout')
CONFIGS=('P','arm','H6','H7')
OPTIONS=(*HEALTHY,*FAULTS,'jam','both','backward')
FLAGS={'report':1,'magnitude':2,'rotor':4,'data':8}


def read(name,i,line):
    d=dict(zip(FIELDS,line.split(),strict=True))
    need(d.pop('name')==name and int(d['frame'])==i,'Bad stream')
    result={k:(int(v) if k in INTS else float(v)) for k,v in d.items()}
    need(all(math.isfinite(v) for v in result.values()),'Bad number')
    return result


def reference(r,history,span):
    """Reconstruct the current vector with a separate three-phase calculation."""
    valid=r['valid'] and r['count'] in range(4096) and abs(r['grant'])<=span
    if not valid:return 0,8
    u,v=r['x'],r['y']
    values=u,v,-u-v
    theta=math.tau*7*r['count']/4096.
    q,d=(-2./3.*sum(x*math.sin(theta-k*math.tau/3) for k,x in enumerate(values)),
          2./3.*sum(x*math.cos(theta-k*math.tau/3) for k,x in enumerate(values)))
    amp=math.sqrt(sum(a*a for a in values)*2./3.)
    need(max(abs(r[x]-ref) for x,ref in zip(('q','d','amplitude'),(q,d,amp)))<1.e-8,'Phase transform')
    history.append(r['grant'])
    last=history[-6:]
    limit=max(map(abs,last))
    def check(soft):
        base,slope=(.012,.04) if soft else (.05,.10)
        low,scale=(.025,.08) if soft else (.05,.15)
        gap=low*span+scale*limit
        votes=0
        if any(abs(a-b)>base*span+slope*abs(b) for a,b in ((r['u'],u),(r['v'],v))):
            votes|=1
        if amp-limit>gap:votes|=2
        if q<min(last)-gap or q>max(last)+gap or abs(d)>gap:votes|=4
        return votes
    return check(True),check(False)


def audit(rows,span,lag,enforced):
    prior=latched=0
    history=[0.]*5
    deadline=None
    active=1
    first=dict.fromkeys(FLAGS,-1)
    for k,r in enumerate(rows):
        soft,hard=reference(r,history,span)
        latched|=hard|(soft&prior)
        prior=soft
        need((soft,hard,latched)==(r['warning'],r['immediate'],r['latched']),
             'Independently reconstructed veto disagrees')
        for label,bit in FLAGS.items():
            if r['active'] and first[label]<0 and latched&bit:first[label]=k
        if enforced and deadline is None and latched&(enforced|8):deadline=k+lag
        must_stop=(deadline is not None and k>=deadline)
        need(r['active']==active and r['applied']==int(must_stop),'Lost permission')
        if r['hard'] or r['stop'] or must_stop:active=0
    return first


def rotor_cause(rows,k):
    if k<0:return ''
    grants=[r['grant'] for r in rows[max(0,k-5):k+1]]
    if k<5:grants.append(0.)
    r=rows[k]
    lo,hi=min(grants),max(grants)
    x=r['q']
    if abs(r['d'])>max(lo-x,x-hi):return 'd component'
    if lo>0. and x<0. or hi<0. and x>0.:return 'opposing current'
    if x*lo>0. and abs(x)<abs(lo) and hi*lo>0. and abs(x)<abs(hi):return 'shortfall'
    return 'above allowance'


@dataclass(frozen=True)
class Trial:
    path:str
    group:str
    drive:j.Trial
    fault:str='ok'
    pairs:int=25
    skew:float=0.
    gain:float=1.
    bias:float=0.
    rc:float=1.5
    lag:int=1
    enabled:int=0
    offset:int=0
    seed:int=9846103
    jump:int=0
    reference:float=1.
    midpoint:int=0

    @property
    def name(self):return self.drive.name+f'_{self.enabled}_{self.lag}_{self.run.steps}_{self.midpoint}'

    @property
    def run(self):return self.drive.analog.run

    def line(self):
        need(self.fault in OPTIONS and self.path in CONFIGS and self.run.test=='ok'
             and 3<=self.pairs<=50 and abs(self.skew)<=6. and self.gain>0.
             and 0.<=self.rc<=3. and self.lag in range(6) and self.enabled in range(8)
             and self.midpoint in range(4) and self.jump in (-64,0,64) and .9<self.reference<1.1
             and abs(self.offset)<=100 and 0<self.seed<2**32,'Unsupported observer')
        line=self.drive.line().split()
        line[0]=self.name
        if self.fault in ('common','half','flip','step','reversal'):line[1]=self.fault
        line.insert(1,str(int(isinstance(self.drive,m.Trial))))
        line.extend(map(str,[self.fault,self.jump,self.midpoint,self.reference,self.pairs,self.skew,self.gain,self.bias,self.rc,self.lag,
                             self.enabled,self.offset,self.seed]))
        return ' '.join(line)+'\n'

    def read(self,lines):
        t=self.run
        rows=[read(self.name,i,next(lines)) for i in range(t.frames)]
        span=ranges.PROF[t.motor]['span']
        first=audit(rows,span,self.lag,self.enabled)
        after=rows[t.origin:]
        live=[r for r in after if r['active']]
        def when(key):return next((r['frame'] for r in rows if r[key]),-1)
        last=next((r['frame'] for r in rows if not r['active']),-1)
        delay=(last-t.origin)*50 if last>=t.origin else ''
        return rounded(dict(case=self.name,path=self.path,group=self.group,fault=self.fault,
            request_A=t.request,speed_rad_s=t.speed,angle_deg=t.angle,frames=t.frames,origin=t.origin,
            groups=t.n,dynamic_midpoint=self.midpoint,adc_jump=self.jump,reference=self.reference,pairs=self.pairs,skew_us=self.skew,adc_bias_A=self.bias,gain=self.gain,
            rc_us=self.rc,extra_count=self.offset,seed=self.seed,lag=self.lag,enabled=self.enabled,
            **first,rotor_trigger=rotor_cause(rows,first['rotor']),
            rotor_A=rows[first['rotor']]['q'] if first['rotor']>=0 else '',
            primary=next((r['frame'] for r in rows if r['active'] and r['stop']),-1),hard=when('hard'),applied=when('applied'),
            first_off=last,first_off_us=delay,peak_after_A=max(r['peak'] for r in after),
            peak_before_A=max(r['peak'] for r in rows[:t.origin]),
            live_error_A=max((abs(r['winding']-r['grant']) for r in live),default=0.),
            live_peak_A=max((r['peak'] for r in live),default=0.),
            tail_A=fmean(r['winding'] for r in rows[-50:]),
            peak_deviation_A=max((max(abs(r['u']-r['x']),abs(r['v']-r['y']))
                              for r in rows if r['active']),default=0.),
            accel_rad_s2=self.drive.acceleration,mean_center_codes=max(abs(r['datum']) for r in rows)/self.pairs,
            steps=t.steps,sample_late_ns=max(r['jitter'] for r in rows)))


def setup(path,group,kind='work',speed=1.,angle=38.,fault='ok',index=0,frames=320,
          origin=160,steps=1,**args):
    seed=884237+1999*index
    tag=f'{path}_{group}_{fault}_{index}'
    if path=='H7':
        t=m.setup('7','tone',kind,speed,angle,tag,seed=seed,steps=steps)
    else:
        motor='H' if path=='H6' else path
        t=j.Trial(j.setup(motor,3,8 if path=='H6' else 'spread',kind,speed,
                          angle,tag,seed=seed))
    r=replace(t.analog.run,origin=origin,frames=frames,tail_n=80,steps=steps)
    t=replace(t,analog=replace(t.analog,run=r))
    return Trial(path,group,t,fault,seed=9846103+index*619,**args)


def execute(batch,tag='referee'):
    rows,info=j.execute(batch,tag,main='referee.cpp',extra=(*m.EXTRA,'m4/referee.hpp'),
             recipe=('referee.py','magnetic.py','joined.py'))
    info['response']=digest(m.SOURCE)
    return rows,info

def allowed():
    # The long ramps use the movement proposed for each synthetic joint.
    # The shorter 3 ms motion is a stress case, especially on H.
    for p in CONFIGS:
        for i,(kind,fault) in enumerate((('zero','ok'),('work','ok'),('peak','ok'),
                         ('work','flip'),('work','step'),('peak','flip'))):
            for speed in (0.,1.,-1.):
                group='still' if speed==0. else 'ramp'
                index=i*3+int(1+speed)
                t=setup(p,group,kind,speed,(11.+index*37)%360,fault,index,
                     2800 if speed else 400,2550 if speed else 160)
                if speed:t=replace(t,drive=replace(t.drive,acceleration=ranges.PROF[t.run.motor]['accel']))
                yield t
        for index,(kind,err) in enumerate((('work','flip'),('peak','ok'),('zero','ok'),
                         ('work','reversal'),('pos','reversal'),('peak','step'),('work','jam'))):
            for speed in (1.,-1.,2.,4.):
                yield setup(p,'impact' if err=='jam' else 'fast',kind,speed,
                            38.,err,index+40,420,200)


def challenges():
    for p in CONFIGS:
        for speed in (0.,1.,-1.):
            for fault in FAULTS:
                yield setup(p,'fault','work',speed,38.,fault,104,360,180)
        for cmd in ('zero','neg','peak'):
            for fault in ('zero','wrong','common','shared'):
                yield setup(p,'range',cmd,0.,165.,fault,138,360,180)

def independence():
    for p in CONFIGS:
        # A correctly timed, constant wrong calibration affects both readers.
        for fault in ('backward','both'):
            for speed in (0.,-.5):
                yield setup(p,'coupled','work',speed,38.,fault,41,360,180)
        # Include trajectory lag and both signs of one reported code jump.
        span=ranges.PROF['H' if p.startswith('H') else p]['span']
        for i,n in enumerate((5,7,11,25)):
            for jn,cmd in enumerate(('zero','work','peak')):
                for sign in (-1.,1.):
                    for skew in (-2.,2.):
                        index=i*12+jn*4+2*int(sign>0)+int(skew>0)
                        # Force disagreements at corners. These are test
                        # stresses, not a manufacturer's guaranteed limits.
                        yield setup(p,'offset',cmd,-1.,73.,'ok',index,300,160,pairs=n,
                            jump=int(64*sign),skew=skew,gain=1.+sign*.01,
                            bias=span*sign*.00125,offset=int(sign))
                    for trial,drift in enumerate((.0,.003,.010,.020)):
                        yield setup(p,'reference',cmd,0.,151.,'ok',
                              401+120*i+10*jn+4*int(sign>0)+trial,240,140,pairs=n,
                              reference=1.+sign*drift,jump=int(-64*sign))
        for cmd in ('zero','work'):
            for i,pairs in enumerate((5,7,11,25)):
                for k,rc in enumerate((0.,1.5,3.)):
                    for l,angle in enumerate((18.,97.)):
                        yield setup(p,'filter',cmd,-2.,angle,'ok',1000+i*6+2*k+l,300,150,
                                    pairs=pairs,skew=(-1.)**l*3.,rc=rc)

def enforce():
    for p in CONFIGS:
        for fault in ('once','zero','common','attenuate','wrong','double','sector',
                      'shared','observer','timeout','ok'):
            for speed in (0.,-1.):
                for lag in (0,1,3):
                    yield setup(p,'veto','work',speed,38.,fault,104,360,180,
                                lag=lag,enabled=7)
        for fault in ('zero','common','wrong','sector'):
            for steps in (1,2,4):
                yield setup(p,'refine','work',-1.,38.,fault,1080,280,160,
                            steps=steps,enabled=7,lag=1)

def track_bias():
    # Match the original sequence, including the separate sample jump,
    # then perturb just the center-reading path.
    for t in independence():
        if t.group!='reference':continue
        yield replace(t,group='corrected',midpoint=1)
        if t.pairs in (5,25) and t.reference==1.:
            yield replace(t,group='center_error',midpoint=2)
    for p in CONFIGS:
        for sign in (-1.,1.):
            for source in ('open','outside'):
                t=setup(p,source,'work',-1.,42.,'ok',770+int(sign>0),
                        260,140,reference=1.+sign*(.015 if source=='open' else .035),
                        midpoint=3 if source=='open' else 1,enabled=7)
                yield t

def cases():
    yield from allowed()
    yield from challenges()
    yield from independence()
    yield from enforce()
    yield from track_bias()


def aggregate(rows):
    for p,g in dict.fromkeys((r['path'],r['group']) for r in rows):
        block=[r for r in rows if (r['path'],r['group'])==(p,g)]
        keys=(*FLAGS,'primary','hard','first_off')
        yield dict(path=p,group=g,trials=len(block),frames=sum(r['frames'] for r in block),
                   **{k:sum(r[k]>=0 for r in block) for k in keys},
                   before_injection=sum(any(0<=r[k]<r['origin'] for k in keys) for r in block),
                   worst_after_A=max(r['peak_after_A'] for r in block))


def verify(record=False):
    rows,info=execute(list(cases()))
    stats=list(aggregate(rows))
    print(tab(stats))
    need(len(rows)==1920 and sum(r['frames'] for r in rows)==689600 and
         max(r['sample_late_ns'] for r in rows)<27.78,'Observer coverage')
    def pick(group):return [r for r in rows if r['group']==group]
    def any_stop(r):return any(r[k]>=0 for k in (*FLAGS,'first_off'))
    base=pick('ramp')+pick('still')
    need(len(base)==72 and not any(map(any_stop,base)),'Unwanted nominal stop')
    need(sum(r['rotor']>=0 for r in pick('fast'))==46 and
         all(r['report']==-1 for r in pick('fast')+pick('impact')),'Stress cases changed')
    need(sum(r['report']>=0 for r in pick('reference'))==192 and
         not any(map(any_stop,pick('corrected')+pick('center_error'))),
         'Independent midpoint')
    need(all(r['data']==r['origin'] for r in pick('open')) and
         all(r['data']==0 for r in pick('outside')),'Ignored invalid zero')
    for r in pick('coupled'):
        if r['speed_rad_s']!=0.:continue
        scale=-1. if r['fault']=='backward' else 2.
        need(not any_stop(r) and abs(r['tail_A']/r['request_A']-scale)<.005,
             'Check common calibration escape')
    for r in pick('veto'):
        if r['fault']=='ok':
            need(not any_stop(r),'False veto on working channel')
        else:
            need(r['first_off']>r['origin'] and r['applied']>=r['origin'],'Missed covered veto')
            if r['fault'] in ('once','zero','common'):
                need(r['report']==r['origin'] and r['first_off_us']==50*(r['lag']+1),
                     'Delay from plausible reading error')
            if r['fault']=='wrong':
                need(r['rotor']>=r['origin'] and r['report']==r['magnitude']==-1,
                     'Direction coverage changed')
    for p in CONFIGS:
        for err in ('zero','common','wrong','sector'):
            test=[r for r in pick('refine') if r['path']==p and r['fault']==err]
            peaks=[r['peak_after_A'] for r in test]
            need(len(test)==3 and len({r['first_off_us'] for r in test})==1 and
                    max(peaks)-min(peaks)<.12,'Veto refinement')
    tables={'referee':rows,'referee-summary':stats}
    info.update(layout=FIELDS,reports={k:data_hash(tab(v).encode()) for k,v in tables.items()})
    for k,v in tables.items():save(EVIDENCE/(k+'.csv'),tab(v),record)
    save(EVIDENCE/'referee.json',canonical(info),record)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true')
    verify(parser.parse_args().record)
