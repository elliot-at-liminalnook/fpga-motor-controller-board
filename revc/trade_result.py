"""Keep solver convergence and device warnings separate in the mitigation comparison."""
import argparse
import json
import math
import numpy as np
from . import edge_trade as et, edge_trade_check as etc, edge_check as ec,edge_settle as es
from . import gate_result as gr,edge_final as ef,heat_map as heat,trade_retry as retry
from .held import HERE,EVIDENCE,need,data_hash,digest,canonical
from .baseline import rounded,tab,save

EXTRA={'snub_peak_A':.05,'snub_uJ':.04,'peak_channel_A':.15,'upper_gate_nC':.05}
METHODS=[(method,ps) for method in ('ngspice','xyce') for ps in (25.,12.5)]


def numerical(index,raw,special,slopes,dc):
    # Compare every convergence flag and the original warning. Use the
    # highest resolution ngspice row only when both programs agree.
    issue=[]
    if len(special)!=4:return 'missing refinement',raw,''
    need([(q['solver'],q['step_ps']) for q in special]==METHODS,'Wrong refinement order')
    need(all(q['index']==index and q['profile']==raw['profile'] and q['current']==raw['current']
              for q in special),'Crossed refinements')
    need(all(q['rail_eliminated']==int(q['solver']=='ngspice' and bool(raw['snub_pf']))
              for q in special),'Wrong voltage model')
    selected=special[1]
    _,review=ec.assess(selected,special)
    if review:issue.append(review)
    if not dc:issue.append('initial voltage')
    for field,tol in EXTRA.items():
        y=[v[field] for v in special]
        if max(y)-min(y)>=tol:issue.append(field)
    different=(raw['warnings'],raw['over_1A'])!=(selected['warnings'],selected['over_1A'])
    passed=es.clean_slope(index,slopes)
    investigated=''
    if 'slope' in raw['warnings'] or raw['slope_V_ns']>3.*raw['half_ns_V_ns']:
        investigated='resolved' if passed else 'failed'
        if not passed:issue.append('slope study')
    if different:
        if (not passed or raw['warnings'].replace('slope','').strip()!=selected['warnings']
              or raw['over_1A']!=selected['over_1A']):issue.append('limit crossing')
    return ' '.join(issue),raw if issue else selected,investigated


def evaluated(grid,detail,extra,failures,probes):
    etc.screen(grid)
    plan=etc.rank(grid)
    study={r['index']:r for r in detail}
    need(len(study)==len(detail) and set(study)==set(plan),'Missing verification')
    want={(j,s,p) for j in plan for s,p in METHODS}
    attempted=[(r['index'],r['solver'],r['step_ps']) for r in [*extra,*failures]]
    need(len(attempted)==len(want) and set(attempted)==want,'Missing or duplicate confirmation')
    out=[]
    record=[]
    for j,y in enumerate(grid):
        z=study.get(j)
        if not z:
            reason,choice,fix=y['quality'],y,''
        else:
            need(z['name']==y['profile'] and z['amp']==y['current'],'Wrong decision row')
            refined=[q for q in extra if q['index']==j]
            reason,choice,fix=numerical(j,y,refined,probes,max(abs(z['upper_uV']),abs(z['lower_uV']))<=2.)
        if not reason:
            need(not choice['quality'] and not ec.gc.quality(choice),'Bad numerical quality')
            need(choice['warnings']==' '.join(etc.em.ev.stress(choice)),'Changed device result')
        item=dict(eligible=int(not reason),review=reason,inspected=int(bool(z)),**choice)
        out.append(item)
        record.append(rounded(dict(index=j,profile=y['profile'],amp=y['current'],initial=y['quality'],
            raw_stress=y['warnings'],cross_check=z['review'] if z else 'unselected',slope_study=fix,
            issue=reason,resolved=item['eligible'],solver=choice['solver'],step_ps=choice['step_ps'],
            stress=choice['warnings'],drain_V=choice['drain_V'],pin_V=choice['pin_min_V'],
            simultaneous_A=choice['shared_peak_A'],snub_peak_A=choice['snub_peak_A'])))
    return out,record


def screen(data):
    for t in et.designs():
        rows=[z for z in data if z['profile']==t.name]
        accepted=[z for z in rows if z['eligible']]
        if not accepted:continue
        largest=lambda k:max(accepted,key=lambda z:z[k])
        th=largest('drain_V')
        hb=largest('hb_max_V')
        low=min(accepted,key=lambda z:z['pin_min_V'])
        f=lambda word:sum(word in z['warnings'].split() for z in accepted)
        yield rounded(dict(profile=t.name,rail=t.corner.rail,temperature=t.corner.temp,
          tried=len(rows),reviewed=sum(z['inspected'] for z in rows),resolved=len(accepted),
          residual=len(rows)-len(accepted),high_V=th['drain_V'],high_at_A=th['current'],
          over100=f('voltage'),over120=f('transient'),pin=f('pin'),gate=f('gate'),slope=f('slope'),
          overlap=sum(z['over_1A'] for z in accepted),pin_V=low['pin_min_V'],pin_at_A=low['current'],
          pulse_A=largest('peak_channel_A')['peak_channel_A'],
          max_ns=largest('above100_ns')['above100_ns'],hb_V=hb['hb_max_V'],hb_at_A=hb['current'],
          diode_at5V=hb['hb_max_V']-5.,RC_A=largest('snub_peak_A')['snub_peak_A'],
          RC_uJ=largest('snub_uJ')['snub_uJ'],peak_gate_V=largest('gmax_V')['gmax_V']))


def operating(data):
    baseline=[r for r in ef.read() if r['profile']=='warm']
    for key in ('warm',*et.HOT):
        rows=baseline if key=='warm' else [x for x in data if x['profile']==key]
        if not all(x['eligible'] for x in rows):continue
        need(tuple(z['current'] for z in rows)==et.em.GRID,'Missing heat coverage')
        table=heat.Axis(rows)
        for peak in (0.,10.,30.,45.,60.):
            for speed in (None,0.,12.):
                parts=heat.losses(table,60000.,peak,speed)
                current,duty=heat.current_duty(peak,speed)
                p=table.at(current)
                local=(1.-duty)*p['lo_snub_W']+duty*p['hi_snub_W']+.06*p['snub_uJ']
                diff=heat.losses(table,60000.,peak,speed,linear=True)['bridge_W']-parts['bridge_W']
                yield rounded(dict(**parts,snub_W=float(np.mean(local.sum(axis=1))),
                    hottest_pair_W=float(local.max()),linear_change_W=diff))

def verify(record=False):
    meta=json.loads((EVIDENCE/'trade-verify.json').read_text())
    check={'raw':'trade-fine.csv','decisions':'trade-verify.csv','slopes':'trade-probe.csv',
           'rail':'rail-form.json','data_source':'trade-grid.json'}
    for k,name in check.items():
        need(meta[k]==digest(EVIDENCE/name),'Changed verification source '+name)
    rails=json.loads((EVIDENCE/'rail-form.json').read_text())
    need(rails['table']==digest(EVIDENCE/'rail-form.csv'),'Changed equivalent input')
    need(rails['code']==meta['translator']==digest(HERE/'rail_form.py'),'Changed voltage elimination')
    adjusted=[r for r in gr.read('rail-form') if r['changed']]
    need(len(adjusted)==12 and not any(z['quality'] for z in adjusted),'Incomplete source check')
    tolerances={**ec.LIMIT,**EXTRA}
    for field,tol in tolerances.items():
        need(all(abs(z[field+'_difference'])<tol for z in adjusted),'Voltage-source sensitivity '+field)
    grid=gr.read('trade-grid')
    inputs=json.loads((EVIDENCE/'trade-grid.json').read_text())
    need(inputs['grid']==digest(EVIDENCE/'trade-grid.csv') and
         inputs['raw']==digest(EVIDENCE/'edge-trade.json'),'Unmatched first scan')
    rerun=retry.read_data('trade-retry')
    need(rerun['results']==digest(EVIDENCE/'trade-retry.csv') and
        rerun['inputs']==digest(EVIDENCE/'trade-verify.json'),'Different retry')
    extra,failed=retry.reconcile(gr.read('trade-fine'),meta['failed'],gr.read('trade-retry'))
    values,recorded=evaluated(grid,gr.read('trade-verify'),extra,failed,gr.read('trade-probe'))
    conditions=list(screen(values))
    thermal=list(operating(values))
    need(len(recorded)==525 and len(conditions)==13,'Mitigation coverage')
    tables={'trade-limits':tab(conditions),'trade-loss':tab(thermal),'trade-resolution':tab(recorded)}
    report=dict(reader=digest(HERE/'trade_result.py'),numerical=digest(HERE/'edge_check.py'),
        temperature=digest(HERE/'heat_map.py'),retry=digest(EVIDENCE/'trade-retry.json'),
        input_scans=digest(EVIDENCE/'trade-verify.json'),
        original=digest(EVIDENCE/'edge-settle.json'),comparisons=tolerances,
        tables={name:data_hash(body.encode()) for name,body in tables.items()},
        unresolved=[z['index'] for z in recorded if z['issue']],
        thermal_missing=sorted(set(et.HOT)-{q['profile'] for q in thermal}))
    for name,s in tables.items():
        save(EVIDENCE/(name+'.csv'),s,record)
    save(EVIDENCE/'trade-resolution.json',canonical(report),record)
    print(tab(conditions))
    print('Unresolved',report['unresolved'],'thermal omissions',report['thermal_missing'])


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    verify(ap.parse_args().record)
