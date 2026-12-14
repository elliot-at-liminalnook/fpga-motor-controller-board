"""Commissioning comparison. Use both measured directions at two distinct electrical positions."""
from dataclasses import dataclass,replace,asdict
import argparse
import itertools
import math
from . import model,plugs,ranges,witness
from .held import HERE,EVIDENCE,WORK,digest,canonical,need
from .baseline import save,tab,rounded

ORDER=tuple(''.join(p) for p in itertools.permutations('UVW'))
TICKS={'P':170,'arm':500,'H':430}
WORD=math.tau/65536.
BASE='withdraw limit last over guard feedback disagree illegal live gates'.split()
AXIS='initial field counts rotor travel max_angle max_speed peak iq indicated end_speed net_J peak_J'.split()
FIELDS=BASE+[a+'_'+k for a in 'ab' for k in AXIS]


def projection(seq,angle):
    # Current reference in drive coordinates. The unperturbed motor
    # uses the same torque basis. A permutation reassigns its entries.
    need(seq in ORDER,'Not a phase permutation')
    q={k:-math.sin(angle-i*math.tau/3.) for i,k in enumerate('UVW')}
    return 2.*sum(q[lead]*q[coil] for lead,coil in zip('UVW',seq))/3.


@dataclass(frozen=True)
class Test:
    profile:str
    wiring:str='UVW'
    label:str='reference'
    mass:float=1.
    drag:float=0.
    load:float=0.
    reverse:bool=False
    stop:int=0
    locked:bool=False
    fraction:float=.10
    steps:int=1

    @property
    def rig(self):return ranges.Rig(self.profile,steps=self.steps)
    @property
    def target(self):return self.rig.p['continuous']*self.fraction
    @property
    def key(self):return f'{self.profile}_{self.label}_{self.wiring}'

    def line(self,angle):
        need(angle in (0,90) and self.wiring in ORDER and self.mass>0 and 0<self.fraction<=.1,
             'Fixture')
        return ' '.join(map(str,(self.key+'_'+str(angle),self.rig.line(),ORDER.index(self.wiring),
                       TICKS[self.profile],int(self.reverse),self.stop,int(self.locked),self.target,
                       angle,self.mass,self.drag,self.load)))+'\n'


def scenarios(profile):
    b=Test(profile)
    for w in ORDER:
        yield replace(b,wiring=w)
    yield replace(b,label='clamped',locked=True)
    yield replace(b,label='hidden_swap',wiring='UWV',locked=True)
    yield replace(b,label='high_mass',mass=4.)
    yield replace(b,label='low_mass',mass=.4)
    yield replace(b,label='low_current',fraction=.025)
    yield replace(b,label='stale_joint',stop=1)
    yield replace(b,label='stale_rotor',stop=2)
    yield replace(b,label='stale_both',stop=3)
    yield replace(b,label='reverse_input',reverse=True)
    yield replace(b,label='refined',steps=4)
    p=b.rig.p
    torque=p['kt']*p['gear']*p['eff']*b.target
    yield replace(b,label='opposed',load=.8*torque)
    yield replace(b,label='helped_swap',wiring='UWV',load=-1.5*torque)
    yield replace(b,label='lossy',drag=torque/.2)

def decision(obs,angle,sign,gear):
    # No access to motor current, inertia, connector identity, the
    # external load or the reference model's true motion.
    if obs['limit']>=0: return 'travel veto'
    if obs['bad']: return 'interrupt'
    if abs(math.remainder(WORD*obs['field']-angle*math.pi/180.,math.tau))>.03:
        return 'start angle'
    count=sign*obs['counts']
    rotor=sign*obs['rotor']
    if count<0 or rotor<0: return 'reversed'
    if count<8 or rotor<3*math.tau/(4096*gear): return 'too little motion'
    if count>=32: return 'travel veto'
    if abs(count*WORD-rotor)>.0005: return 'encoder disagreement'
    return 'consistent'


def measure(trial,angle,r):
    p=trial.rig.p
    limit=TICKS[trial.profile]*1800
    # The fixture closes the external permission chain at the deadline,
    # so even a consistent trial must finish cold and with no live command.
    need(r['live']==r['gates']==0 and 0<=r['withdraw']<=limit+220 and r['last']<=limit+240,
         'Drive active past the external stop')
    rows=[]
    for a,sign in [('a',1),('b',-1)]:
        field={k:r[a+'_'+k] for k in AXIS}
        o=dict(limit=r['limit'],bad=(r['withdraw']<limit or r['guard'] or r['over'] or
                 r['feedback']!=3 or r['disagree'] or r['illegal']),
               **{k:field[k] for k in ('field','counts','rotor')})
        result=decision(o,angle,sign,p['gear'])
        h=TICKS[trial.profile]*50.e-6
        m=trial.mass*p['inertia']
        ideal=.5*sign*p['gear']*p['eff']*p['kt']*trial.target*h*h/m
        score=projection(trial.wiring,math.radians(angle))
        rows.append(rounded(dict(trial=trial.key,profile=trial.profile,leads=trial.wiring,
            test=trial.label,angle_deg=angle,axis=a.upper(),target_A=sign*trial.target,
            duration_ms=h*1.e3,decision=result,encoder_counts=int(field['counts']),
            estimated_from_rotor_rad=field['rotor'],physical_rad=field['travel'],
            ideal_rad=ideal,projection=score,physical_fraction=field['travel']/ideal,
            motion_peak_rad=field['max_angle'],speed_peak_rad_s=field['max_speed'],
            end_rad_s=field['end_speed'],winding_peak_A=field['peak'],
            mean_q_A=field['iq'],mean_reading_A=field['indicated'],
            net_mJ=1000*field['net_J'],max_mJ=1000*field['peak_J'],
            earlier_end_ms=r['limit']/36000. if r['limit']>=0 else '',
            permission_end_ms=r['withdraw']/36000.,last_switch_ms=r['last']/36000.,
            guard=int(r['guard']),feedback=int(r['feedback']))))
    return rows


def run(cases):
    bench,extra=plugs.harness('tools/probe.cpp')
    by_name={c.key+'_'+str(a):(c,a) for c in cases for a in (0,90)}
    need(len(by_name)==2*len(cases),'Duplicate direction test')
    stimuli=''.join(c.line(a) for c,a in by_name.values())
    raw,info=ranges.execute('probe',bench,stimuli,extra=extra,rtl=witness.design())
    rows=[]
    for line in raw.splitlines():
        name,*v=line.split()
        data=dict(zip(FIELDS,map(float,v),strict=True))
        need(all(math.isfinite(x) for x in data.values()),'Nonfinite result')
        rows+=measure(*by_name.pop(name),data)
    need(not by_name,'Missing test')
    info['cases']=[asdict(c) for c in cases]
    return rows,info


def assess(rows):
    summary=[]
    for key in dict.fromkeys(r['trial'] for r in rows):
        z=[r for r in rows if r['trial']==key]
        public={f"{r['axis']}{r['angle_deg']}":r['decision'] for r in z}
        need(len(z)==len(public)==4,'Need two angles and two directions')
        a=public['A0']==public['B0']=='consistent'
        b=public['A90']==public['B90']=='consistent'
        first=z[0]
        if first['leads']!='UVW':
            need(not (a and b),'Wiring mistake accepted')
        elif first['test'] in ('reference','refined'):
            need(a and b,'Held direction trial failed')
            need(max(abs(r['physical_fraction']-1) for r in z)<.17,'Travel vs rigid hand check')
        summary.append(rounded(dict(test=key,at_zero=a,at_90=b,both=a and b,
                 max_travel_mrad=1.e3*max(i['motion_peak_rad'] for i in z),
                 largest_A=max(i['winding_peak_A'] for i in z),largest_mJ=max(i['max_mJ'] for i in z),
                 moving_at_end_rad_s=max(abs(i['end_rad_s']) for i in z),**public)))
    return summary


def verify(record=False):
    model.check_sources()
    rows=[]
    info=dict(inputs={p.name:digest(p) for p in (HERE/'probe.py',HERE/'plugs.py',HERE/'witness.py')})
    for name in ('P','arm','H'):
        batch=list(scenarios(name))
        z,info[name]=run(batch)
        (WORK/f'probe-{name}.csv').write_text(tab(z))
        rows+=z
        print(name,len(z),'axis trials',sum(r['decision']=='consistent' for r in z),
              'individually consistent',flush=True)
    result=assess(rows)
    for profile in TICKS:
        base=[r for r in result if r['test'].startswith(profile+'_reference_')]
        need(len(base)==6 and sum(r['both'] for r in base)==1,'Connector mapping')
    save(EVIDENCE/'probe.csv',tab(rows),record)
    save(EVIDENCE/'direction.csv',tab(result),record)
    save(EVIDENCE/'probe.json',canonical(info),record)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true')
    verify(parser.parse_args().record)
