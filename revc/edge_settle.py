"""Resolve branch initial conditions while retaining every numerical disagreement."""
import argparse
import json
from collections import Counter
from dataclasses import replace
import numpy as np
from . import edge_map as em,edge_check as ec,edge_dc as dc,gate_result as gr
from .held import HERE,EVIDENCE,WORK,digest,data_hash,canonical,need
from .baseline import save,tab,rounded


def parent():
    hashes={}
    for name in ('edge-map','edge-check','edge-probe'):
        path=EVIDENCE/(name+'.json')
        d=json.loads(path.read_text())
        hashes[name]=digest(path)
        if name=='edge-map':
            need(not d['missed'],'Missing point')
            files={'edge-map':d['sha256']}
        elif name=='edge-check':
            need(d['data_source']==hashes['edge-map'],'Unmatched reruns')
            files=d['hashes']
        else:
            need(d['parent']==hashes['edge-map'],'Unmatched step analysis')
            files={'edge-probe':d['summary'],'edge-steps':d['native']}
        for key,h in files.items():need(digest(EVIDENCE/(key+'.csv'))==h,'Stale input '+key)
    return hashes


def analyze_dc(m,i,point):
    t=m.task(i)
    low,x,z=dc.solve(t)
    high,y,q=dc.solve(replace(t,up=False))
    delta1=low['sw']-point['bottom_V']
    delta2=high['sw']-point['top_V']
    return rounded(dict(profile=m.name,amp=i,residual_nA=max(z,q)*1e9,
                  bottom_uV=delta1*1e6,top_uV=delta2*1e6,
                  low_pole_V=low['sw'],high_pole_V=high['sw'],
                  low_gate_V=low['gl'],high_gate_V=high['gh']-high['sw'],
                  upper_off_uA=x[0]*1e6,lower_off_uA=(y[0]-i)*1e6))


def clean_slope(j,probe):
    events=[r for r in probe if r['index']==j]
    if len(events)!=12:return False
    for direction in (0,1):
        selected=[q for q in events if q['up']==direction]
        conditions={(q['solver'],q['max_ps']) for q in selected}
        if conditions!={(s,p) for s in ('ngspice','xyce') for p in (50.,25.,12.5)}:return False
        refined=[q for q in selected if not (q['solver']=='ngspice' and q['max_ps']==50.)]
        if any(q['warnings'] for q in selected):return False
        rates=[q['native_V_ns'] for q in refined]
        fixed=[q['max_10_ps'] for q in selected]
        if np.ptp(rates)>.5 or np.ptp(fixed)>.5:return False
        if max(max(map(abs,rates)),max(fixed))>=300.:return False
    return True


def reconcile(g,review,fine,probe,missing=()):
    tasks=list(em.workload())
    need(len(tasks)==len(g),'Lost map')
    flags={int(r['index']):r for r in review}
    need(set(flags)==set(ec.choose(g)) and len(flags)==len(review),'Missing confirmation')
    capture=[]
    adopted=[]
    records=[]
    bias=[]
    grouped={}
    for t in fine:
        j=int(t['index'])
        need((t['profile'],t['current'])==(g[j]['profile'],g[j]['current']),'Trial substitution')
        key=j,t['solver'],t['step_ps']
        need(key not in grouped,'Repeated edge run')
        grouped[key]=t
    for r in missing:
        key=int(r['index']),r['solver'],r['step_ps']
        need(key not in grouped,'Ambiguous failed run')
        grouped[key]=dict(solver=r['solver'],step_ps=r['step_ps'],quality='execution')
    need(len(grouped)==4*len(flags),'Missing second comparison')
    for j,(m,i) in enumerate(tasks):
        r=g[j]
        need((r['profile'],r['current'])==(m.name,i),'Map alignment')
        dcpoint=analyze_dc(m,i,r)
        bias.append(dcpoint)
        used='first sweep'
        reason=''
        selected=r
        issue=[]
        if max(abs(dcpoint[k]) for k in ('top_uV','bottom_uV'))>2.:issue.append('DC voltage')
        if j in flags:
            reason=flags[j]['review']
            original=[grouped[j,s,ps] for s in ('ngspice','xyce') for ps in (25.,12.5)]
            retried=[]
            # Return to the original nominal hints. Use an alternate
            # stepping strategy only if the original solver also warned.
            alt=dc.seeded(m) if r['warning_count'] else m
            for p in original:
                if p['quality']:
                    try:
                        new,_=em.capture(alt,i,solver=p['solver'],ps=p['step_ps'],tail=440.)
                        capture.append(dict(index=j,**new))
                        retried.append(new)
                    except (ValueError,RuntimeError) as err:
                        print('DC retry failed',j,p['solver'],p['step_ps'],str(err)[-150:],flush=True)
                        issue.append('execution')
                        retried.append(p if p['quality']!='execution' else dict(r,quality='execution'))
                else:retried.append(p)
            selected=retried[1]
            used='repeated DC' if any(z['quality'] for z in original) else 'two solvers'
            # Require matching flags and convergence among all four
            # refined results. A changed initial class stays explicit.
            _,failure=ec.assess(selected,retried)
            if failure:issue.append(failure)
            if (r['warnings'],r['over_1A'])!=(selected['warnings'],selected['over_1A']):
                if (clean_slope(j,probe) and r['warnings'].replace('slope','').strip()==selected['warnings']
                        and r['over_1A']==selected['over_1A']):
                    used+=' with slope investigation'
                else:issue.append('screen changed')
            if used.startswith('repeated') or issue:
                print(j,m.name,i,' '.join(issue) or 'resolved',flush=True)
        elif r['quality']:issue.append('no recheck')
        if (max(abs(selected['top_V']-dcpoint['high_pole_V']),
                abs(selected['bottom_V']-dcpoint['low_pole_V']))>2.e-6):
            issue.append('selected DC')
        adopted.append(selected)
        records.append(dict(index=j,profile=m.name,amp=i,initial_quality=r['quality'],
                retry_strategy=('SPICE3' if r['warning_count'] else 'original') if 'repeated DC' in used else '',
                initial_stress=r['warnings'],original_review=reason,chosen=used,step_ps=selected['step_ps'],
                new_quality=selected['quality'],new_stress=selected['warnings'],review=' '.join(issue)))
        if j%20==19:
            (WORK/'edge-recovery.csv').write_text(tab(records))
            if capture:(WORK/'edge-retry.csv').write_text(tab(capture))
    return records,capture,bias,adopted


def verify(record=False,local=False):
    if not em.transistor.device_model.MODEL.is_file():
        need(not record and not local,'Local model required')
        print('SKIP DC reconciliation')
        return
    hashes=parent()
    inputs=map(gr.read,('edge-map','edge-compare','edge-refined','edge-probe'))
    missing=json.loads((EVIDENCE/'edge-check.json').read_text())['failed']
    decisions,retries,bias,adopted=reconcile(*inputs,missing=missing)
    bad=[r['index'] for r in decisions if r['review']]
    files={'edge-recovery':decisions,'edge-coupled':bias}
    if retries:files['edge-retry']=retries
    print('unresolved',bad)
    print('Coupled DC error uV',max(abs(x[k]) for x in bias for k in ('bottom_uV','top_uV')))
    print('Disposition',Counter(x['chosen'] for x in decisions))
    meta=em.gate_grid.info()
    meta.update(sources={k:digest(HERE/k) for k in ('edge_dc.py','edge_settle.py','edge_check.py','edge_map.py')},
         inputs=hashes,first_failures=missing,unresolved=bad,hashes={k:data_hash(tab(t).encode()) for k,t in files.items()})
    for k,t in files.items():save(EVIDENCE/(k+'.csv'),tab(t),record)
    save(EVIDENCE/'edge-settle.json',canonical(meta),record)


if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--record',action='store_true')
    a.add_argument('--local',action='store_true')
    args=a.parse_args()
    verify(args.record,args.local)
