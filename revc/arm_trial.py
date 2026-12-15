"""Two emulated current controllers and a loaded shoulder and elbow.

The outer loop and transducers are models. A healthy joint deliberately
does not know that the other stopped. No automatic brake is assumed.
"""
import argparse
from dataclasses import dataclass,replace
from functools import lru_cache
from itertools import product
import subprocess as sp
import numpy as np

from . import count_drive as dc, limb_budget as lb, drive_heat, native
from .baseline import rounded,save,tab
from .held import HERE,EVIDENCE,digest,data_hash,canonical,need

MECHANICS = ('plant/serial_arm.hpp','plant/friction.hpp','plant/servo.hpp')
FAMILY = ('region','local','central-mcu')
FAULTS = ('ok','disable','half','common','invert','freeze','lost','repeat','rail','writer','lag','backward')
AXES = ('H','arm')
START,PAUSE,RELEASE = 400,500,240
DT = 50.e-6
STROKE = (.08,.04)
KEYS = 'frame force depth stored loss external contact_loss mismatch V'.split()
AXIS = 'target target_w q w expected request_uA mean d seen peak dc energy losses shaft residual active stop trip clipped normal busy'.split()
PHASE = ['p'+str(j)+k for j in range(3) for k in 'uvw']
HEAD = KEYS+[m+'_'+k for m in AXES for k in AXIS+PHASE]


def geometry(a):
    m = lb.model(a)
    return tuple(m[k] for k in ('HH','HE','EE','shoulder_Nm','elbow_Nm'))+(a.upper,a.reach-a.upper)


@lru_cache(maxsize=6)
def extra(name,motor):
    w = lb.b.wiring(lb.b.Robot(name))
    items = {p.R(w.setting) for job,p in zip(w.setting.jobs,w.phases,strict=True)
             if lb.b.ip.h.LABEL[job]==motor}
    r, = items
    return r+drive_heat.TRACE+drive_heat.SENSE[motor]-dc.ref.ranges.PROF[motor]['shunt']


@dataclass(frozen=True)
class Trial:
    label:str
    layout:str='region'
    fingers:int=4
    load:float=0.
    model_load:float|None=None
    model_fingers:int|None=None
    distal:bool=False
    law:int=2
    travel:int=1940
    limit:float=40.
    band:float=.001
    barrier:float=0.
    push:float=0.
    bias:float=0.
    sag:float=1.
    track:bool=False
    supply:float=26.1
    pulsing:str='carry'
    feed:int=1
    noise:float=0.
    lead:float=0.
    shoulder:str='ok'
    elbow:str='ok'
    fault:int=960
    after:int=0
    steps:int=1
    shift:int=0

    def body(self,assumed=False):
        m = lb.Arm(self.layout,fingers=self.fingers,payload=self.load,distal_slack=self.distal)
        if not assumed:return m
        return replace(m,payload=self.load if self.model_load is None else self.model_load,
                         fingers=self.fingers if self.model_fingers is None else self.model_fingers)

    @property
    def end(self):return START+2*self.travel+PAUSE

    @property
    def frames(self):return self.fault+self.after if self.after else self.end+800

    def motor(self,job):
        h = job=='H'
        test = self.shoulder if h else self.elbow
        need(job in AXES and test in FAULTS,'Motor or injection')
        run = dc.ref.Run(job,label=self.label,request=0.,speed=0.,feed=self.feed,n=6 if h else 7,
                         test=test if test in dc.ref.MODES else 'ok',steps=self.steps,shift=self.shift or 1344,
                         noise=self.noise)
        controller = dc.Run(run,12 if h else 8,self.supply,mode=self.pulsing,lead=self.lead,
                            wire=extra(self.layout,job))
        return controller if self.shift else dc.schedule(controller,steps=self.steps)

    def line(self):
        need(self.layout in FAMILY and len(self.label.split())==1 and self.label==self.label.strip()
             and self.law in (0,1,2) and 0.<self.limit<=60. and 0.<self.band<=.01
             and self.steps in (1,2,4) and 800<=self.travel<=3000 and self.noise>=0.
             and 0.<=self.barrier<=1.e5 and .5<=self.sag<=1. and self.supply*self.sag>10.
             and START<=self.fault<self.frames<=8000 and self.after>=0,'Arm experiment inputs')
        fields = [self.label,*geometry(self.body()),*geometry(self.body(True)),
                  self.law,self.travel,self.frames,self.fault,self.band,self.limit,self.barrier,
                  self.push,self.sag,int(self.track),self.bias]
        for job,test in zip(AXES,(self.shoulder,self.elbow),strict=True):
            parts = self.motor(job).line().split()
            parts[1] = test
            fields.extend(parts)
        return ' '.join(map(str,fields))+'\n'


def cases():
    # Repeat the mass and placement comparison through the moving plant.
    for layout,fingers,law in product(FAMILY,(1,4),range(3)):
        yield Trial(f'{layout}_{fingers}_{law}',layout=layout,fingers=fingers,law=law)
    for layout in FAMILY:
        yield Trial(layout+'_slack',layout=layout,distal=True)
        for limit in (40,60):
            yield Trial(f'{layout}_fast{limit}',layout=layout,travel=1360,limit=limit)
    for limit in (40,60):
        yield Trial('local_97ms_'+str(limit),layout='local',limit=limit,load=.25)
    for value in (.25,.5):
        tag = str(int(value*1000))
        yield Trial('load'+tag,load=value)
        yield Trial('hidden'+tag,load=value,model_load=0.)
    yield Trial('light_model',model_fingers=1)
    yield Trial('sag',supply=33.3,sag=26.1/33.3)
    yield Trial('tracked',supply=33.3,sag=26.1/33.3,track=True)
    yield Trial('pushed',push=1.5)
    yield Trial('loaded',bias=2.)
    yield Trial('noise',noise=1.)
    yield Trial('early_fixture',shift=1344)
    yield Trial('plain',pulsing='plain')
    yield Trial('middle',pulsing='middle')
    yield Trial('timer',feed=2)
    yield Trial('lead',lead=1.)
    for k in (2500,25000):
        yield Trial('touch'+str(k),barrier=k)
    for key in FAULTS[1:]:
        yield Trial('H_'+key,shoulder=key,after=500)
    yield Trial('E_disable',elbow='disable',after=500)
    yield Trial('both_disable',shoulder='disable',elbow='disable',after=500)
    yield Trial('both_lag',shoulder='lag',elbow='lag',after=500)
    for t in (Trial('nominal'),Trial('obstacle',barrier=2500),Trial('escape',shoulder='common',after=500)):
        yield replace(t,label=t.label+'_fine',steps=2)


def packet(wd,tool,batch):
    stimulus = ''.join(t.line() for t in batch)
    (wd/'cases').write_text(stimulus)
    raw = tool('bash','-ec','exec ./simulation <cases')
    lines = iter(raw.splitlines())
    results = []
    for item in batch:
        wave = np.empty((item.frames,len(HEAD)))
        for k in range(item.frames):
            row = next(lines).split()
            need(len(row)==len(HEAD)+1 and row[0]==item.label,'Arm record identity')
            wave[k] = row[1:]
        need(np.isfinite(wave).all() and np.array_equal(wave[:,0],np.arange(item.frames)),
             'Missing arm frame')
        results.append(dict(zip(HEAD,wave.T,strict=True)))
    need(next(lines,None) is None,'Trailing records')
    return results,dict(ids=[r.label for r in batch],stimulus=data_hash(stimulus.encode()),raw=data_hash(raw.encode()))


def reference(stop,distance,travel):
    # Explicit position polynomial on the *end* of every 50 us interval.
    k = np.arange(1,stop+1)-START
    def unit(x):
        t = np.clip(x/travel,0.,1.)
        q = 6.*t**5-15.*t**4+10.*t**3
        v = (30.*t**4-60.*t**3+30.*t**2)/(DT*travel)
        return q,v
    a,b = unit(k)
    c,d = unit(k-travel-PAUSE)
    return distance*(a-c),distance*(b-d)


def first(data):
    ids = np.flatnonzero(data)
    return int(ids[0]) if len(ids) else -1


def average(data):
    return float(np.sqrt(np.mean(np.square(data))))


def settled(error,end,dist):
    if len(error)<end+200:return ''
    hits = np.flatnonzero(np.abs(error[end-1:])>.02*dist)
    k = int(hits[-1])+1 if len(hits) else 0
    return k*DT*1000. if end+k+200<=len(error) else ''


def fingertip(h,e,arm):
    upper,lower = arm.upper,arm.reach-arm.upper
    return (upper*np.cos(h)+lower*np.cos(h+e),upper*np.sin(h)+lower*np.sin(h+e))

def side(item,t,motor):
    j = AXES.index(motor)
    d = {k:t[motor+'_'+k] for k in AXIS+PHASE}
    goal,w = reference(item.frames,STROKE[j],item.travel)
    need(np.max(abs(goal-d['target']))<1.e-10 and np.max(abs(w-d['target_w']))<1.e-9,
         'Reference changed')
    need(not np.any(d['q'][:RELEASE]) and not np.any(d['w'][:RELEASE]),'Premature release')
    clips = np.count_nonzero(d['clipped'])
    a = np.stack([d[k] for k in PHASE]).reshape((3,3,-1))
    live = d['stop']==0.
    need(np.array_equal(a[0],a[2]) and np.max(abs(a[0]-a[1]))<=int(item.pulsing=='middle')
         and np.all((a[:,:,live]>=112)&(a[:,:,live]<=1288)) and not np.any(a[:,:,~live]),
         'Invalid pulse or stop state')
    stop,trip = first(d['stop']),first(d['trip'])
    if stop>=0:need(not live[stop:].any() and not d['active'][stop+1:].any(),'Automatic restart')
    if trip>=0:need(np.all(d['trip'][trip:]) and not d['active'][trip+1:].any(),'Lost veto')
    need(np.max(abs(d['residual']))<1.e-7,'Electric energy residual')
    goal_A = np.clip(d['expected'],-(item.limit if j==0 else 30.),item.limit if j==0 else 30.)
    intended = goal_A.copy()
    if (item.shoulder,item.elbow)[j]=='writer':intended[item.fault:] *= -1.
    request = d['request_uA']/1.e6
    need(np.max(abs(intended-request))<=5.01e-7,'Unexpected change to final current write')
    error = d['q']-goal
    late = error[-200:]
    budget = item.motor(motor).case.slack-300
    move = slice(START,None)
    area = t['V']*d['dc']*DT
    need(np.max(abs(np.cumsum(area)-d['energy']))<5.e-8,'Supply power balance')
    # Compare the actual winding current with the publisher's intent, not
    # the potentially corrupted request. Command is for the next update.
    currents = d['mean'][1:]-goal_A[:-1]
    return rounded(dict(rms_mrad=average(error[move])*1000.,peak_mrad=float(abs(error).max())*1000.,
        end_mrad=1000.*float(error[-1]),last10_mrad=average(late)*1000.,
        settle_ms=settled(error,item.end,STROKE[j]),max_speed=float(abs(d['w']).max()),
        after_change_mrad=1000.*float(abs(d['q'][item.fault:]-d['q'][item.fault-1]).max()),
        demand_A=float(abs(d['expected']).max()),requested_A=float(abs(request).max()),
        clipped_ms=clips*DT*1000.,peak_A=float(d['peak'].max()),rms_q_A=average(d['mean']),
        worst_current_A=float(abs(currents).max()),rms_current_A=average(currents),
        energy_J=float(d['energy'][-1]),loss_J=float(d['losses'][-1]),
        shaft_J=float(d['shaft'][-1]),balance_J=float(abs(d['residual']).max()),
        stop=stop,flags=int(d['stop'][-1]),trip=trip,last_active=int(d['active'][-1]),
        table_margin=budget-int(d['normal'].max()),busy_margin=budget-int(d['busy'].max())))


def score(item,t):
    arm = item.body()
    prefix = []
    for motor in AXES:
        d = side(item,t,motor)
        prefix.append({motor+'_'+k:v for k,v in d.items()})
    hx,hy = fingertip(t['H_q'],t['arm_q'],arm)
    tx,ty = fingertip(t['H_target'],t['arm_target'],arm)
    miss = np.hypot(hx-tx,hy-ty)
    departure = np.hypot(hx-hx[item.fault-1],hy-hy[item.fault-1])
    # Sum both measured shaft powers independently of the mechanism
    # accumulator. The startup fixture constrains both velocities to zero.
    balance = t['H_shaft']+t['arm_shaft']-t['stored']-t['loss']-t['external']-t['contact_loss']
    need(np.max(abs(balance-t['mismatch']))<1.e-8 and np.max(abs(balance))<2.e-4,
         'Coupled arm energy')
    need(np.min(np.diff(t['loss']))>=-1.e-10 and np.min(np.diff(t['contact_loss']))>=-1.e-10,
         'Generated friction energy')
    energy = np.diff(np.r_[0.,t['H_energy']+t['arm_energy']])
    actual = t['V']
    expected = np.where(np.arange(item.frames)>=item.fault,item.supply*item.sag,item.supply)
    need(np.max(abs(actual-expected))<1.e-8,'Unexpected bus')
    ups = np.maximum(energy,0.).sum()
    downs = np.maximum(-energy,0.).sum()
    return rounded(dict(case=item.label,layout=item.layout,fingers=item.fingers,
        payload_kg=item.load,assumed_kg=item.body(True).payload,model_fingers=item.body(True).fingers,
        distal=int(item.distal),mode=item.law,method=item.pulsing,lead=item.lead,feed=item.feed,
        rise_ms=item.travel*.05,cap_A=item.limit,band_mrad=item.band*1000.,noise=item.noise,
        H_shift=item.motor('H').case.shift,arm_shift=item.motor('arm').case.shift,
        wall_N_per_m=item.barrier,force_N=float(t['force'].max()),depth_mm=float(t['depth'].max())*1000.,
        elbow_pulse_Nm=item.push,shoulder_bias_Nm=item.bias,steps=item.steps,frames=item.frames,
        supply_V=item.supply,minimum_V=float(actual.min()),update_voltage=int(item.track),
        trial_H=item.shoulder,trial_arm=item.elbow,change_frame=item.fault,
        tip_peak_mm=float(miss.max())*1000.,tip_rms_mm=average(miss[START:])*1000.,
        tip_end_mm=float(miss[-1])*1000.,tip_z_mm=float(hy[-1])*1000.,
        excursion_mm=float(departure[item.fault:].max())*1000.,start_z_mm=float(hy[item.fault-1])*1000.,
        tip_top_mm=float(hy.max())*1000.,tip_low_mm=float(hy[item.fault:].min())*1000.,
        in_J=float(ups),back_J=float(downs),net_J=float(ups-downs),
        peak_in_W=float(energy.max()/DT),peak_back_W=float(max(0.,-energy.min()/DT)),
        friction_J=float(t['loss'][-1]),contact_J=float(t['contact_loss'][-1]),
        external_J=float(t['external'][-1]),stored_J=float(t['stored'][-1]),
        balance_J=float(abs(balance).max()),**prefix[0],**prefix[1]))


VIEW = ('region_4_0','region_4_1','region_4_2','local_4_2','region_fast40','touch2500','H_common',
        'H_disable','H_writer','H_lag','E_disable','both_disable','timer')


def samples(item,t):
    hx,hy = fingertip(t['H_q'],t['arm_q'],item.body())
    _,ty = fingertip(t['H_target'],t['arm_target'],item.body())
    for k in range(0,item.frames,5):
        d = dict(case=item.label,ms=(k+1)*.05,actual_z_mm=float(hy[k]*1000.),
                 target_z_mm=float(ty[k]*1000.),peak_N=float(t['force'][max(0,k-4):k+1].max()))
        for motor in AXES:
            for key,scale,unit in (('target',1000.,'mrad'),('q',1000.,'mrad'),
                                   ('request_uA',1.e-6,'A'),('mean',1.,'A'),
                                   ('stop',1.,'flag'),('trip',1.,'flag')):
                d[motor+'_'+key.split('_')[0]+'_'+unit] = float(t[motor+'_'+key][k]*scale)
        yield rounded(d)


def mechanics():
    binary,meta = native.compile_native('arms',HERE/'test/serial_arm.cpp',[HERE/p for p in MECHANICS])
    meta['observed'] = sp.check_output([str(binary)],text=True).strip()
    need(meta['observed']=='135 Cartesian points, 1125 friction balances, hold and gravity',
         'Unexpected independent mechanics results')
    return meta


def check(rows):
    data = {r['case']:r for r in rows}
    need(len(data)==len(rows) and set(data)=={t.label for t in cases()},'Missing case')
    for name in ('H_disable','H_lost','H_repeat','H_rail'):
        r = data[name]
        need(r['H_stop']==r['change_frame'] and r['H_last_active']==0,'Shoulder veto '+name)
    for name in ('E_disable','both_disable'):
        r = data[name]
        need(r['arm_stop']==r['change_frame'] and r['arm_last_active']==0,'Elbow veto '+name)
    compare = []
    for coarse,fine in [('region_4_2','nominal_fine'),('touch2500','obstacle_fine'),('H_common','escape_fine')]:
        a,b = data[coarse],data[fine]
        same = all(a[m+'_'+k]==b[m+'_'+k] for m in AXES for k in ('flags','trip','last_active'))
        compare.append(rounded(dict(coarse=coarse,fine=fine,same_stop=int(same),
             **{k:abs(a[k]-b[k]) for k in ('tip_peak_mm','tip_rms_mm','tip_end_mm','force_N','net_J',
                                          'H_peak_A','arm_peak_A','H_stop','arm_stop')})))
    return compare


def verify(record=False):
    trials = list(cases())
    rows,log,series = [],[],[]
    info = dict(mechanics=mechanics(),implementation={p:digest(HERE/p) for p in
         ('arm_trial.py','limb_budget.py','drive_heat.py','evidence/limb-budget.json','evidence/count-drive.json')})
    with dc.build('arm_trial.cpp',MECHANICS) as (wd,tool,build):
        info['build'] = build
        for start in range(0,len(trials),3):
            batch = trials[start:start+3]
            waves,receipt = packet(wd,tool,batch)
            for item,t in zip(batch,waves,strict=True):
                result = score(item,t)
                rows.append(result)
                if item.label in VIEW:series.extend(samples(item,t))
                print(item.label,result['tip_peak_mm'],result['H_stop'],result['arm_stop'],flush=True)
            log.append(receipt)
    info.update(steps=sum(t.frames*2 for t in trials),packets=log,files={})
    need({r['case'] for r in series}==set(VIEW),'Trace selection')
    for suffix,table in (('results',rows),('convergence',check(rows)),('samples',series)):
        s = tab(table)
        info['files'][suffix] = dict(rows=len(table),sha256=data_hash(s.encode()))
        save(EVIDENCE/('arm-trial-'+suffix+'.csv'),s,record)
    save(EVIDENCE/'arm-trial.json',canonical(info),record)
    print(info['steps'],'emulated calls,',len(rows),'two-joint cases,',len(series),'display samples')


if __name__=='__main__':
    flags = argparse.ArgumentParser(description=__doc__)
    flags.add_argument('--record',action='store_true')
    verify(**vars(flags.parse_args()))
