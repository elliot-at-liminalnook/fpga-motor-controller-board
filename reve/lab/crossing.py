"""Resolve near-boundary counts by a separate space-vector solution and root brackets."""
import cmath
import math
from . import forced as f
from .forced import c,p,check,EVIDENCE,receipt,argparse
INPUTS=[*f.INPUTS,f.__file__,__file__,EVIDENCE/'forced.json',
        EVIDENCE/'forced-jobs.csv.gz',EVIDENCE/'forced-cuts.csv.gz']
BASIS=(1.,complex(-.5,-math.sqrt(.75)),complex(-.5,math.sqrt(.75)))
EPS=1.e-14


def drive(i,z,r):
    motor=p.c.p.setup('M83','core','local','confirmation',i).machine
    check(motor.pitch==0. and
          abs(float(z['magnet'])-motor.K*(1+sum(a for k,a,b in motor.wave if k%3)))<1.e-12,'shaft')
    mask=int(r['mask'])
    u=float(r['bus'])*sum(a.conjugate() for j,a in enumerate(BASIS)if mask>>j&1)/1.5
    R=p.c.learn.winding('M83').R+f.f.h.f.WIRING+f.f.h.HOT['G']
    L=float(r['uH'])*1.e-6
    w=float(z['omega'])
    angle=float(z['angle'])
    rate=motor.order*motor.pairs*w
    y0=complex(float(z['q']),float(z['u']))*cmath.exp(1j*angle)
    # Particular solution for constant voltage plus signed rotating phasors.
    # Lead 5 turns backwards at five times the angular frequency.
    terms=[]
    for k,m,h in [(1,1.,0.),*motor.wave]:
        if not k%3:continue
        direction=1 if k%3==1 else -1
        eta=direction*k*rate
        field=motor.K*w*m*cmath.exp(1j*direction*(k*angle+h))/1.5
        terms.append((-field/complex(R,L*eta),1j*eta))
    transient=y0-u/R-sum(v for v,a in terms)
    def sample(t):
        current=u/R+transient*math.exp(-R*t/L)+sum(v*cmath.exp(a*t) for v,a in terms)
        return tuple((a*current).real for a in BASIS)
    return sample


def bracket(g,left,right):
    check(g(left)<0.<=g(right),'wrong bracket')
    while right-left>EPS:
        centre=(left+right)*.5
        if g(centre)<0.:left=centre
        else:right=centre
    return right


def trial(index,z,r):
    sample=drive(int(z['device']),z,r)
    case=r['case']
    plus,minus,lag,_=f.threshold(case)
    def distances(y):
        return [x-plus for x in y]+[-x-minus for x in y]
    def detect(t):
        return max(distances(sample(t)))
    edge=float(r['trigger_us'])*1.e-6
    exact=bracket(detect,edge-float(r['step_ns'])*1.e-9-1.e-12,edge+1.e-12)
    current=sample(exact+lag)
    peak=max(map(abs,current))
    rounded=max(map(abs,sample(edge+lag)))
    check(abs(rounded-float(r['peak']))<1.e-7,'crest away from cutoff')
    # Recheck after 200 mV interference on the nominally first channel
    # immediately before its crossing, or at the start of the switch event.
    extra={}
    if case=='expected':
        first=distances(sample(exact))
        who=first.index(max(first))
        separation=(200.-25.)/(25.*(1.-c.NORMAL.gain))
        def pulse(t):
            flags=distances(sample(t))
            flags[who]-=separation
            return max(flags)
        for name,end in [('edge',1.e-6),('late',exact+1.e-6)]:
            t=exact
            if t<end and pulse(t)<0.:
                # Search across other signed windows, then remove the
                # disturbance and check that the crossing still exists.
                t=end if pulse(end)<0. else bracket(pulse,t,end)
                check(detect(t)>=-1.e-6,'nominal detection after recovery')
            extra[name+'_us']=t*1.e6
            extra[name+'_A']=max(map(abs,sample(t+lag)))
    return dict(index=index,device=z['device'],speed=z['speed'],fraction=z['fraction'],
            mask=r['mask'],supply=r['supply'],case=case,trigger_us=exact*1.e6,
            age_ns=(edge-exact)*1.e9,rounded=rounded,crest=peak,over=int(peak>72.),
            changed=int((peak>72.)!=(rounded>72.)),eligible=r['eligible'],**extra)


def run(record=False):
    jobs={(r['device'],r['speed'],r['fraction']):r for r in c.tables('forced-jobs')}
    cases=[]
    for i,r in enumerate(c.tables('forced-cuts')):
        z=jobs[(r['device'],r['speed'],r['fraction'])]
        cases.append(trial(i,z,r))
    files=p.cc.write('crossing',[('roots',f.s.d.l.h.land.columns(cases),True)],record)
    receipt('crossing',INPUTS,dict(rows=len(cases),seconds=EPS),record,files)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
