"""How much travel survives a flexible backup and a freely accelerating rotor?

The analytical bound covers either direction and every time of observation,
conditional on the stated torque history, stiffness, work and speed range.
It does not qualify the support, controller, mounting or engagement schedule.
"""
import argparse
from dataclasses import dataclass, replace
from functools import lru_cache
from itertools import product
import json
import math
import numpy as np

from . import coast_room as co, load_path as lp
from .held import HERE, EVIDENCE, ROOT, need, digest, data_hash, canonical
from .baseline import rounded, save, tab

J,T = co.J_OUT,co.GRAVITY
BRAKES = co.support.BRAKES
PRIMARY = 100
PAPER = 'https://new.mayr.com/produkte/dokumentationen/bremsen/roba-servostop-cobot/b.8981.en_23-11-2023.pdf'


@dataclass(frozen=True)
class Link:
    size:int=90
    ratio:int=10
    K:float=4000. # verified lower stiffness would be needed
    gap:float=.15 # degrees, full lost motion at the output
    wait:float=11. # ms before switching off the coil
    speed_factor:float=1.2 # multiplier on the mechanical response time

    def __post_init__(self):
        need(self.size in (70,80,90,100) and type(self.ratio) is int and 2<=self.ratio<=20 and
             0.<self.K<=1.e15 and 0.<=self.gap<=10. and 0.<=self.wait<=500. and
             1.<=self.speed_factor<=4.,'Backup link')

    @property
    def part(self):
        return BRAKES[self.size]

    @property
    def ramp(self):
        f = self.part
        rise = (f['dc90_ms']-f['dc10_ms'])*.001*self.speed_factor/.8
        wait = .001*(self.wait+f['dc10_ms']*self.speed_factor)-.1*rise
        return co.Arrest('link',.7*.9*self.ratio*f['nominal_Nm'],wait,rise,
                         math.radians(self.gap),self.ratio,self.size)


def bound(link,energy,load=T,inertia=J):
    """Upper travel in radians, speed of the actual brake rotor in rpm.

    Split the energy at any observation between the moving rotor,
    other recoverable energy, elastic strain, and work already dissipated.
    Derate torque to cover the entire possible speed range.
    """
    need(math.isfinite(energy+load+inertia) and min(energy,load)>=0. and inertia>0.,
         'Energy terms')
    p,f = link.ramp,link.part
    d = p.moment(math.sqrt(2.*energy/inertia),load/inertia)
    twist = math.sqrt(2.*(energy+load*d)/link.K)
    free = d+p.slack+twist
    # Speed bound requires resisting torque >= load during the full-torque
    # part of the history. Check the candidate band for self-consistency.
    kinetic = energy+load*free+.5*load**2/link.K
    rpm = math.sqrt(2.*kinetic/(f['J_micro']*1.e-6))*60./math.tau
    factor = 1. if rpm<f['first_rpm'] else .85 if rpm<f['second_rpm'] else .70
    brake = p.brake*factor
    good = brake>load and rpm<f['max_rpm']
    x = (energy+brake*free+.5*brake**2/link.K)/(brake-load) if good else None
    work = energy+load*x if good else None
    maximum = load+math.sqrt(2.*link.K*kinetic) if good else None
    state = ('speed unresolved' if rpm>=f['max_rpm'] else 'torque unresolved' if brake<=load
             else 'work unresolved' if work>f['work_J'] else 'conditional')
    return dict(K_Nm_rad=link.K,full_gap_deg=link.gap,command_ms=link.wait,slowdown=link.speed_factor,
        rotor_inertia_micro=f['J_micro'],wait_ms=p.wait*1.e3,rise_ms=p.rise*1.e3,
        energy_J=energy,load_Nm=load,inertia_kgm2=inertia,free_deg=math.degrees(d),
        ramp_flex_deg=math.degrees(twist),static_Nm=p.brake,speed_test_rpm=rpm,
        limit_rpm=f['max_rpm'],speed_factor=factor,sliding_Nm=brake,
        final_flex_deg=math.degrees(brake/(2.*link.K)),work_J=work if good else '',
        maximum_spring_Nm=maximum if good else '',travel_deg=math.degrees(x) if good else '',
        status=state,room15=int(state=='conditional' and x<=math.radians(15.)))


@lru_cache(maxsize=8)
def frames(label,axis):
    hashes = {k:v for t in json.loads(co.PROFILES.read_text())['groups'] for k,v in t['traces'].items()}
    item, = [k for k in co.hp.jobs() if k.label==label and k.band==co.hp.REGULAR and
             k.key.startswith('g12_')]
    (_,time,_,w,spring,rotor), = [q for q in co.snapshot(item.key,hashes[item.key],item) if q[0]==axis]
    v2 = 2.*rotor/item.rotor
    need(len(w)>4000 and abs(item.rating-T)<1.e-8 and item.gravity==1.,'Cut input identity')
    return time,w*w,spring,v2,item.rotor


@lru_cache(maxsize=1024)
def available(label,axis,size,ratio,primary=PRIMARY):
    time,w2,spring,v2,rotor = frames(label,axis)
    motor_brake = BRAKES[primary]['J_micro']*1.e-6*12.**2 if primary else 0.
    aux = BRAKES[size]['J_micro']*1.e-6*ratio**2
    e = .5*(J+aux)*w2+spring+.5*(rotor+motor_brake)*v2
    where = int(e.argmax())
    return float(e[where]),float(time[where])*.05,len(e),float(math.sqrt(w2.max()))


@lru_cache(maxsize=256)
def parked(size,ratio,kmin,kmax):
    a = lp.Path(PRIMARY,12,lp.K,.7)
    b = lp.Path(size,ratio,kmax,.7)
    paths = [(replace(a,stiffness=k),replace(b,stiffness=l)) for k,l in product((4000.,lp.K),(kmin,kmax))]
    share,limit,_ = lp.robust(paths,.05,1.,1.)
    return share,min(limit,a.static/1.625,b.static/1.625)


def row(link,label,extra=.1,primary=PRIMARY):
    size,ratio = link.size,link.ratio
    options = [available(label,axis,size,ratio,primary) for axis in 'ab']
    energy,t,_,_ = max(options)
    peak = max(tup[3] for tup in options)
    r = bound(link,energy+extra)
    share,capacity = parked(size,ratio,link.K,lp.K)
    inertia = J+.045+link.ramp.reflected+(BRAKES[primary]['J_micro']*1.e-6*12.**2 if primary else 0.)
    return dict(stroke=label,size=size,ratio=ratio,primary_inertia_size=primary,extra_J=extra,
        driven_inertia_kgm2=inertia,upward_40A_rad_s2=(.08*12.*.9*40.-T)/inertia,
        brake_g=link.part['mass_g'],open_W=link.part['open_W'],pull_W=link.part['pull_W'],
        added_inertia=link.ramp.reflected,axis='AB'[options.index(max(options))],time_ms=t,
        peak_output_rad_s=peak,frames=sum(x[2] for x in options),park_share=share,parked_Nm=capacity,
        parked_ok=int(capacity>=T),**r)

def motion(link,energy,sliding,step,horizon=.16,load=T,inertia=J,side=-1.):
    """Illustrative two-inertia stop. Dry friction uses a sticking impulse.

    The output and freely moving rotor start with equal speed at the output.
    Put all recoverable energy into that motion. This initial condition is
    just one distribution of the energy in the bound, not the worst case.
    """
    p = link.ramp
    need(-1.<=side<=1. and min(step,inertia,p.reflected,p.rise,horizon)>0. and
         min(sliding,load,energy)>=0. and step*math.sqrt(link.K*(1./p.reflected+1./inertia))<.03 and
         abs(round(horizon/step)*step-horizon)<1.e-10,'Brake integration')
    w = v = math.sqrt(2.*energy/(inertia+p.reflected))
    h = .5*p.slack
    x,y = 0.,-side*h
    excursion,high,speed,dissipated,err = 0.,0.,v,0.,0.
    for i in range(round(horizon/step)):
        x += .5*step*w
        y += .5*step*v
        delta = x-y
        torque = link.K*(delta-h if delta>h else delta+h if delta< -h else 0.)
        # Update momentum and solve for the sticking torque capped at this time.
        at = (i+.5)*step
        level = sliding*max(0.,min(1.,(at-p.wait)/p.rise))
        reaction = max(-level,min(level,torque+p.reflected*v/step))
        new = v+(torque-reaction)*step/p.reflected
        dissipated += .5*(v+new)*reaction*step
        v = new
        w += (load-torque)*step/inertia
        x += .5*step*w
        y += .5*step*v
        excursion = max(excursion,abs(x))
        speed = max(speed,abs(v))
        high = max(high,abs(torque))
        residual = .5*(inertia*w*w+p.reflected*v*v+link.K*max(0.,abs(x-y)-h)**2)
        err = max(err,abs(energy+load*x-dissipated-residual))
    return dict(deg=math.degrees(excursion),rpm=speed*link.ratio*60./math.tau,spring_Nm=high,
                work_J=dissipated,error_uJ=err*1.e6,remaining_J=residual)


def compare():
    for size,ratio,k,wait,label in [(90,10,4000.,3.,'slow'),(90,10,4000.,11.,'slow'),
                                    (100,10,4000.,11.,'slow'),(100,10,lp.K,11.,'slow'),
                                    (80,20,4000.,3.,'slow'),(80,20,4000.,3.,'gravity'),
                                    (100,16,12000.,11.,'slow'),(100,18,12000.,3.,'gravity')]:
        link = Link(size,ratio,k,.15,wait)
        ref = row(link,label)
        need(ref['status']=='conditional','Loss of speed comparison')
        for tag,brake in [('envelope',ref['sliding_Nm']),('first band',ref['static_Nm']),
                          ('impact',1.75*link.part['nominal_Nm']*ratio)]:
            low,high = [motion(link,ref['energy_J'],brake,dt) for dt in (8.e-6,4.e-6)]
            need(high['rpm']<link.part['first_rpm'],'Motion exceeds first band')
            yield dict(stroke=label,size=size,ratio=ratio,K_Nm_rad=k,command_ms=wait,
                       resistance=tag,sliding_Nm=brake,bound_deg=ref['travel_deg'],bound_rpm=ref['speed_test_rpm'],
                       bound_Nm=ref['maximum_spring_Nm'],bound_work_J=ref['work_J'],**high,
                       change_deg=abs(high['deg']-low['deg']),change_rpm=abs(high['rpm']-low['rpm']),
                       change_Nm=abs(high['spring_Nm']-low['spring_Nm']))


def grid():
    for size,ratio,k,wait,stroke in product((70,80,90,100),range(8,21,2),(4000.,12000.,lp.K),
                                           (3.,11.),('slow','gravity')):
        yield row(Link(size,ratio,k,.15,wait),stroke)


def restore():
    """Recreate the recorded energy using the original rotor assumptions."""
    import csv
    with (EVIDENCE/'coast-room-cuts.csv').open() as fp:
        original = [r for r in csv.DictReader(fp) if r['gear']=='12' and r['event']=='power' and
                    r['catch']=='90x10_late' and r['gravity_Nm']=='17.28']
    need(len(original)==4,'Motion references')
    for ref in original:
        label = ref['trial'].split('_')[1]
        e,t,samples,_ = available(label,ref['axis'].lower(),90,10,0)
        need(abs(e-float(ref['max_energy_J']))<1.e-8 and
             abs(t-float(ref['at_ms']))<1.e-6 and samples==int(ref['frames']),'Original kinetic energy')
    return len(original)

def verify(record=False,local=False):
    sha = co.support.SOURCES[co.PAPER]
    if local:
        src = ROOT/'docs/datasheets/revc'/(co.PAPER+'.pdf')
        need(src.is_file() and digest(src)==sha, 'Missing or changed Cobot instructions')
    inputs = [HERE/(p+'.py') for p in ('catch_path','coast_room','support','load_path','hold_position')]
    inputs.extend([co.support.TABLE,co.PROFILES,EVIDENCE/'coast-room-cuts.csv'])
    info = dict(inputs={str(p.relative_to(HERE)):digest(p) for p in inputs},
                device=dict(source=PAPER,sha256=sha,pages=[15,16,18]),tables={},
                recovered=restore(),limits=['no powered retest with added inertia','no transmission model for normal work',
                'unknown measured torque over speed','structural capacity and load sharing unresolved'])
    stop = list(compare())
    scales = dict(change_deg=.001,change_rpm=.1,change_Nm=.05,error_uJ=5.)
    for r in stop:
        need(all(r[k]<=tol for k,tol in scales.items()),'Refine friction integration')
        need(all(r[k]<=r['bound_'+k] for k in ('deg','rpm','work_J')) and
             r['spring_Nm']<=r['bound_Nm'],'Counterexample to energy estimate')
    for name,rows in [('grid',list(grid())),('motion',stop)]:
        body = tab([rounded(r) for r in rows])
        save(EVIDENCE/('catch-path-'+name+'.csv'),body,record)
        info['tables'][name] = dict(rows=len(rows),sha256=data_hash(body.encode()))
        print(name,len(rows))
    info['convergence_limits'] = scales
    save(EVIDENCE/'catch-path.json',canonical(info),record)
    print('Checked Cobot instructions' if local else 'SKIPPED local manufacturer hash. Use --local.')


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--record',action='store_true')
    p.add_argument('--local',action='store_true')
    verify(**vars(p.parse_args()))
