"""Check the proposed short angle histories against a bounded moving encoder."""
import argparse
from fractions import Fraction as F
import math
import json
from . import guarded as g
from .held import HERE,WORK,EVIDENCE,digest,data_hash,canonical,need
from .baseline import save,rounded,tab

# Each unit of time is 50 us. Use exact rational arithmetic in the final
# inequalities. Rounded UP from the assumptions in physical().
Q=F(4)
J=F(61,10000)
FAST=F(17,5)
SLOW=F(19,20)


def physical():
    # 8:1, seven pole pairs, 600 rad/s² peak absolute joint acceleration.
    # A constant angle offset has no effect here. Bound an added sinusoid
    # of 0.0003 mechanical radians at 16 periods per motor turn.
    ts=.00005
    scale=65536.*7./math.tau
    base=600.*8.*ts*ts
    power=.0003
    harmonics=16
    gain=power*harmonics
    def limits(speed):
        motor=speed*8.*ts
        slope=scale*motor*(1.+gain)
        accel=scale*((1.+gain)*base+power*(harmonics*motor)**2)
        return slope,accel
    rate,high=limits(50.)
    # From a measured one-sample change no greater than 64, estimate
    # the largest possible speed over that interval and five more.
    slow=(64+2*Q+6*FAST)/(1-2*J)
    speed=float(slow)/(scale*(1.-gain)*8.*ts)
    _,low=limits(speed)
    need(high<float(FAST) and low<float(SLOW) and rate<1490,'Acceleration envelope')
    need(.3/50./(1.-gain)<float(J),'Timing envelope')
    return dict(high=high,low=low,max_rate=rate,cut_rate=float(slow),slow_rad_s=speed)


def limits(step):
    # If v is the maximum absolute phase rate in the last n frames,
    # the last frame's true mean is at most d+2(Q+Jv). The acceleration
    # bound allows a further n*a to reach v, yielding the envelope below.
    need(isinstance(step,int) and 0<=step<=1536,'Rate input')
    v=min(F(1490),(step+2*Q+2*FAST)/(1-2*J))
    total=FAST+4*(Q+J*v)
    single=min(64,20+step//32)
    need(total<single+1,'Possible single false trip')
    slow=margin=''
    if step<=64:
        local=(step+2*Q+6*SLOW)/(1-2*J)
        slow=9*SLOW+4*(Q+J*local)
        need(slow<27,'Possible long false trip')
        margin=float(27-slow)
        slow=float(slow)
    return rounded(dict(step=step,speed_bound=float(v),single=single,upper=float(total),
        first_reject_margin=float(single+1-total),three_upper=slow,three_margin=margin))


def checked(records,policy):
    fault=0
    for i,nominal in enumerate(g.independent(records,policy)):
        if fault:
            yield fault,0,0,0
            continue
        fault,delta,change,gap=nominal
        if not fault and policy&1:
            if abs(change)>20+abs(delta)//32:fault+=32
            if abs(delta)<=64 and i>=6:
                # Six permitted, correctly ordered changes cannot wrap
                # three-sample differences past half a turn.
                current=g.signed(records[i]['angle']-records[i-3]['angle'])
                old=g.signed(records[i-3]['angle']-records[i-6]['angle'])
                if abs(current-old)>26:fault+=64
        yield fault,delta,change,gap


def recorded():
    file=WORK/'guarded-trace.txt'
    meta=json.loads((EVIDENCE/'guarded.json').read_text())
    need(digest(file)==meta['traces'],'Fresh angular input traces required')
    with file.open() as f:
        for j in g.trials():
            run=j.run
            snapshots=[]
            for k in range(run.frames):
                name,*line=next(f).split()
                x=dict(zip(g.FIELDS,map(float,line),strict=True))
                need(name==run.name and x['frame']==k,'Wrong encoder reconstruction')
                snapshots.append(x)
            if not j.enforce:continue
            actual=next((i for i,y in enumerate(snapshots) if y['veto']),-1)
            proposed=next(((i,z[0]) for i,z in enumerate(checked(snapshots,j.mode)) if z[0]),(-1,0))
            changed=proposed[0]!=actual
            if changed:need(proposed[0]>=0 and (actual<0 or proposed[0]<actual),'Weaker guard')
            yield dict(trial=j.label,signal=j.fault,old_frame=actual,frame=proposed[0],
                changed=int(changed),would_stop=int(proposed[0]>=0),reason=int(proposed[1]))
        need(next(f,None) is None,'Unexpected guard trial')


def verify(record=False):
    tested=physical()
    need(F(1490)+2*(Q+1490*J)<1537,'Possible rate false trip')
    rows=[limits(k) for k in range(1537)]
    replay=list(recorded())
    updates=[r for r in replay if r['changed']]
    print(tested)
    for r in updates:print(r)
    need(len(replay)==112 and updates,'Incomplete history check')
    info=dict(source=digest(HERE/'curve_bound.py'),guard=digest(HERE/'m4/curvature.h'),
      initial=digest(EVIDENCE/'guarded.json'),bounds=rounded(tested),changes=len(updates),
      motion=data_hash(tab(rows).encode()),traces=data_hash(tab(replay).encode()))
    save(EVIDENCE/'curve-bound.csv',tab(rows),record)
    save(EVIDENCE/'curve-replay.csv',tab(replay),record)
    save(EVIDENCE/'curve-bound.json',canonical(info),record)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    verify(ap.parse_args().record)
