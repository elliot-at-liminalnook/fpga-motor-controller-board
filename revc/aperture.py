"""Schedule simultaneous conversion groups against the switching and control clocks."""
from dataclasses import replace
import argparse
import math
from . import m4drive as m
from .held import WORK,HERE,EVIDENCE,need,canonical,digest,data_hash
from .baseline import tab,rounded,save

# Single-ended, normal mode and all five converters in the same domain.
# The hardware trigger timer must also use a compatible prescaler.
def admissible(divisions=(4,)*5,timer=4,same_clock=True):
    return (same_clock and len(divisions)==5 and len(set(divisions))==1 and
            divisions[0] in (1,2,4) and timer>0 and timer%divisions[0]==0 and
            168/divisions[0]<=52)


def bit_window(pll_MHz,clock_MHz,sample_ns,uncertainty_ns):
    # Evaluate one candidate asynchronous receiver timing, not a routing
    # assumption. Capture the new bit, after each rising edge at the sensor.
    need(pll_MHz in (120,240) and 5<=clock_MHz<=20 and uncertainty_ns>=0,'Clock inputs')
    raw=1000./pll_MHz
    t=1000./clock_MHz
    u=3.+raw
    latest=15.+uncertainty_ns
    earliest=3.5-uncertainty_ns
    return rounded(dict(pll_MHz=pll_MHz,clock_MHz=clock_MHz,sample_ns=sample_ns,
        skew_each_way_ns=uncertainty_ns,cycle_margin_ns=t-4*raw,
        setup_margin_ns=sample_ns-latest-u,hold_margin_ns=t+earliest-sample_ns-u))


def alternative():
    # The same edge nominally captures the previous bit. Evaluate that at
    # delay = one whole period after launch. Try falling and shifted clocks.
    for raw in (120,240):
        for phase in (50.,25.,100./3):
            for skew in (0.,3.):
                yield bit_window(raw,20.,phase,skew)


def schedules():
    # Vary only the number, synchronization and age of group samples. Two
    # independent carrier rates and both directions of the low command.
    for carrier in (3,5):
        for n in (6,7,10,12,14,20):
            for shift in (1344,1680,2016):
                for a,amps in [('pos',.05),('neg',-.05),('zero',0.),('work',30.)]:
                    label=f'{carrier}_{n}_{shift}_{a}'
                    yield m.Run('H',label,amps,math.tau/(56*50.e-6*187),n=n,carrier=carrier,
                                shift=shift,frames=387,tail_n=187,angle=38.,feed=2)


def evaluate(rows):
    out=[]
    for n in (6,7,10,12,14,20):
        for shift in (1344,1680,2016):
            group=[r for r in rows if r['samples']==n and r['shift_ticks']==shift]
            need(len(group)==8,'Missing speed or polarity')
            def failure(r):
                return bool(r['stop_flags']) or abs(r['error_A'])>.02+.005*abs(r['target_A'])
            def high(code):
                return max(abs(r['error_A']) for r in group if r['carrier_kHz']==code and
                           abs(r['target_A'])<1)*1000
            usable=min(r['usable_CPI_at_300'] for r in group)
            limit=max(r['max_instructions'] for r in group)
            out.append(rounded(dict(samples=n,shift_us=shift/168.,shift_ticks=shift,
                carrier_phases_60=n//math.gcd(n,3),carrier_phases_100=n//math.gcd(n,5),
                worst_small_60_mA=high(60),worst_small_100_mA=high(100),
                worst_work_mA=1000*max(abs(r['error_A']) for r in group if abs(r['target_A'])>=1),
                error_failures=sum(failure(r) for r in group),
                deadline_failures=sum(r['usable_CPI_at_300']<2. for r in group),
                max_instructions=limit,min_usable_CPI=usable,
                window_us=group[0]['current_midpoint_age_us'],
                samples_s=n*5*20000,raw_MB_s=n*5*2*20000/1e6)))
    return out


def simulate(batch):
    traces,info,raw=m.execute(batch)
    rows=[dict(**c.summary(traces[c.name]),shift_ticks=c.shift,angle=c.angle,lag_ns=c.lag,
               noise_codes=c.noise,inl_codes=c.inl,bias_codes=c.bias,gain=c.gain) for c in batch]
    return rows,info


def challenge():
    # Hold out load shapes, electrical angles and nonideal conversion.
    # One whole electrical period, or an equally long stationary window.
    for carrier in (3,5):
        for n,shift in ((7,1680),(14,2016)):
            for j,(angle,speed) in enumerate(((0.,0.),(90.,0.),(13.,6.),(76.,12.),(47.,24.))):
                cycle=round(math.tau/(56*50.e-6*speed)) if speed else 220
                omega=math.tau/(56*50.e-6*cycle) if speed else 0.
                for label,options in (
                       ('nominal',{}),('slower',dict(lag=650.)),('faster',dict(lag=75.)),
                       ('bias',dict(bias=1)),('analog',dict(noise=1.5,inl=1.7,gain=.995))):
                    for word,amps in [('z',0.),('p',.05),('n',-.05)]:
                        yield m.Run('H',f'{carrier}_{n}_{j}_{label}_{word}',amps,omega,feed=2,
                            n=n,carrier=carrier,shift=shift,angle=angle,frames=200+cycle,tail_n=cycle,
                            **options)


def verify_challenge(record=False):
    rows,info=simulate(list(challenge()))
    for r in rows:
        label=r['case'].split('_')[-2]
        r['disturbance']=label
        r['miss']=int(bool(r['stop_flags']) or abs(r['error_A'])>.02+.005*abs(r['target_A']))
    need(len(rows)==300,'Incomplete sensitivity')
    for n in (7,14):
        for k in ('nominal','faster','slower','bias','analog'):
            group=[r for r in rows if r['samples']==n and r['disturbance']==k]
            print(n,k,sum(r['miss'] for r in group),'of',len(group),'outside',
                  max(abs(r['error_A']) for r in group),'A worst',flush=True)
    chosen=[r for r in rows if r['samples']==7]
    need(len(chosen)==150 and not any(r['miss'] for r in chosen if r['disturbance']=='nominal')
         and any(r['miss'] for r in chosen if r['disturbance']=='bias'),'Recheck sensor bias')
    data=tab(rows)
    info.update(experiment=digest(HERE/'aperture.py'),report=data_hash(data.encode()))
    save(EVIDENCE/'aperture-challenge.csv',data,record)
    save(EVIDENCE/'aperture-challenge.json',canonical(info),record)


def validate(summary,rows):
    need(len(summary)==18 and len(rows)==144,'Aperture grid')
    six=next(r for r in rows if r['case']=='H_3_6_1344_pos')
    need(six['mean_A']<-.1,'Revisit undersampled control')
    for n,offset in [(7,1680),(14,2016)]:
        s=next(r for r in summary if r['samples']==n and r['shift_ticks']==offset)
        need(s['error_failures']==s['deadline_failures']==0,'Nominal timing schedule')
    need(abs(bit_window(240,20.,50.,0.)['hold_margin_ns']+11/3)<1e-6,
         '3.5 ns transmitter hold minus 7 1/6 ns receiver hold')
    need(168000000//20000==8400 and m.Run(n=7,shift=1680).slack==2228,
         'Unexpected capture deadline')


def verify(record=False):
    need(admissible() and not admissible((4,4,4,4,2)) and not admissible(timer=3)
         and not admissible(same_clock=False),'Errata guard')
    rows,info=simulate(list(schedules()))
    summary=evaluate(rows)
    validate(summary,rows)
    print(tab(summary),flush=True)
    (WORK/'aperture.csv').write_text(tab(rows))
    tables={'aperture-sweep':rows,'aperture':summary,'stream-clock':list(alternative())}
    info.update(experiment=digest(HERE/'aperture.py'),
                files={k:data_hash(tab(v).encode()) for k,v in tables.items()})
    for k,v in tables.items():save(EVIDENCE/(k+'.csv'),tab(v),record)
    save(EVIDENCE/'aperture.json',canonical(info),record)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    args=ap.parse_args()
    verify(args.record)
    verify_challenge(args.record)
