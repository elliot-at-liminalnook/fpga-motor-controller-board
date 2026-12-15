"""Infer signed pole pairs and electrical zero on simulated unpowered fixture data."""
import argparse
import csv
from itertools import permutations,product
from dataclasses import dataclass
import math
import numpy as np
from . import readhead as b,stage,arm_tools,sentry,m4run,exchange
from .held import HERE,EVIDENCE,need,digest,data_hash,canonical
from .baseline import tab,save,rounded

FILES=('test/orient.cpp','m0/check_timing.hpp','m0/processor.hpp','m0/watch.c','m0/receive_pulse.h',
       'm0/report_stage.c','m0/edge_stage.c','m0/aligned.c','m4/biss.h')
COUNT=262144
N=1024
SESSION=20134
HZ=2500.
OMEGA=2.*math.pi*HZ/N
CASES=('ordinary','encoder_reverse','phase_exchange','cycle','dual_reverse','wrong_count',
       'voltage_bias','broken_voltage','stale','lost','delay','sensor_slip','shaft_pitch',
       'unknown_zero','gear','whole_system_reversed','open_phase','current_inversion','warning')
HIDDEN=('whole_system_reversed','current_inversion')


def wrap(x):
    return (x+np.pi)%(2*np.pi)-np.pi


@dataclass
class Sweep:
    marker:np.ndarray
    output:np.ndarray
    count:np.ndarray
    uv:np.ndarray
    vw:np.ndarray
    status:np.ndarray
    true_field:np.ndarray


def motor(name,pairs,case,sign,seed):
    need(name in ('P','H','arm') and 1<=pairs<=32 and case in CASES and sign in (-1,1),'Parameter')
    rng=np.random.Generator(np.random.PCG64(seed+3000*sign+4000))
    model=stage.PROF[name]
    p=pairs+1 if case=='wrong_count' else pairs
    velocity=sign*OMEGA
    ref=np.arange(N)*velocity/HZ+.373
    if case=='whole_system_reversed':
        # A reversed fixture also reverses the motor input, encoder and
        # measured output definitions. An external positive direction is absent.
        physical=-ref
        observed=-physical
    else:
        physical=ref
        observed=physical
    angle=p*observed
    shift=wrap(.25*(1+seed%7))
    offset=shift+(math.pi/2 if case=='unknown_zero' else 0.)
    rev=-1 if case in ('encoder_reverse','dual_reverse') else 1
    position=rev*observed+offset
    if case=='stale':position[:]=position[0]
    if case=='delay':position-=velocity*.002
    if case=='sensor_slip' and sign<0:position[N//2:]+=.15
    if case=='shaft_pitch' and sign<0:position+=math.tau/p
    counts=np.rint(position*COUNT/math.tau+rng.normal(0.,1.,N)).astype(np.int64)%COUNT
    measured=observed/model['gear']*(1.12 if case=='gear' else 1.)
    measured+=rng.normal(0.,1.e-5,N)
    status=np.full(N,3)
    if case=='lost':status[81]=1
    if case=='warning':status[9]=2
    # Obtain terminal voltages by differentiating the flux linking each
    # phase. No inverter, diode loading or manufacturer model is present.
    flux=model['kt']*2./(3*p)
    delta=1.e-7
    phases=angle[None,:]-np.arange(3)[:,None]*math.tau/3
    v=flux*(np.cos(phases+p*velocity*delta)-np.cos(phases-p*velocity*delta))/(2*delta)
    if case in ('phase_exchange','dual_reverse'):v=v[[0,2,1]]
    if case=='cycle':v=v[[1,2,0]]
    if case=='open_phase':v[2]*=0.
    uv,vw=v[0]-v[1],v[1]-v[2]
    if case=='voltage_bias':uv*=1.15
    if case=='broken_voltage':vw[:]=0.
    for x in (uv,vw):
        x+=rng.normal(0.,.001,N)
        x[:]=np.rint(x*2000.)/2000.
    marker=observed+rng.normal(0.,.000025,N)
    return Sweep(marker,measured,counts,uv,vw,status,p*physical)

def derive(run):
    # Three-wire projection with no neutral measurement. The rotor speed
    # and positive mechanical direction come from the external fixture.
    step=np.arange(N)-(N-1)*.5
    speed=HZ*np.dot(step,run.marker)/np.dot(step,step)
    need(abs(abs(speed)-OMEGA)<.02*OMEGA,'Fixture speed')
    axis=(2*run.uv+run.vw)/3+1j*run.vw/np.sqrt(3.)
    need(np.mean(abs(axis))>.05,'No usable voltage')
    magnetic=axis/(1j*speed)
    electrical=np.angle(magnetic)
    poles=int(np.argmax(abs(np.fft.fft(magnetic))))
    poles=(poles+N//2)%N-N//2
    if speed<0:poles=-poles
    kt=1.5*np.mean(abs(magnetic))
    return electrical,poles,kt,float(np.std(abs(magnetic))/np.mean(abs(magnetic)))


def solve(forward,reverse,expected,kt,gear):
    need(1<=expected<=32 and kt>0. and gear>=1.,'Unknown actuator')
    for rotation,stream in [(1,forward),(-1,reverse)]:
        need(all(np.shape(x)==(N,) and np.all(np.isfinite(x)) for x in
             (stream.marker,stream.output,stream.count,stream.uv,stream.vw,stream.status)),'Lost sample')
        need(np.all((stream.count>=0)&(stream.count<COUNT)) and
             np.all(stream.count==np.rint(stream.count)),'Position format')
        need(np.min(rotation*np.diff(stream.marker))>0.,'Missing fixture travel')
    field,pairs,factor,scatter=derive(forward)
    # The first run alone sets the zero. The reverse run is unseen.
    zero=np.angle(np.mean(np.exp(1j*(field-pairs*forward.count*math.tau/COUNT))))
    offset=round(zero/math.tau*COUNT)%COUNT
    mechanical=np.angle(np.mean(np.exp(1j*(forward.count*math.tau/COUNT-forward.marker))))
    fails=set()
    cross=angle=registration=mech=coherent=0.
    for sweep in (forward,reverse):
        angle_ref,signed,measured,dispersion=derive(sweep)
        if signed!=expected:fails.add('phase_order_or_count')
        if abs(measured/kt-1)>.05 or dispersion>.03:fails.add('amplitude')
        if np.any(sweep.status!=3):fails.add('sensor_status')
        decoded=sweep.count*math.tau/COUNT
        physical=decoded-mechanical
        phase=(decoded*pairs+offset*math.tau/COUNT)
        output=np.unwrap(sweep.output)
        ratio=np.ptp(sweep.marker)/max(1.e-9,np.ptp(output))
        if abs(ratio/gear-1)>.005 or (output[-1]-output[0])*(sweep.marker[-1]-sweep.marker[0])<=0:
            fails.add('gearing')
        def worst(x):return float(np.max(abs(np.degrees(wrap(x)))))
        registration=max(registration,worst(angle_ref-sweep.marker*expected))
        mech=max(mech,worst(physical-sweep.marker))
        cross=max(cross,worst(phase-angle_ref))
        angle=max(angle,worst(phase-sweep.marker*expected))
        # This hidden physical state is for scoring, never a veto input.
        coherent=max(coherent,worst(phase-sweep.true_field))
    if registration>5:fails.add('fixture_field')
    if mech>.10:fails.add('shaft')
    if angle>5 or cross>5:fails.add('angle')
    return rounded(dict(result='+'.join(sorted(fails)) or 'accept',pairs=pairs,offset=offset,
                   torque_factor=float(factor),gain_error_pct=float((factor/kt-1)*100),
                   forward_variation_pct=scatter*100,marker_deg=registration,shaft_deg=mech,
                   electrical_deg=angle,versus_voltage_deg=cross,external_truth_deg=coherent))


def runs():
    for profile in ('P','arm','H'):
        spec=stage.PROF[profile]
        for poles in (4,7,8,14,20):
            for seed in (2,5):
                for fault in CASES:
                    forward,reverse=(motor(profile,poles,fault,s,seed) for s in (1,-1))
                    values=solve(forward,reverse,poles,spec['kt'],spec['gear'])
                    yield dict(profile=profile,expected=poles,seed=seed,case=fault,**values),reverse


def vectors(pairs,offset,rev,session,count,*,state=3,tag=SESSION,fresh=1,corrupt=0):
    word=b.frame(int(count),state)^corrupt
    return (pairs,offset,rev,session,word>>32,(word>>16)&65535,word&65535,tag,fresh)


def check(rows):
    with arm_tools.runtime() as (wd,tool,info):
        for name in FILES:
            (wd/name).parent.mkdir(exist_ok=True,parents=True)
            (wd/name).write_bytes((HERE/name).read_bytes())
        info['sources']={n:digest(HERE/n) for n in (*FILES,'orient.py','readhead.py','sentry.py','stage.py')}
        header=wd/'m4/biss.h'
        entry='static inline unsigned biss_'
        source=header.read_text()
        need(source.count(entry)==3,'Frame decoder changed')
        header.write_text(source.replace(entry,'__attribute__((always_inline)) '+entry))
        info['inlined_header']=digest(header)
        driver=wd/'m0/check_timing.hpp'
        body=driver.read_text()
        need(body.count('struct PhaseCheck')==1,'Unexpected secondary fixture')
        driver.write_text(body.split('struct PhaseCheck')[0])
        info['driver']=digest(driver)
        info['code']=exchange.single(wd,tool,'orient','m0/aligned.c','resolve',sentry.M0)
        info.update(params=digest(stage.PROFILES),numpy=np.__version__)
        tool(*m4run.CXX,'test/orient.cpp','-l:libunicorn.so.2','-o','simulation')
        text=''.join(' '.join(map(str,r))+'\n' for r in rows)
        (wd/'positions').write_text(text)
        result=tool('bash','-ec','exec ./simulation <positions')
    data=result.splitlines()
    count,timing=map(int,data.pop().split())
    need(count==len(rows)==len(data),'Calibration decoder coverage')
    info.update(count=count,max_busy=timing,stimulus=data_hash(text.encode()),output=data_hash(result.encode()))
    return iter(data),info

def probes():
    normal=(7,500,0,SESSION,271372%COUNT)
    for i in range(48):yield vectors(*normal,corrupt=1<<i),None
    for tweak in ({'tag':4},{'fresh':0},{'fresh':2}):yield vectors(*normal,**tweak),16
    for i,v in [(0,0),(0,33),(1,COUNT),(2,2),(3,0)]:
        m=list(normal)
        m[i]=v
        yield vectors(*m),16
    yield vectors(*normal,state=2),32
    yield vectors(*normal,state=0),4
    for pairs in (1,3,7,8,14,20,32):
        for inv in (0,1):
            for offset in (0,4,COUNT-1):
                for x in (0,1,2,100,COUNT-1,COUNT-2,COUNT//2,COUNT//2-1):
                    yield vectors(pairs,offset,inv,SESSION,x),0


def current_map():
    # Conditional on a separate, supported current test. The balanced
    # responses are synthesized from one phase of the stationary test.
    with (EVIDENCE/'identification-trace.csv').open() as f:
        data=list(csv.DictReader(f))
    for name in ('P','arm','H'):
        motor='H6' if name=='H' else name
        level=max(abs(float(y['end_A'])) for y in data if y['motor']==motor)
        span=stage.PROF[name]['span']
        quantum=span/1638.4
        known=np.vstack([x*(1.5*np.eye(3)-.5) for x in (level,-level)])
        rng=np.random.default_rng(3371)
        counts=np.rint((known*1.002)/quantum+rng.normal(0.,.3,known.shape))+.25
        for order in permutations(range(3)):
            for signs in product((-1,1),repeat=3):
                observed=quantum*counts[:,order]*signs
                worst=abs(known-observed).max()
                match=worst<.02*level+2*quantum
                good=order==(0,1,2) and signs==(1,1,1)
                need(good==match,'Phase or sign mismatch')
                yield rounded(dict(motor=name,mapping=''.join('UVW'[i] for i in order),
                            polarity=''.join('+' if i==1 else '-' for i in signs),amplitude_A=level,
                            error_A=float(worst),allowed_A=.02*level+2*quantum,pass_map=int(match)))


def verify(record=False):
    table=[]
    traces=[]
    vectors_all=[]
    retained=[]
    observations={}
    for r,s in runs():
        fault=r['case']
        verdict=r['result']=='accept'
        positive=fault in ('ordinary','unknown_zero')
        hidden=fault in HIDDEN
        need(verdict==(positive or hidden),'Unexpected calibration '+str(r))
        if positive:need(r['pairs']==r['expected'] and r['external_truth_deg']<.25,'Alignment')
        if fault=='whole_system_reversed':need(r['external_truth_deg']>170.,'Wrong fixture test')
        r.update(disposition='invisible' if hidden else 'admit' if positive else 'deny')
        signature=data_hash(b''.join(v.tobytes() for v in (s.marker,s.output,s.count,s.uv,s.vw,s.status)))
        key=r['profile'],r['expected'],r['seed']
        if fault=='ordinary':observations[key]=signature
        if hidden:need(observations[key]==signature,'Coincident reference must give identical evidence')
        r.update(measurements=signature)
        table.append(r)
        if not verdict:continue
        for j in range(0,N,4):
            vectors_all.append(vectors(r['pairs'],r['offset'],0,SESSION,s.count[j]))
            retained.append((r,j,int(s.count[j]),float(s.true_field[j])))
    boundary=list(probes())
    replies,info=check(vectors_all+[x for x,_ in boundary])
    for r,j,count,field in retained:
        reason,angle,prior=map(int,next(replies).split())
        expected=math.floor((r['pairs']*count+r['offset'])/4.+.5)%65536
        need(not reason and angle==expected and prior==b.round_phase(count),'Frame decoder disagreement')
        error=lambda x:abs(math.degrees(math.remainder(x*math.tau/65536-field,math.tau)))
        r['fixed7_deg']=max(r.get('fixed7_deg',0.),error(prior))
        r['corrected_deg']=max(r.get('corrected_deg',0.),error(angle))
        if r['profile']=='H' and r['expected']==14 and r['seed']==2 and r['case']=='ordinary':
            traces.append(rounded(dict(position=j,count=count,truth_rad=field,fixed7=prior,oriented=angle,
                                       fixed7_deg=error(prior),oriented_deg=error(angle))))
    for packet,expected in boundary:
        reason,angle,prior=map(int,next(replies).split())
        need(reason!=0 if expected is None else reason==expected,'Boundary code')
        if reason:
            need(not (angle or prior),'Angle escaped fault')
        else:
            p,k,inv=packet[:3]
            word=(packet[4]<<32)|(packet[5]<<16)|packet[6]
            _,pos,_=b.fields(word)
            need(angle==math.floor(((-1 if inv else 1)*p*pos+k)/4.+.5)%65536,'Reverse wrap')
    need(next(replies,None) is None and len(table)==570 and len(retained)==30720 and
         len(traces)==256 and len(boundary)==394,'Orientation trial inventory')
    for r in table:
        if r['disposition']=='deny':r.update(fixed7_deg='',corrected_deg='')
    table=[rounded(r) for r in table]
    phase=list(current_map())
    need(len(phase)==144 and sum(p['pass_map'] for p in phase)==3,'Current map')
    info.update(links=digest(EVIDENCE/'identification-trace.csv'),phase=data_hash(tab(phase).encode()))
    save(EVIDENCE/'orientation-current.csv',tab(phase),record)
    info.update(boundaries=len(boundary),sampled=len(retained),cases=len(table),
                tables=[data_hash(tab(k).encode()) for k in (table,traces)])
    save(EVIDENCE/'orientation.csv',tab(table),record)
    save(EVIDENCE/'orientation-trace.csv',tab(traces),record)
    save(EVIDENCE/'orientation.json',canonical(info),record)
    print(len(table),'fixtures',len(retained),'synthetic words replayed',info['max_busy'],'modeled clocks')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    verify(cli.parse_args().record)
