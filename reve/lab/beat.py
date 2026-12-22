"""Measure input amplification at six times the motor electrical frequency."""
import argparse
from . import inlet as u
from .inlet import r,d,f,p,DT,PART,np,replace,receipt,EVIDENCE,get_context,check,product

INPUTS=[*u.INPUTS,u.__file__,EVIDENCE/'inlet.json','docs/rev-e/BEAT-TEST.md',__file__]
CANDIDATES=('original','sine','shaped','gentle','five','three','remote')
VELOCITIES=(12.,16.,18.,20.,21.,22.,23.,24.,25.,26.,27.,28.,30.,32.)
DEVICES=(10064,10070,10071,10072,10073,10074,10075)
CASES=tuple(product(DEVICES,VELOCITIES))


def alternative(x):
    # Remove magnetic ripple, keeping the same sensor, winding and fundamental.
    # Recollect calibration, don't pass the real gradient to the controller.
    rotor=x.d.plant
    m=rotor.machine
    new=replace(rotor,machine=replace(m,wave=tuple((j,0.,a)for j,b,a in m.wave)))
    t=p.c.p.observations(f.ENC,new,x.lot,x.index,'plain')
    a=p.c.s.coast.review(t[:4],t[4:],new.case,'detail')
    why=a.warning(new.case)
    return p.c.prepare(f.ENC,x.lot,x.index,x.b,p.c.s.Fit(new,a.model,not why,why))


def transfer(wire,omega):
    Z=wire.esr+1./(1j*omega*wire.cap)
    return Z/(Z+wire.R+1j*omega*wire.L)


def field(extra,until,hz):
    # Recover bridge draw directly from the pole solution. Its current
    # sample is the interval mean. Cable samples are interval ends.
    time=extra['age']
    end=int(np.searchsorted(time,until-1.e-12))+1
    check(end<len(time) and abs(time[end-1]-until)<1.e-10,('window',time[-1],end,len(time),until))
    t=time[:end]
    span=np.diff(np.r_[0.,t])
    midpoint=t-.5*span
    weights=np.sin(np.pi*midpoint/until)**2*span
    weights/=sum(weights)
    w=2.*np.pi*hz
    phasor=2.*weights*np.exp(-1j*w*midpoint)
    cable=extra['amp'][:end]
    line=.5*(cable+np.r_[cable[0],cable[:-1]])
    bridge=extra['draw'][:end]
    return line@phasor,bridge@phasor


def setup(i,speed):
    lot='confirmation' if i==10064 else 'selection'
    return f.prepare(lot,i,'M83',8,speed)


def run_case(i,z,x,cmd,parts,tag,circuit,slope=8,scope=False):
    a,end=parts['push']
    start=a+100
    stop=start+200
    when=start*DT
    meter=160000 if scope else 0
    base=replace(circuit,low=12.,high=64.,alarm=0)
    if scope:base=replace(base,start=when,resolution=1.e-6,after=42.)
    shaped=r.apply(cmd,slope)
    code,w,t,m,extra=f.evaluate(base,x,z,shaped,meter)
    hz=z.gear*z.velocity*x.d.plant.machine.pairs*6/(2*np.pi)
    w0=1./np.sqrt(circuit.cap*circuit.L)
    pole=transfer(circuit,2.*np.pi*hz)
    result=dict(device=i,lot=x.lot,mode=tag,velocity=z.velocity,K=x.d.m.K,valid=int(x.d.accepted),
       w_bound=d.l.limit(x,z,40.)/z.gear,frequency=hz,natural=w0/(2*np.pi),
       gain=abs(pole),code=code,L=base.L,R=base.R,esr=base.esr,cap=base.cap,
       phase=m['peak'],minimum=m['minimum'],maximum=m['maximum'],
       limit=max(m['draw'],-m['reverse']))
    if code:return result,[]
    steady=slice(start,end)
    peak_idx=int(np.argmax(t['forward']))
    values=t['line'][steady]
    X=np.arange(len(values))*DT
    s=w['torque'][steady]
    h=w['q'][steady]
    def ac(signal):
        # Simultaneous least squares fit removes non-integer periods of DC.
        angle=2.*np.pi*hz*X
        design=np.column_stack([np.ones(len(X)),np.cos(angle),np.sin(angle)])
        c=np.linalg.lstsq(design,signal,rcond=None)[0]
        return np.linalg.norm(c[1:])
    rms=np.sqrt(np.mean(t['line2'][steady])/DT)
    result.update(largest=max(t['forward'][steady]),at=(peak_idx-a)*DT,
                line_rms=rms,average=np.mean(t['source'][steady])/DT/base.volts,
                line6=ac(values),torque6=ac(s),torque=np.mean(s),q6=ac(h),q=np.mean(h),
                ripple=np.sqrt(np.mean(t['ripple2'][steady])/DT),
                ok=int(rms<=30. and m['peak']<=72. and result['limit']<36. and
                         result['minimum']>=40.4 and result['maximum']<=47.))
    trace=[]
    if scope:
        l,g=field(extra,(stop-start)*DT,hz)
        result.update(scope=len(extra['age']),pole_line=abs(l),pole_bridge=abs(g),
                    vector_error=abs(l-g*pole),difference=abs(l)-abs(g*pole))
        if i==10064 and z.velocity==24.:
            trace=[dict(mode=tag,tick=j-a,line=t['line'][j],volts=t['terminal'][j],
                    average=t['source'][j]/DT/base.volts,phase_q=w['q'][j],
                    torque=w['torque'][j],demand=shaped[j,3])for j in range(a-20,end+40)]
    return result,trace


def evaluate(job):
    i,speed=job
    x,z,cmd,parts=setup(i,speed)
    extra=alternative(x)
    data=[];scope=[]
    for key in CANDIDATES:
        cable=PART.profile('remote' if key=='remote' else 'short','hot',8,
                             {'five':5,'three':3}.get(key,4))
        row,values=run_case(i,replace(z,shape=7) if key=='shaped' else z,
              extra if key=='sine' else x,cmd,parts,key,cable,4 if key=='gentle' else 8,
              scope=(i==10064 or speed in (16.,24.,28.)))
        data.append(row);scope+=values
    return data,scope


def collect(items,fn,workers):
    check(1<=workers<=4,'workers')
    groups=[];details=[]
    with p.j.extended(),get_context('fork').Pool(workers)as pool:
        for i,(part,series)in enumerate(pool.imap(fn,items),1):
            groups+=part;details+=series
            if i%12==0:print(i,len(items),len(groups),flush=True)
    return groups,details


def run(record=False,workers=1):
    tool=r.library()
    r.connect()
    data,scope=collect(CASES,evaluate,workers)
    files=p.cc.write('beat',[('tests',d.l.h.land.columns(data),True),
                              ('pulse',scope,True)],record)
    receipt('beat',INPUTS,dict(build=tool,sweeps=len(data)),record,files)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    cli.add_argument('--workers',type=int,default=1)
    run(**vars(cli.parse_args()))
