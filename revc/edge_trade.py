"""Challenge the high-voltage result with shorter paths, damping and a lower bus."""
import argparse
from dataclasses import asdict,replace
from collections import Counter
from . import edge_map as em,edge_dc as dc
from .held import HERE,EVIDENCE,WORK,digest,data_hash,canonical,need
from .baseline import rounded,tab,save

HOT=('hot47','hotRC','hot2200','tight47')
# The other maps hold the 0 C fast driver and long geometry unless
# the proposed intervention changes an explicit property.
def designs():
    originals={m.name:m for m in em.modes()}
    hot=originals['warm']
    cold=originals['cold60']
    shorter=originals['shorter']
    close=replace(shorter.corner,rail=60.,scenario='branch disturbance')
    extra=replace(cold.corner,loop=2.4,gate=2.5,common=.20,hf=16.)
    return (replace(hot,name='hot47',r=4.7),
            replace(hot,name='hotRC',rc_pf=470.,rc_R=1.),
            replace(hot,name='hot2200',rc_pf=2200.,rc_R=1.),
            em.Mode('tight47',replace(hot.corner,boost=4.,lower=4.95),r=4.7),
            em.Mode('closer60',close),
            em.Mode('only_length',replace(cold.corner,loop=.8)),
            em.Mode('only_common',replace(cold.corner,common=.05)),
            em.Mode('only_gate',replace(cold.corner,gate=1.)),
            em.Mode('less_return',replace(cold.corner,rail=55.)),
            replace(cold,name='damped',rc_pf=470.,rc_R=1.),
            replace(cold,name='largeRC',rc_pf=2200.,rc_R=1.),
            em.Mode('longer',extra),em.Mode('longer47',extra,r=4.7))


def trials():
    for x in designs():
        for current in (em.GRID if x.name in HOT else em.STRESS):
            # Retain the original cold-start algorithm. The alternative
            # conductance continuation is for the hot high-current table.
            yield dc.seeded(x) if x.name in HOT else x,current


def engine(x):
    # ngspice stalls during the edge with the added series RC.
    # Keep failed attempts in the secondary evidence.
    return 'xyce' if x.rc_pf else 'ngspice'


def analyze(data):
    for t in designs():
        candidates=[z for z in data if z['profile']==t.name]
        complete=[z for z in candidates if not z['quality']]
        if not complete:
            print('No usable solver result',t.name,flush=True)
            continue
        max_v=max(complete,key=lambda t:t['drain_V'])
        min_v=min(complete,key=lambda t:t['pin_min_V'])
        overlap=max(complete,key=lambda t:t['shared_peak_A'])
        yield rounded(dict(profile=t.name,solver=engine(t),volt=t.corner.rail,temperature=t.corner.temp,
              expected=len(em.GRID if t.name in HOT else em.STRESS),received=len(candidates),
              usable=len(complete),pin=sum('pin' in r['warnings'] for r in complete),
              over100=sum('voltage' in r['warnings'] for r in complete),
              over120=sum('transient' in r['warnings'] for r in complete),
              gate=sum('gate' in r['warnings'] for r in complete),
              change=sum('slope' in r['warnings'] for r in complete),
              overlaps=sum(r['over_1A'] for r in complete),
              high_V=max_v['drain_V'],high_A=max_v['current'],pin_V=min_v['pin_min_V'],pin_A=min_v['current'],
              overlap_A=overlap['shared_peak_A'],at_A=overlap['current'],amp=overlap['peak_channel_A'],
              gate_V=max(x['gmax_V'] for x in complete),pole_V=min(x['min_phase_V'] for x in complete),
              hb_V=max(x['hb_max_V'] for x in complete),
              rc_A=max(x['snub_peak_A'] for x in complete),rc_uJ=max(x['snub_uJ'] for x in complete),
              largest_uJ=max(x['bridge_uJ'] for x in complete)))


def run():
    rows=[]
    failures=[]
    for j,(m,i) in enumerate(trials()):
        try:
            # An extended tail accommodates the deliberately unfavorable
            # damping and loop geometry in the final two cases.
            tail=700. if m.name.startswith('longer') else 395.
            r,_=em.capture(m,i,solver=engine(m),tail=tail)
            rows.append(r)
        except (ValueError,RuntimeError) as err:
            print('Failure',j,m.name,i,str(err)[-115:],flush=True)
            failures.append(dict(case=j,profile=m.name,amp=i,error=type(err).__name__))
        if j%20==19 or i==(80. if m.name in HOT else 60.):
            print(j+1,m.name,len(failures),dict(Counter(p['quality'] for p in rows)),flush=True)
            if rows:(WORK/'edge-trade.csv').write_text(tab(rows))
    return rows,failures


def verify(record=False,local=False):
    if not em.transistor.device_model.MODEL.is_file():
        need(not record and not local,'Local model required')
        print('SKIP layout sensitivity')
        return
    rows,failures=run()
    sums=list(analyze(rows))
    need(len(rows)+len(failures)==len(list(trials()))==525,'Trial size')
    need(len(rows)==len({(p['profile'],p['current']) for p in rows}),'Repeated condition')
    meta=em.gate_grid.info()
    meta.update(sources={p:digest(HERE/p) for p in ('edge_trade.py','edge_dc.py','edge_check.py','edge_map.py',
                 'gate_choices.py')},failed=failures,profiles=[asdict(x) for x in designs()],
                detail=data_hash(tab(rows).encode()),screen=data_hash(tab(sums).encode()))
    save(EVIDENCE/'edge-trade.csv',tab(rows),record)
    save(EVIDENCE/'edge-trade-screen.csv',tab(sums),record)
    save(EVIDENCE/'edge-trade.json',canonical(meta),record)
    print(tab(sums),flush=True)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    ap.add_argument('--local',action='store_true')
    a=ap.parse_args()
    verify(a.record,a.local)
