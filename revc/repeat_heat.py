"""Screen repeated stationary current requests on three published drive models.

Fixed, unclipped current makes any limit violation a reason for rejection.
Do not predict actual output by extending an already failed trajectory.
"""
from dataclasses import dataclass,replace
from functools import lru_cache
import argparse
import math
import numpy as np
from . import commercial as shop,junction as j,installed_support as ins
from . import contact_heat as local
from .held import HERE,EVIDENCE,canonical,digest,data_hash,need
from .baseline import rounded,tab,save

ON=.2
STEP=15000


@dataclass(frozen=True)
class Use:
    kind:str
    name:str
    gear:int
    cooler:str
    volts:float=37.8
    hz:int=STEP
    ambient:float=40.

    def __post_init__(self):
        need(self.cooler in shop.M[self.name]['cooling'] and self.kind in ('P','arm','H') and
            self.gear in ((8,12) if self.kind=='H' else (shop.PROF[self.kind]['gear'],)) and
            self.volts in (33.6,37.8,42.) and self.hz in (15000,17000,20000,30000),'Repeated trial')

    @property
    def rc(self):
        return shop.M[self.name]['cooling'][self.cooler][:2]

    @property
    def pair(self):
        f=8./self.gear if self.kind=='H' else 1.
        return tuple(f*shop.PROF[self.kind][k] for k in ('continuous','peak'))

    @property
    def wire(self):
        # Use exactly the conductors of the earlier commercial comparison.
        s=ins.Installation('buy',24,ins.rail.LIMITS[str(round(self.volts/4.2))],
                           self.gear if self.kind=='H' else 12,extra='both')
        _,_,phases=ins.ip.h.groups(s.plan.layout,s.wire)
        cards=ins.ip.loads(s,phases,'peak',ins.dist.REFERENCE,s.wire)
        return next(m for m in cards if m.k==self.kind)

    @property
    def path(self):
        w=self.wire
        return j.PATH_R[self.kind]+w.wire+w.terminal

    def info(self):
        return dict(job=self.kind,model=self.name,gear=self.gear,cooling=self.cooler,
                    ambient_C=self.ambient,voltage_V=self.volts,Hz=self.hz,path_mohm=1000*self.path,
                    base_A=self.pair[0],pulse_A=self.pair[1])


def times(period,refine=1):
    """Refine the cooling interval close to falling current."""
    need(period>ON and type(refine) is int and refine>=1,'Pulse timing')
    boundaries=[0.,ON]
    for t in (.4,1.,2.,4.):
        if t<period:
            boundaries.append(t)
    boundaries.append(period)
    steps=[]
    for k,(l,h) in enumerate(zip(boundaries,boundaries[1:])):
        n=(20 if k==0 else 10)*refine
        steps.extend([(h-l)/n]*n)
    need(abs(sum(steps)-period)<1.e-9,'Cycle timing')
    return tuple(steps),20*refine


@lru_cache(maxsize=96)
def dynamics(name,plate,dt,coupled=True):
    """Map all constant heat slices into the periodic start and transitions."""
    thermal,h=j.network(name,plate,coupled)
    step=[thermal.step(t) for t in dt]
    # Weight each load by the decay between its end and cycle close.
    end=np.eye(len(thermal.A))
    blocks=[]
    for F,G in reversed(step):
        blocks.append(end@G)
        end=end@F
    start=np.linalg.solve(np.eye(len(end))-end,np.hstack(blocks[::-1]))
    return tuple((f.T,g.T) for f,g in step),start,h


def wave(q,model):
    step,start,h=model
    count,n,m=q.shape
    need(count==len(step) and m==6,'Heat pattern')
    initial=(start@q.transpose(0,2,1).reshape(count*m,n)).T
    x=initial
    offset=np.empty((count+1,n,m))
    offset[0]=x@h.T
    for k,(f,g) in enumerate(step):
        x=x@f+q[k]@g
        offset[k+1]=x@h.T
    need(np.max(np.abs(x-initial))<1.e-7,'Unclosed periodic state')
    return offset


def board(u,dt,n):
    """Direct air-to-board first-order solution at every interval endpoint."""
    r,c=u.rc
    low,high=[shop.loss_w(u.name,u.volts,u.hz,i) for i in u.pair]
    end=u.ambient+local.reservoir(r,c,low,high,ON,sum(dt))
    low0=u.ambient+low*r+(end-u.ambient-low*r)*math.exp(-(sum(dt)-ON)/(r*c))
    values=[low0]
    for k,t in enumerate(dt):
        eq=u.ambient+r*(high if k<n else low)
        values.append(eq+(values[-1]-eq)*math.exp(-t/(r*c)))
    need(abs(values[0]-values[-1])<1.e-7 and abs(end-values[n])<1.e-7,'Unclosed board')
    return np.array(values)


def coefficients(u,grid):
    angle=np.arange(grid)*math.tau/grid
    additions=j.duty_term(u.name,angle,u.volts,u.path)
    def data(i):
        base=j.distribution(u.name,u.volts,u.hz,i,angle)
        return tuple(x+i**3*d for x,d in zip(base,additions))
    return tuple(data(i) for i in u.pair)


def estimate(u,period,grid=36,refine=1,coupled=True):
    dt,n=times(period,refine)
    sensor=board(u,dt,n)
    b=sensor[:,None,None]
    fixed,change=coefficients(u,grid)
    coeff=tuple(np.concatenate((np.broadcast_to(y,(n,)+y.shape),
                   np.broadcast_to(x,(len(dt)-n,)+x.shape))) for x,y in zip(fixed,change))
    models=[dynamics(u.name,side,dt,coupled) for side in (False,True)]
    state=np.broadcast_to(b,(len(dt)+1,grid,6))
    # Evaluate the positive resistance feedback on the mean of the two
    # ends of each slice. Solve the periodic state exactly for that heat.
    for k in range(50):
        q=j.watts(u.name,coeff,.5*(state[:-1]+state[1:]))
        value=b+np.maximum(0.,np.maximum(*(wave(q,model) for model in models)))
        err=np.max(np.abs(value-state))
        state=value
        if err<1.e-6:break
    else:
        raise RuntimeError('Periodic resistance feedback failed')
    return np.r_[0.,np.cumsum(dt)],sensor,state,n,k+1


def limits(u,current):
    allowed=j.limit_temps(u.name,current)
    return min(allowed[0],shop.M[u.name]['maxTemp']),min(allowed[1],shop.M[u.name]['maxJunctionTemp'])


def margin(u,t,h,current):
    a,b=limits(u,current)
    return min(a-t,b-h)


def steady(u,n=72):
    i=u.pair[0]
    t,h,_=j.common(u.name,u.volts,u.hz,u.cooler,u.ambient,
                   math.tau*np.arange(n)/n,True,i,u.path)
    return t,float(h.max()),float(margin(u,t,h.max(),i))


def screen(u,period,grid=36,refine=1,coupled=True):
    t,h,base=steady(u)
    row=dict(**u.info(),period_s=period,steady_board_C=t,steady_hot_C=h,steady_margin_K=base,
        board_C='',end_hot_C='',max_hot_C='',worst_angle_deg='',demand_margin_K='',
        first_miss_s='',limit='',iterations='',status='steady unavailable')
    if base<0.:
        return rounded(row)
    times_,sensor,values,n,it=estimate(u,period,grid,refine,coupled)
    high=values.max(axis=(1,2))
    # Include both sides of a step. Check recovery as well as the high part.
    m=[]
    for k in range(len(times_)):
        lim=limits(u,u.pair[int(k<=n)])
        m.append((lim[0]-sensor[k],lim[1]-high[k]))
    missed=[t for t,mins in zip(times_,m) if min(mins)<0.]
    worst,kind=np.unravel_index(np.argmin(m),(len(times_),2))
    angle=np.unravel_index(np.argmax(values[worst]),values[worst].shape)[0]
    row.update(board_C=float(sensor.max()),end_hot_C=float(high[n]),max_hot_C=float(high.max()),
        worst_angle_deg=float(angle*360./grid),demand_margin_K=float(m[worst][kind]),
        first_miss_s=float(missed[0]) if missed else '',iterations=it,
        limit=('board','switch')[kind],status='demand outside envelope' if missed else 'thermal screen')
    return rounded(row)


def cooling_failure(u):
    """Board-only threshold on loss of forced air at the steady hold.

    Assume natural convection data would apply instantly, leave the
    startup and winding current limits untouched. Earlier junction or
    control limits remain possible.
    """
    need(u.cooler.startswith('fan_'),'Not a fan case')
    t,h,m=steady(u)
    r,c,_=shop.M[u.name]['cooling']['none']
    p=shop.loss_w(u.name,u.volts,u.hz,u.pair[0])
    end=u.ambient+r*p
    lim=limits(u,u.pair[0])[0]
    seconds=''
    if m<0.:
        result='steady unavailable'
    elif end<=lim:
        result='no board crossing'
    else:
        result='board crossing'
        seconds=r*c*math.log((end-t)/(end-lim))
        need(seconds>=0 and abs(end-(end-t)*math.exp(-seconds/(r*c))-lim)<1.e-6,'Thermal crossing')
    return rounded(dict(**u.info(),watts=p,before_C=t,prior_junction_C=h,
        prior_margin_K=m,natural_C=end,threshold_C=lim,board_s=seconds,state=result))


def options():
    for job,name,g,cooler in [
        ('H','x1',8,'fan_12v'),('H','x1',12,'fan_12v'),('H','x1',12,'fan_5v'),
        ('H','x1',12,'4030sink'),('H','x1',12,'none'),('H','n1',12,'fan_5v'),
        ('arm','x1',8,'none'),('arm','x1',8,'fan_5v'),('arm','n1',8,'fan_5v'),
        ('P','c1',10,'none'),('P','c1',10,'fan_5v')]:
        u=Use(job,name,g,cooler)
        yield u
        yield replace(u,ambient=50.)
        if (job,g,cooler) in [('H',12,'fan_12v'),('H',8,'fan_12v'),('arm',8,'none'),('P',10,'none')]:
            yield replace(u,volts=33.6)
            yield replace(u,volts=42.,hz=17000 if job=='H' and g==8 else 15000)
        if name in ('n1','c1'):
            yield replace(u,hz=int(shop.M[name]['defaultPwm']))


def studies():
    rows=[]
    checked=[]
    failed=[]
    for u in options():
        if u.cooler.startswith('fan_'):
            failed.append(cooling_failure(u))
        for period in (.5,2.,10.):
            coarse=screen(u,period)
            fine=screen(u,period,72,2) if coarse['steady_margin_K']>=0. else coarse
            rows.append(fine)
            if fine['steady_margin_K']>=0.:
                dc=fine['demand_margin_K']-coarse['demand_margin_K']
                dh=fine['max_hot_C']-coarse['max_hot_C']
                need(abs(dc)<.35 and abs(dh)<.35 and coarse['status']==fine['status'],
                     'Changed repeated classification')
                checked.append(rounded(dict(**u.info(),period_s=period,margin_change_K=dc,
                   coarse_hot_C=coarse['max_hot_C'],fine_hot_C=fine['max_hot_C'],
                   change_K=dh,coarse_first_s=coarse['first_miss_s'],fine_first_s=fine['first_miss_s'])))
    return {'cycles':rows,'density':checked,'fan':failed}


def verify(record=False):
    files=[HERE/x for x in ('repeat_heat.py','contact_heat.py','thermal.py','junction.py',
        'commercial.py','installed_support.py','installed_power.py','harness.py','rail_choice.py',
        'evidence/rail-choice-commercial.csv','reference/mjbots/heat.json','reference/mjbots/points.json')]
    meta=dict(mjbots=shop.REV,inputs={str(x.relative_to(HERE)):digest(x) for x in files},
              profile=digest(shop.PROFILES),tables={})
    sets=studies()
    for k,rows in sets.items():
        out=tab(rows)
        save(EVIDENCE/('repeat-heat-'+k+'.csv'),out,record)
        meta['tables'][k]=data_hash(out.encode())
        print(k,len(rows))
    save(EVIDENCE/'repeat-heat.json',canonical(meta),record)
    for flag in ('steady unavailable','demand outside envelope','thermal screen'):
        print(flag,sum(z['status']==flag for z in sets['cycles']))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true')
    verify(parser.parse_args().record)
