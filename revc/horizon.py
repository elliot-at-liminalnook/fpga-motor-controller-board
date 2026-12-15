"""Check whether the 120 ms power-loss record ended before the largest motion."""
import argparse
from dataclasses import replace
import json
from . import cut_scan as c
from .held import HERE,EVIDENCE,need,digest
from .baseline import rounded


def compare(a,b):
    need(all(a[k]==b[k] for k in ('case','source','at_ms','step_us','stored_J','crack_J')),
         'Changed cut state')
    need(a['window_ms']==120. and b['window_ms']==300. and
         all(0.<=r['peak_after_ms']<=r['window_ms'] for r in (a,b)), 'Changed window')
    for key in ('hand_motion_mm','hand_rise_mm','hand_drop_mm','H_motion_deg','arm_motion_deg',
                'work_J','speed_fraction','work_fraction','balance_J'):
        need(b[key]>=a[key],'Smaller maximum after appending time '+key)
    if b['peak_after_ms']<=120.:
        need((a['peak_after_ms'],a['hand_motion_mm'])==(b['peak_after_ms'],b['hand_motion_mm']),
             'Motion changed before 120 ms')
    return rounded(dict(case=a['case'],at_ms=a['at_ms'],first_mm=a['hand_motion_mm'],
        first_peak_ms=a['peak_after_ms'],extended_mm=b['hand_motion_mm'],
        extended_peak_ms=b['peak_after_ms'],additional_mm=b['hand_motion_mm']-a['hand_motion_mm'],
        late_rad_s=b['late_rad_s'],balance_J=b['balance_J'],speed_fraction=b['speed_fraction'],
        work_fraction=b['work_fraction']))


def summarize(rows,fine):
    target=max(rows,key=lambda x:x['extended_mm'])
    need(len(rows)==1068 and len({r['at_ms'] for r in rows})==1068 and
         {r['case'] for r in rows}=={fine['case']} and fine['step_us']==1
         and fine['at_ms']==target['at_ms'] and fine['window_ms']==300.,'Refinement mismatch')
    return rounded(dict(case=target['case'],short_max_mm=max(q['first_mm'] for q in rows),
        long_max_mm=target['extended_mm'],cut_ms=target['at_ms'],peak_after_ms=target['extended_peak_ms'],
        fine_mm=fine['hand_motion_mm'],mesh_mm=abs(fine['hand_motion_mm']-target['extended_mm']),
        first_end=sum(q['first_peak_ms']==120. for q in rows),
        long_end=sum(q['extended_peak_ms']==300. for q in rows),
        over_mm=sum(q['additional_mm']>1. for q in rows),
        over_without_flag=sum(q['additional_mm']>1. and q['first_peak_ms']<120. for q in rows),
        largest_extra_mm=max(q['additional_mm'] for q in rows),
        balance_J=max(q['balance_J'] for q in rows),
        max_speed_fraction=max(q['speed_fraction'] for q in rows),
        max_work_fraction=max(q['work_fraction'] for q in rows)))


def verify(record=False):
    inputs={k:digest(HERE/k) for k in ('flex_arm.py','arm_loss.py','cut_scan.py','horizon.py',
            'evidence/cut-scan.json','evidence/cut-scan-grid.csv','evidence/flex-arm-traces.csv',
            'reference/brakes.csv')}
    base=json.loads((EVIDENCE/'cut-scan.json').read_text())
    need(base['grid']['sha256']==inputs['evidence/cut-scan-grid.csv'] and
         all(base['inputs'][k]==v for k,v in inputs.items() if k in base['inputs']),
         'Recheck the original cut scan first')
    exe,compiler=c.native_tool()
    need(compiler==base['compiler'],'Changed solver')
    old=c.read('cut-scan-grid')
    need(len(old)==14952,'Incomplete 120 ms scan')
    results=[]
    totals=[]
    packets=[]
    for batch in c.motion_grid():
        offset=len(results)
        trials=[replace(q,window=300) for q in batch]
        new,full=c.solve(exe,trials)
        rows=[compare(a,b) for a,b in zip(old[offset:offset+len(batch)],new,strict=True)]
        worst=max(range(len(new)),key=lambda k:new[k]['hand_motion_mm'])
        refined,extra=c.solve(exe,[replace(trials[worst],step=1)])
        s=summarize(rows,refined[0])
        print(s['case'],s['short_max_mm'],s['long_max_mm'],s['peak_after_ms'],
              s['over_mm'],s['over_without_flag'],s['long_end'],s['mesh_mm'],flush=True)
        results.extend(rows)
        totals.append(s)
        packets.extend([full,extra])
    need(len(results)==len(old) and sum(r['first_end'] for r in totals)==1698,'Coverage changed')
    notes=dict(compiler=compiler,inputs=inputs,packets=packets,calls=0,
               cases=sum(z['cases'] for z in packets))
    c.f.write('horizon',record,notes,grid=results,summary=totals)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    verify(**vars(ap.parse_args()))
