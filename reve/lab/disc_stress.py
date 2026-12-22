"""Independent geometry, wiring and drift challenges. No drive or primary-angle loop."""
from dataclasses import replace
from types import SimpleNamespace
from itertools import product
import argparse
import numpy as np
from . import disc_held as held
from .disc_held import T,orig,d,disc_map,r,p,check

INPUTS=[*held.INPUTS,held.__file__,__file__]
IDS=range(11140,11148)


def geometry():
    """Recover the beam bearing by subtracting the center in laboratory coordinates."""
    result=[]
    theta=np.linspace(-T,T,16001)
    for u,alpha,delta in product((.05,.15,.30),(.1,.3,1.7),(0,.006)):
        b=.98
        center=u*np.exp(1j*(theta+b))
        errors=[]
        analytic=[]
        for a in (alpha,alpha+np.pi+delta):
            vector=11*np.exp(1j*a)-center
            measured=-np.angle(vector*np.exp(-1j*a))
            errors.append(measured)
            analytic.append(r.shift(theta-a,u/11,b))
        residual=np.max(abs(np.array(analytic)-errors))
        check(residual<2.e-15,'rays')
        peak=lambda x:np.max(np.abs(x))/r.DEG
        e=u/11
        # Opposite heads cancel odd terms in -arg(1-z) = Im sum z^n/n.
        # The leading remaining factor is 1/2. Include axis placement error.
        upper=.5*(np.arcsin(e*e)+delta*e/(1-e))/r.DEG
        dual=peak(np.mean(errors,axis=0))
        check(dual<=upper+1.e-10 and abs(peak(errors[0])-np.arcsin(e)/r.DEG)<1.e-6,'geometry bound')
        result.append(dict(e_mm=u,axis=alpha,opposition_error=delta,single_deg=peak(errors[0]),
            pair_deg=dual,bound_deg=upper,difference_rad=residual))
    return result


def shapes():
    for kind,da,db in [('K',55,75),('P',75,75)]:
        for a,b,c in product((-da,0,da),(-db,0,db),(-60,0,60)):
            try:w=r.intervals((180+a)/360,(180+b)/360,c/360)
            except ValueError:legal=0
            else:legal=1
            spacing=90-abs(c)-(abs(a)+abs(b))/2
            if spacing>0:check(legal,'safe order')
            gap=np.min(np.diff(np.r_[w,w[0]+1]))*360 if legal else ''
            yield dict(kind=kind,a=a,b=b,phase=c,legal_order=legal,spacing_deg=gap,
                conservative_gap=spacing,fastest_ns=1.e9/30000*gap/360 if legal else '')


def sample(motor,i,magnetic=0.):
    x=p.setup(motor,'core','local','challenge',i)
    x=replace(x,machine=replace(x.machine,pitch=magnetic))
    return SimpleNamespace(lot='challenge',index=i,b=SimpleNamespace(motor=motor),d=SimpleNamespace(plant=x))


def recorded(x,disc,case):
    c,line,dark=r.turn(x,disc)
    if case=='swap_leads':
        # Reverse two line connections. Counted direction stays mechanical.
        line=-line[:,[2,1,0]]
        dark=-dark[:,[2,1,0]]
    if case=='rotate_leads':
        line=np.roll(line,1,axis=1)
        dark=np.roll(dark,1,axis=1)
    if case=='missing_edge':c[len(c)//2:]-=4
    if case=='missing_phase':line[:,0]=0.
    if case=='dark':line.fill(0.)
    n=disc.edges
    pairs=d.c.learn.winding(x.b.motor).pairs+int(case=='configured')
    return disc_map.estimate(n,c,line,dark,pairs)


def accuracy(x,disc,q,mode):
    """Unseen reverse sweep, four turns. Compare external shaft phase against a primary of zero error."""
    m=x.d.plant.machine
    speed=-100.
    t=np.arange(int(4*T/(abs(speed)*d.sc.SLOT)))*d.sc.SLOT
    def move(u):return speed*u,np.full_like(u,speed)
    theta=move(t)[0]
    if mode=='inverted_center':disc=replace(disc,bearing=disc.bearing+np.pi)
    slip=disc.jitter
    if mode=='shifted_mount':slip+=r.DEG*1.5
    if mode=='crept_mount':slip+=r.DEG*.5
    if mode=='spin':slip+=np.linspace(0.,1.5*r.DEG,len(t))
    raw=sum(disc.observe(move,t,slip))
    if mode=='dropped_cycle':raw[len(raw)//3:]+=4
    if mode=='dirt':
        # A missed cycle repeated once each turn.
        raw+=4*np.floor(t*abs(speed)/T).astype(int)
    target=m.axis(theta)*m.order
    def test(codes,gap):
        ref=d.gate.units(target)
        angle=d.gate.distance(codes,ref)
        travel=np.zeros(len(ref),np.int32)
        for n in (12,48):
            distance=d.gate.distance(codes[n:]-codes[:-n],ref[n:]-ref[:-n])
            travel[n:]=np.maximum(travel[n:],distance)
        risk=d.first((angle>4608)|(travel>gap))
        return [np.sqrt(np.mean((angle/65536*360.)**2)),angle.max()/65536*360.,travel.max()/65536*360.,risk]
    gap=disc_map.limit(disc.edges,len(disc.heads),m.pairs) if disc.name!='capacitive' else 1536
    original=test(d.gate.units(q.register.radians(raw)),gap)
    final=test(q.table()[raw%disc.edges].astype(np.int32),gap)
    return dict(zip(METRICS,original+final,strict=True))


METRICS=[a+'_'+b for a in ('plain','fitted') for b in ('rms_deg','worst_deg','travel_deg','alarm')]


def study(motor,i,kind):
    for problem in ('base','pitch','swap_leads','rotate_leads','configured','missing_edge','missing_phase','dark'):
        x=sample(motor,i,.12 if problem=='pitch' else 0.)
        m=x.d.plant.machine
        disc=r.device(x,kind)
        item=dict(id=i,motor=motor,pairs=m.pairs,kind=kind,problem=problem,eccentricity_mm=disc.e)
        try:q=recorded(x,disc,problem)
        except ValueError as exc:
            yield dict(**item,mode='none',refused=1,why=str(exc),orientation_error='',fit_deg='',
                        **dict.fromkeys(METRICS,''))
            continue
        modes=('clean',)
        if problem=='base':
            modes+=('dropped_cycle','dirt','crept_mount','shifted_mount','spin')
            if kind!='capacitive':modes+=('inverted_center',)
        for mode in modes:
            yield dict(**item,mode=mode,refused=0,why='',orientation_error=int(m.order!=q.register.hand),
                fit_deg=q.size_rad/r.DEG,**accuracy(x,disc,q,mode))


def accel():
    # Geometry only. The interval alarm sees a perfect primary sensor.
    for motor,i,dt in product(('M83','D50','MAD','BW'),IDS,(25,125,250,500,1000,2000)):
        x=sample(motor,i)
        disc=r.device(x,'capacitive')
        head=replace(disc.heads[0],delay=dt*1.e-6)
        disc=replace(disc,heads=(head,))
        counts,lines,dark=r.turn(x,disc)
        m=x.d.plant.machine
        q=r.reg.register(disc.edges,counts,lines,dark,d.c.learn.winding(motor).pairs)
        for rpm in (500.,2000.,4000.):
            t=np.arange(1201)*d.sc.SLOT-.01
            def move(u):
                v=rpm*T/60
                r0=.00075
                s=u/r0
                return v*(u-.425*r0*(s+np.logaddexp(s,-s))),v*(1.-.425*(1.+np.tanh(s)))
            a,v=move(t)
            raw=sum(disc.observe(move,t,disc.jitter))
            reference=d.gate.units(m.axis(a)*m.order)
            est=d.gate.units(q.radians(raw))
            gap=d.gate.distance(reference,est)
            lag=max(d.gate.distance(est[n:]-est[:-n],reference[n:]-reference[:-n]).max() for n in (12,48))
            yield dict(id=i,motor=motor,lag_us=dt,rpm=rpm,peak_rad_s2=np.max(abs(np.diff(v)))/d.sc.SLOT,
                       peak_deg=max(gap)*360./65536,window_deg=lag*360./65536,
                       veto=int(max(gap)>4608 or lag>1536))


def run(record=False):
    cases=[]
    for i,motor,kind in product(IDS,d.c.DUTY,('K','KK','P','PP')):
        cases.extend(study(motor,i,kind))
    data=list(accel())
    files=orig.cc.write('disc_stress',[('trials',cases,True),('lag',data,False),('shapes',list(shapes()),False),
                                     ('geometry',geometry(),False)],record)
    orig.receipt('disc_stress',INPUTS,dict(lot='challenge',ids=list(IDS),rows=len(cases),lag=len(data)),record,files)
    print('mount / observer histories',len(cases),'capacitive',len(data))


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    run(**vars(ap.parse_args()))
