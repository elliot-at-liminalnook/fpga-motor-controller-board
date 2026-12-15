"""Check the same mitigation in both solvers before reporting its electrical cost."""
from collections import defaultdict
from dataclasses import replace,asdict
import argparse
import json
import math
import re
from . import edge_trade as et,edge_map as em,edge_check as ec,edge_settle as es,edge_dc
from . import gate_result,edge_probe,rail_form
from .held import HERE,EVIDENCE,WORK,digest,canonical,data_hash,need
from .baseline import tab,save,rounded


def rank(rows):
    reasons=defaultdict(list)
    for j,p in enumerate(rows):
        if p['quality']:reasons[j].append('solver')
        if p['step_ps']!=50.:reasons[j].append('retry')
        if ('slope' in p['warnings'] or p['slope_V_ns']>3*p['half_ns_V_ns'] or
            abs(p['drain_V']-100.)<.25 or abs(p['pin_min_V']+.5)<.01 or
            abs(p['gmax_V']-6.)<.01 or abs(p['shared_peak_A']-1.)<.05):
            reasons[j].append('boundary')
    for x in et.designs():
        subset=[i for i,z in enumerate(rows) if z['profile']==x.name]
        keys=(('drain_V','bridge_uJ') if x.name in et.HOT else ('drain_V','pin_min_V'))
        if x.rc_pf:keys=(*keys,'snub_peak_A','snub_uJ')
        for k in keys:
            choose=min if k=='pin_min_V' else max
            reasons[choose(subset,key=lambda j:rows[j][k])].append(k)
    for k in ('shared_peak_A','gmax_V','hb_max_V','half_ns_V_ns','peak_channel_A'):
        reasons[max(range(len(rows)),key=lambda j:rows[j][k])].append(k)
    return reasons


def screen(rows):
    tasks=list(et.trials())
    need(len(tasks)==len(rows),'Lost mitigation case')
    for r,(x,i) in zip(rows,tasks):
        need((r['profile'],r['current'])==(x.name,i),'Case order')
        for k,v in asdict(x.task(i)).items():
            if k in ('after','up'):continue
            if k=='solver':v=et.engine(x)
            if k=='step_ps':
                need(r[k] in (6.25,12.5,25.,37.5,50.),'Unexpected time step')
                continue
            equal=v==r[k] if isinstance(v,str) else math.isclose(v,r[k],rel_tol=1.e-7)
            need(equal,'Parameter '+k)
        need(r['quality']==ec.gc.quality(r),'Different quality filter')
        need(r['after']==(700. if x.name.startswith('longer') else 395.),'Different settling interval')


def problem(err):
    text=str(err)
    stop=re.search(r'time = ([-+e.0-9]+), timestep = .*?trouble with node "([^"]+)"',text)
    if stop:return dict(diagnostic='step collapsed',at_ns=float(stop[1])*1.e9,node=stop[2])
    code='unspecified'
    for hint in ('time step too small','Energy discrepancy','short or invalid trace',
                 'Driven transient coverage','Did not switch'):
        if hint.lower() in text.lower():code=hint
    return dict(diagnostic=code)


def refine(rows):
    screen(rows)
    jobs=list(et.trials())
    reasons=rank(rows)
    fine=[]
    choices=[]
    failed=[]
    diagnostic=[]
    for iteration,(idx,reason) in enumerate(sorted(reasons.items())):
        m,i=jobs[idx]
        initial=rows[idx]
        if initial['warning_count']:
            base=next(t for t in et.designs() if t.name==m.name)
            m=base if m.name in et.HOT else edge_dc.seeded(base)
        subs=[]
        anomaly='slope' in initial['warnings'] or initial['slope_V_ns']>3*initial['half_ns_V_ns']
        def record_slope(solver,ps,y,traces):
            for side,z in enumerate(traces):
                v,_=edge_probe.diagnostics(z)
                diagnostic.append(dict(index=idx,solver=solver,max_ps=ps,up=1-side,
                                      warnings=y['warning_count'],**v))
        for method in ('ngspice','xyce'):
            modified=method=='ngspice' and bool(m.rc_pf)
            source=rail_form.modified(m) if modified else m
            if anomaly:
                y,ts=em.capture(jobs[idx][0],i,ps=50.,solver=method,tail=initial['after'],keep=True)
                if initial['solver']==method:
                    need(all(y[k]==initial[k] for k in ('up_hash','down_hash')),'Different slope deck')
                record_slope(method,50.,y,ts)
            for ps in (25.,12.5):
                try:
                    y,ts=em.capture(source,i,ps=ps,solver=method,tail=initial['after']+100.,keep=anomaly)
                    if anomaly:record_slope(method,ps,y,ts)
                    fine.append(dict(index=idx,rail_eliminated=int(modified),**y))
                    subs.append(y)
                except (ValueError,RuntimeError) as err:
                    failed.append(dict(index=idx,step_ps=ps,solver=method,error=type(err).__name__,**problem(err)))
                    print(failed[-1],str(err)[-160:],flush=True)
        limits,flag=ec.assess(initial,subs)
        d=es.analyze_dc(m,i,initial)
        if max(abs(d['bottom_uV']),abs(d['top_uV']))>2.:flag=(flag+' DC').strip()
        choices.append(rounded(dict(index=idx,reason=' '.join(reason),name=m.name,amp=i,
            old_condition=initial['quality'],review=flag,
            lower_uV=d['bottom_uV'],upper_uV=d['top_uV'],**limits)))
        print(f'{iteration+1}/{len(reasons)}',m.name,i,flag or 'agree',flush=True)
        (WORK/'trade-verify.csv').write_text(tab(choices))
        if fine:(WORK/'trade-fine.csv').write_text(tab(fine))
    return fine,choices,failed,diagnostic


def verify(record=False,local=False):
    if not em.transistor.device_model.MODEL.is_file():
        need(not local and not record,'Local model required')
        print('SKIP independent mitigation')
        return
    path=EVIDENCE/'trade-grid.json'
    meta=json.loads(path.read_text())
    need(meta['grid']==digest(EVIDENCE/'trade-grid.csv') and meta['raw']==digest(EVIDENCE/'edge-trade.json'),
        'Incomplete mitigation grid')
    fine,choices,failed,diagnostic=refine(gate_result.read('trade-grid'))
    need(len(fine)+len(failed)==4*len(choices),'Missing refinement')
    doc=em.gate_grid.info()
    doc.update(data_source=digest(path),rail=digest(EVIDENCE/'rail-form.json'),
          translator=digest(HERE/'rail_form.py'),code=digest(HERE/'edge_trade_check.py'),
          source=digest(HERE/'edge_settle.py'),probe=digest(HERE/'edge_probe.py'),
          slopes=data_hash(tab(diagnostic).encode()),failed=failed,limits=ec.LIMIT,
          unresolved=[r['index'] for r in choices if r['review']],
          raw=data_hash(tab(fine).encode()),decisions=data_hash(tab(choices).encode()))
    save(EVIDENCE/'trade-probe.csv',tab(diagnostic),record)
    save(EVIDENCE/'trade-fine.csv',tab(fine),record)
    save(EVIDENCE/'trade-verify.csv',tab(choices),record)
    save(EVIDENCE/'trade-verify.json',canonical(doc),record)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true')
    parser.add_argument('--local',action='store_true')
    args=parser.parse_args()
    verify(args.record,args.local)
