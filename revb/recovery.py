"""Validate paired switch trials, rerun independent veto and joint support examples."""
import csv, json, math, sys, tempfile
from collections import defaultdict, Counter
from pathlib import Path
from itertools import product
import support, veto
from cases import ROOT, check, H

E=ROOT/'evidence'
V=('driven_V','opposite_V','off_V','off_min_V','gate_max_V','gate_min_V','gate_end_V')
U=('heat_uJ','damp_uJ')
def switches():
    grouped=defaultdict(list)
    missing={}
    for name in ('native-charge','commutation','scale10','bare','reference'):
        bare=name in ('bare','reference')
        seen=set()
        with (E/(name+'.csv')).open() as f:
            for r in csv.DictReader(f):
                key=(bare,r['geometry'],float(r['gate']),float(r['clamp']),float(r['bus']),int(r['amps']))
                method=(r['method'],float(r['step']))
                check((key,method) not in seen,'duplicate')
                seen.add((key,method))
                if r['error']:
                    missing[name]=missing.get(name,0)+1
                    continue
                x={k:float(r[k]) for k in (*V,*U,'flux','charge') if k!='charge' or not bare}
                check(all(map(math.isfinite,x.values())),'nonfinite')
                grouped[key].append((method,x))
        expected=set()
        for geom,(gate,clamp),(bus,amp),m in product(('tight','mount'),
                [(22,0)] if bare else [(22,0),(22,.4),(10,.4),(4.7,.4)],
                [(50.4,30),(50.4,60),(60.3,60),(60.3,-60)],
                [('trap',.2),('trap',.1),('gear',.1)]):
            expected.add(((bare,geom,gate,clamp,bus,amp),m))
        check(seen==expected,name)
    check(len(grouped)==40,'missing case')
    rows=[]
    for key,values in sorted(grouped.items()):
        bare,geom,gate,clamp,bus,amp=key
        def peak(k):return max(x[k] for _,x in values)
        def spread(keys):return max(peak(k)-min(x[k] for _,x in values) for k in keys)
        dv,de=spread(V),spread(U)
        good=(len(set(m for m,_ in values))==3 and dv<=.2 and de<=2
              and peak('flux')<=.005 and (bare or peak('charge')<=.005))
        check(all(abs(x['gate_end_V'])<.5 for _,x in values),'residual gate')
        rows.append(dict(bare=bare,geometry=geom,gate=gate,clamp=clamp,bus=bus,amps=amp,
            traces=len(values),dv=dv,de=de,consistent=good,peak=max(peak(k) for k in V[:2]),
            off=peak('off_V'),heat=peak('heat_uJ'),damping=peak('damp_uJ')))
    check(all(r['consistent'] for r in rows),'numerical disagreement')
    for geom,bus,amp in {(r['geometry'],r['bus'],r['amps']) for r in rows}:
        pair={(r['bare'],r['gate'],r['clamp']):r for r in rows
              if (r['geometry'],r['bus'],r['amps'])==(geom,bus,amp)}
        a,b,c=[pair[k] for k in [(True,22,0),(False,22,0),(False,22,.4)]]
        check(c['off']<b['off'] and b['peak']<a['peak'],(a,b,c))
    return dict(missing=missing,groups=rows)

def timing():
    with tempfile.TemporaryDirectory() as d:
        dest=Path(d)/'veto.csv'
        veto.run(dest)
        with dest.open() as f,(E/'veto.csv').open() as g:
            records=list(csv.DictReader(f))
            for a,b in zip(records,csv.DictReader(g),strict=True):
                for k in a:
                    if k.endswith('_ns') and a[k]:check(abs(float(a[k])-float(b[k]))<.01,k)
                    else:check(a[k]==b[k],k)
    limit=(H['span']-60)/.03
    delay={r['fault']:float(r['refined_ns']) for r in records if r['event']=='current' and r['refined_ns']}
    paths=[]
    for resistance,cap in product([2200,50],[10,100,1000]):
        t=-resistance*cap*.001*math.log(1-.7)
        paths.append(dict(R_ohm=resistance,C_pF=cap,rise_ns=t,left_ns=limit-delay['A_output']-t))
    return dict(events=dict(Counter(r['outcome'] for r in records)),to_span_ns=limit,
                A_left_after_IN_ns=limit-delay['B_output']-45,B_before_DIS=paths)

if __name__=='__main__':
    data=dict(switches=switches(),protection=timing(),support=support.run())
    path=E/'recovery.json'
    if sys.argv[1:]==['--record']:
        path.write_text(json.dumps(data,indent=2,sort_keys=True,allow_nan=False)+'\n')
    else:check(data==json.loads(path.read_text()),'recovery evidence')
    print('Paired simulations, inhibit and support examples checked. Physical release held.')
