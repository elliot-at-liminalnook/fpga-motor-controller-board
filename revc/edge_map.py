"""Signed edge-area, energy and voltage maps for the heavy-joint power stage."""
import argparse
from dataclasses import asdict,dataclass,replace
import numpy as np
from . import gate_choices as gate,event_pair as ev,gate_grid,transistor
from .held import HERE,EVIDENCE,WORK,need,canonical,digest,data_hash
from .baseline import tab,rounded,save


@dataclass(frozen=True)
class Mode:
    name:str
    corner:gate.Corner
    r:float=3.3
    n:int=10
    feed:float=.010
    rc_pf:float=0.
    rc_R:float=1.

    def task(self,i):
        return replace(self.corner.event(self.r,self.n,i),series=self.feed,
                     snub_pf=self.rc_pf,snub_ohm=self.rc_R)


def modes():
    by={c.label:c for c in gate.conditions()}
    cold=replace(by['long'],label='cold',temp=0.)
    returning=replace(cold,label='returning',rail=60.,scenario='branch disturbance')
    small=replace(cold,label='close',loop=.8,common=.05,gate=1.,hf=8.)
    return (Mode('room',by['nominal']),Mode('warm',by['hot']),
            Mode('lower_R',by['hot'],2.2),Mode('eight',by['hot'],3.3,8),
            Mode('droop',replace(by['low_supply'],rail=48.)),
            Mode('cold',cold),Mode('faster',cold,2.2),Mode('cold8',cold,3.3,8),
            Mode('cold60',returning),Mode('slower',returning,4.7),
            Mode('shorter',small),
            Mode('better_feed',replace(small,hf=12.),feed=.001))


def symmetric(pos):
    need(pos[0]==0 and all(a<b for a,b in zip(pos,pos[1:])),'Increasing current')
    return tuple(-a for a in reversed(pos[1:]))+tuple(pos)


GRID=symmetric((0.,.25,.5,1.,1.5,2.,2.5,3.,3.5,4.,5.,6.,8.,10.,12.,15.,20.,25.,
                30.,35.,40.,45.,50.,55.,60.,65.,70.,75.,80.))
STRESS=symmetric((0.,.5,1.,2.,3.,4.,5.,6.,8.,10.,15.,20.,25.,30.,40.,50.,60.))
THERMAL=('room','warm','lower_R','eight','droop')


def energy_delay(task,z,before,after):
    # Effective times for instantaneous voltage edges with the same
    # integrated phase voltage. Integrate the complete ringing tail
    # against the DC states of the two opposite events.
    t=z['t']*1e9
    y=z['pole']
    step=after-before
    need(abs(step)>=.85*task.rail and abs(y[0]-before)<.003,'Voltage step')
    area=np.trapezoid((after-y)/step,t)
    area+=t[0]*(after-y[0])/step
    end_error=abs(float(np.mean(y[t>task.end-5.]))-after)
    # Independent expression includes the first sample interval so
    # that ngspice and Xyce use the same integration origin.
    expected=task.before*before+(task.end-task.before)*after
    excess=np.trapezoid(y,t)+t[0]*y[0]-expected
    delay=area-task.before
    need(abs(excess+delay*step)<.002,'Edge area accounting')
    return float(delay),float(excess),end_error


def capture(mode,i,ps=50.,solver='ngspice',tail=360.,keep=False):
    t=replace(mode.task(i),solver=solver,step_ps=ps,after=tail)
    data,_,traces=ev.pair(t,True)
    before,after=(z['pole'][0] for z in traces)
    up,ua,ue=energy_delay(t,traces[0],before,after)
    down,da,de=energy_delay(t,traces[1],after,before)
    need(abs((down-up)*(after-before)-ua-da)<.004,'Paired phase difference')
    flags=ev.stress(data)
    # Include the lowest and highest possible diode cathode potential
    # with the *constant* floating supply. The diode anode is unmodeled.
    meta=dict(profile=mode.name,ohm=mode.r,ticks=mode.n,category=mode.corner.scenario,
              quality=gate.quality(data),warnings=' '.join(flags),over_1A=int(data['shared_peak_A']>1.),
              hb_min_V=data['min_phase_V']+t.boost,hb_max_V=data['phase_max_V']+t.boost,
              up_ns=up,down_ns=down,net_ns=down-up,area_Vns=ua+da,
              mean_60k_mV=.06*(ua+da),end_error_V=max(ue,de),
              bottom_V=before,top_V=after,**data)
    return rounded(meta),traces if keep else None


def workload():
    for mode in modes():
        for i in (GRID if mode.name in THERMAL else STRESS):
            yield mode,i


def run():
    rows=[]
    missed=[]
    for j,(mode,i) in enumerate(workload()):
        try:
            row,_=capture(mode,i)
            rows.append(row)
        except (RuntimeError,ValueError) as e:
            missed.append(dict(index=j,profile=mode.name,amp=i,kind=type(e).__name__))
            print(missed[-1],str(e)[-170:],flush=True)
        if j%20==19 or i==80. or (mode.name not in THERMAL and i==60.):
            print(j+1,mode.name,len(missed),'missed',sum(bool(z['quality']) for z in rows),'flagged',flush=True)
            if rows:(WORK/'edge-map.csv').write_text(tab(rows))
    return rows,missed


def verify(record=False,local=False):
    if not transistor.device_model.MODEL.is_file():
        need(not record and not local,'Local model required')
        print('SKIP switching maps')
        return
    rows,missed=run()
    need(len(rows)+len(missed)==len(THERMAL)*len(GRID)+(len(modes())-len(THERMAL))*len(STRESS),
          'All scenarios accounted for')
    need(len({(r['profile'],r['current']) for r in rows})==len(rows),'Unique points')
    meta=gate_grid.info()
    meta.update(pairs=len(rows),missed=missed,profiles=[asdict(m) for m in modes()],
            grid=GRID,extra=STRESS,reader=digest(HERE/'edge_map.py'),corners=digest(HERE/'gate_choices.py'),
            sha256=data_hash(tab(rows).encode()))
    save(EVIDENCE/'edge-map.csv',tab(rows),record)
    save(EVIDENCE/'edge-map.json',canonical(meta),record)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--local',action='store_true')
    p.add_argument('--record',action='store_true')
    args=p.parse_args()
    verify(args.record,args.local)
