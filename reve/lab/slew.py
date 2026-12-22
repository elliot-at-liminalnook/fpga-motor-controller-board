"""Exposed motors on a time-varying supply with independently adjustable stop time."""
import argparse
import ctypes as ct
from itertools import product
from multiprocessing import get_context
import numpy as np
from . import sag as d
from .sag import p,s,a,h,EVIDENCE,check,passive,OUT,ROOT,build,digest,receipt

INPUTS=[*d.INPUTS,d.__file__,'docs/rev-e/SLEW-TEST.md',__file__,
           EVIDENCE/'sag.json',EVIDENCE/'sag-states.csv.gz']
PROFILE=SINK=None
FULL=42.
UNIT=d.SLOT*1.e6
WINDOW=60
SETUP="""
static thread_local double onset=0.,duration=0.,level=42.;
static thread_local int denser=1;
extern "C" void disturbance(double at,double width,double end,int refine){
    onset=at;duration=width;level=end;denser=refine;
}
inline double volts_at(double t) {
    if(t<onset)return 42.;
    if(t>=onset+duration)return level;
    return 42.+(level-42.)*((t-onset)/duration);
}
"""


def prepare():
    info=d.library()
    folder=OUT/'slew'
    folder.mkdir(exist_ok=True)
    base=OUT/'dip'
    wanted=None
    for file,key in info['source'].items():
        src=base/file
        check(digest(src)==key,'changed input')
        code=src.read_text()
        if file=='probe.hpp':
            code=a.changed(code,('ran>begin_period+6','ran>begin_period+'+str(WINDOW)),
                          ('struct Tap {',SETUP+'\nstruct Tap {'))
        if file=='terminal.hpp':
            code=a.changed(code,
               ('int parts=p.slices;', '''int parts=p.slices;
            const double tslot=(interrupt::ran-1-interrupt::begin_period)*carrier;
            if(tslot>=-1.e-15){
                for(double t:{interrupt::onset,interrupt::onset+interrupt::duration})
                    if(t>tslot+now+1.e-14 && t<tslot+until-1.e-14)until=t-tslot;
                parts*=interrupt::denser;
            }'''),
               ('Point mid=at(ref,base+(now+.5*width));','''Point mid=at(ref,base+(now+.5*width));
                rail=interrupt::volts_at(tslot+now+.5*width);
                pole.limit=p.clamp/rail;'''))
        if file.endswith('.cpp') and 'push_axis.hpp' in code:
            check(wanted is None,'extra target')
            wanted=folder/file
        (folder/file).write_text(code)
    # Imposed low-resistance source beyond the passive bridge. Keep
    # the capacitor study separate. Integrate terminal energy into an
    # external source exactly at the same backward-Euler step.
    other=folder/'supply.cpp'
    model=a.changed((ROOT/passive.CPP).read_text(),
       ('"switched.hpp"','"../../lab/switched.hpp"'),
       ('double *score) {','double *score,const double *sag) {'),
       ('double d=dt*omega*s.p;','''double elapsed=sag[0]+(k-.5)*dt;
        vc=elapsed>=sag[1]?sag[2]:42.+(sag[2]-42.)*(elapsed/sag[1]);
        double d=dt*omega*s.p;'''),
       ('(h.esr+dt/h.Cdc)','h.esr'),
       ('double day=dt*dc/h.Cdc;', 'double day=0.;'),
       ('v.stored=.5*h.Cdc*(vc-u.v)*(vc+u.v);','v.stored+=dt*vc*dc;'),
       ('s.line()*std::abs(omega)<vc','s.line()*std::abs(omega)<sag[2]'),
       ('stride,values);','stride,values,p+24);'))
    other.write_text(model)
    _,settings=build('slew',[wanted,other],shared=True)
    return dict(settings=settings,base=info,
            sources={k:digest(folder/k)for k in [*info['source'],other.name]})


def connect():
    global PROFILE,SINK
    d.connect()
    so=OUT/'bin/slew.so'
    d.DRIVER=p.connect(so)
    d.TAP=ct.CDLL(str(so))
    d.TAP.sample_cut.restype=None
    d.TAP.sample_cut.argtypes=[ct.c_void_p,ct.c_int,ct.c_void_p]
    d.TAP.sag_start.restype=None
    d.TAP.sag_start.argtypes=[ct.c_int]
    PROFILE=d.TAP.disturbance
    PROFILE.restype=None
    PROFILE.argtypes=[ct.c_double]*3+[ct.c_int]
    SINK=passive.connect(so)


def voltage(t,us,floor):
    return np.where(np.asarray(t)<0.,FULL,
           FULL+(floor-FULL)*np.minimum(t/us,1.) if us else floor)


def stops(offset,us,floor):
    # Take the first sample strictly below the floor. Its value is read
    # one tick later. Include a final active interval before removal.
    t=50.*np.arange(18)-offset
    first=s.first(voltage(t,us,floor)<41.75-1.e-10)
    check(first>=0,'no digital sample')
    return dict(sampled=50.*(first+2),early=offset+.25*us/(FULL-floor)+2.,
         fast=offset+2.*us/(FULL-floor)+2.,mid=offset+2.*us/(FULL-floor)+5.,
         slow=offset+2.*us/(FULL-floor)+10.)


def trial(x,z,at,offset,us,floor,inputs,times,mesh):
    cells=np.ceil(np.round(np.array(list(times.values()))/UNIT,11)).astype(int)
    last=int(max(cells))
    check(min(cells)>0 and last<=WINDOW,'capture length')
    fractions=np.asarray(list(times.values()))/UNIT-cells+1.
    marks=np.unique(np.minimum(1.,np.round(np.r_[fractions,1.],11)))
    check(marks[0]>1.e-8,'capture at a carrier boundary')
    length=at+(last+2)//3
    # Keep the original acquisition length. It fixes the independent
    # encoder clock phase and sensor noise sequence in the test fixture.
    matrix=inputs.copy()
    matrix[:,4]=voltage(50.*(np.arange(len(inputs))-at)-offset,us,floor)
    matrix[:,5]=np.roll(matrix[:,4],1)
    matrix[0,5]=FULL
    capture=np.full((WINDOW,len(marks),17),np.nan)
    PROFILE(offset*1.e-6,us*1.e-6,floor,mesh)
    d.TAP.sag_start(at*3)
    d.TAP.sample_cut(capture.ctypes.data,len(marks),marks.ctypes.data)
    try:code,w=p.evaluate(d.DRIVER,x,z,matrix)
    finally:d.TAP.sample_cut(None,0,None)
    n=len(w['q'])
    check(n>=at and (n>=length or code),'partial trial')
    peak=max(w['peak'][:at])
    state=a.params(x,z,inputs,w,at)
    for rule,delay,frac,count in zip(times,times.values(),fractions,cells,strict=True):
        fields=state.copy()
        current=capture[count-1,np.argmin(abs(marks-frac))]
        aborted=not np.isfinite(current).all()
        if aborted:
            check(code and n*50.<=(at*50.+delay),'short observation')
            fields=a.params(x,z,inputs,w,n)
            amp=max(w['peak'])
            stop=50.*(n-at)
            energy=w['magnetic'][n-1]
            action=0
        else:
            q,u,cx,cy,_,_,speed,_,_,duration,_,energy,_,_,_,_,active=current
            stop=(count-1)*UNIT+duration*1.e6
            check(abs(stop-delay)<1.e-7,'requested stop')
            if count%3==0 and abs(frac-1.)<1.e-10:
                check(abs(w['tail_q'][at+count//3-1]-q)<1.e-8,'full step q')
            fields.update(q=q,u=u,angle=np.arctan2(cy,cx),omega=speed)
            amp=max(peak,current[7],np.max(capture[:count-1,-1,7],initial=0.))
            action=int(active)
        elapsed=stop-offset
        check(elapsed>=-1.e-9,'premature drive fault')
        fields['bus']=float(voltage(max(0.,elapsed),us,floor))
        yield fields,dict(policy=rule,planned=delay-offset,elapsed=elapsed,pre_A=amp,stored=energy,
            cut_V=fields['bus'],transition=action,first_fault=code if aborted else 0)


def release(fields,t,us,floor,mesh):
    step=200.e-9/mesh
    path=passive.Circuit()
    isolated,_=passive.study(d.STOP,fields,step,.002,path)
    n=round((.002+max(0.,(us-t['elapsed'])*1.e-6))/step)
    score=np.zeros(len(passive.STATS))
    row=np.r_[passive.args(fields,path),t['elapsed']*1.e-6,us*1.e-6,floor]
    ok=SINK(row,step,n,score,np.zeros((1,len(passive.TRACE))),0)
    fed=dict(zip(passive.STATS,score,strict=True))
    check(ok==0 and np.isfinite(score).all() and
       fed['residual_J']<2.e-8*(1.+fed['cap_J']+fed['path_J']),'absorbed energy')
    result={}
    for k,item in [('open',isolated),('fed',fed)]:
        check(abs(item['initial_J']-t['stored'])<1.e-9,'entry energy')
        peak=max(t['pre_A'],item['phase_A'])
        result.update({k+'_'+key:v for key,v in dict(amp=item['phase_A'],ending=item['last_A'],
                peak=peak,over=int(peak>72.),bus=item['terminal_V'],
                loss=item['path_J']+item['rectifier_J']+item['esr_J'],
                out=item['cap_J'],artificial=item['numerical_J'],residual=item['residual_J']).items()})
    return result


def jobs():
    for i in range(9888,9894):
        for ratio,speed in ((8,24.),(8,30.),(8,34.),(12,20.),(12,24.),(12,26.)):
            r=p.cohort.rng('confirmation',i,'fault',55030+100*ratio+round(speed))
            offset=r.uniform(0.,50.)
            start=int(r.integers(3,34))
            for floor,modes in [(25.2,[0.,25.,50.,100.,250.,1000.,5000.]),(8.,[0.,250.,1000.])]:
                for us in modes:
                    yield i,ratio,speed if i%2 else -speed,floor,us,start,offset


def subject(i,ratio,speed):
    z=h.explicit(p.Load(motor='M83',stage='G',gear=ratio,velocity=speed,
                clean=False,span=100.,factor_L=.55,factor_R=1.15,plateau=.05))
    x=p.configuration(d.ENC,'confirmation',i,z)
    check(x.d.accepted,'profile')
    parts,inputs=p.command(z)
    inputs[:,3]*=8./ratio
    return x,z,inputs,parts['push'][0]


def study(job):
    idx,(i,ratio,speed,floor,us,start,offset)=job
    x,z,inputs,first=subject(i,ratio,speed)
    limits=a.boundaries(x,z)
    allowed=abs(speed*ratio)<=limits['mapped']
    case=dict(id=idx,device=i,gear=ratio,velocity=speed,admit=int(allowed),floor=floor,
               fall=us,offset=offset,start=start)
    times=stops(offset,us,floor)
    for mesh in [1,4] if i==9888 and (ratio,speed) in ((8,-30.),(12,-24.)) else [1]:
        for fields,note in trial(x,z,first+start,offset,us,floor,inputs,times,mesh):
            yield dict(**case,mesh=mesh,**note,**release(fields,note,us,floor,mesh))


def group(job):
    return list(study(job))


def replay():
    with d.gzip.open(EVIDENCE/'sag-states.csv.gz','rt') as f:
        old=[t for t in d.csv.DictReader(f) if t['original']=='-1' and t['us']=='0' and
             t['step_ns']=='100.0' and t['device']=='9850' and t['mode']=='isolated' and
             t['stop'] in ('3','4','18','36')]
    check(len(old)>=12,'original comparison')
    out=[]
    for i in sorted(set(t['id'] for t in old)):
        rows=[t for t in old if t['id']==i]
        x,z,inputs,first=subject(9850,int(rows[0]['ratio']),float(rows[0]['speed']))
        times={t['stop']:float(t['elapsed_us']) for t in rows}
        for fields,detail in trial(x,z,first+int(rows[0]['delay']),0.,0.,25.2,inputs,times,1):
            prev=next(t for t in rows if t['stop']==detail['policy'])
            error=abs(detail['pre_A']-float(prev['drive_A']))
            energy=abs(detail['stored']-float(prev['initial_J']))
            check(error<1.e-8 and energy<1.e-10,('step reproduction',error,energy))
            out.append(error)
    return dict(checked=len(out),error=max(out))


def run(record=False,workers=1):
    check(1<=workers<=4,'workers')
    compiler=prepare()
    connect()
    data=[]
    with p.j.extended():
        prev=replay()
        with get_context('fork').Pool(workers) as pool:
            for ix,sequence in enumerate(pool.imap(group,enumerate(jobs())),1):
                data.extend(sequence)
                if ix%30==0:print(ix,len(data),flush=True)
    files=p.cc.write('slew',[('responses',data,True)],record)
    receipt('slew',INPUTS,dict(compiler=compiler,reference=prev,count=len(data)),record,files)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--workers',type=int,default=1)
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
