"""Exercise the short-history check on the original processor fault set."""
from contextlib import contextmanager
import argparse
import math
import json
from . import curve_bound as cb,guarded as g,gate_result
from .variants import unique
from .held import HERE,EVIDENCE,WORK,digest,data_hash,canonical,need
from .baseline import rounded,save,tab

MORE=(*g.WITH,'m4/curvature.h')


def rewrite(files):
    # Both emulation and the separate host calculation must call the
    # new entry point. The underlying position checks remain intact.
    code=dict(files)
    for item in ('angle_guard.c','guarded.cpp'):
        text=unique(files[item],'#include "angle_guard.h"','#include "curvature.h"')
        text=unique(text,'angle_check(','curve_check(')
        if item=='angle_guard.c':
            text=unique(text,'AngleState* state','CurveState* state')
        else:
            text=unique(text,'AngleState state{}','CurveState state{}')
            text=unique(text,'AngleState copy=state','CurveState copy=state')
        code[item]=text
    return code


@contextmanager
def build():
    with g.m4run.test_program('guarded.cpp',MORE) as (wd,tool,meta):
        base={item:(wd/'m4'/item).read_text() for item in ('angle_guard.c','guarded.cpp')}
        meta['patches']={}
        for path,body in rewrite(base).items():
            (wd/'m4'/path).write_text(body)
            meta['patches'][path]=digest(wd/'m4'/path)
        tool(*g.m4run.CXX,'m4/guarded.cpp','-l:libunicorn.so.2','-o','simulation')
        meta['unused_collector']=g.acquired.compile_collector(wd,tool)
        meta['guard']=g.compile_check(wd,tool)
        yield wd,tool,meta


def evaluate(t,rows,prior,forecast):
    origin=t.origin()
    r=t.run
    need(len(rows)==3200 and all(v['frame']==j for j,v in enumerate(rows)),'Wrong history length')
    for v,expected in zip(rows,cb.checked(rows,t.mode),strict=True):
        need(tuple(v[k] for k in ('veto','movement','change','separate'))==expected,'History decision')
        need(all(math.isfinite(q) for q in v.values()),'Invalid response')
        if v['veto']:need(not v['enabled'] and v['stop'],'Veto after pulse')
        k=int(v['frame'])
        target=t.demand*1e6*max(0.,min(1.,(k-8.)/55.))
        need(abs(target-v['request'])<=.50001,'Unexpected effort request')
    def first(k):return next((i for i,z in enumerate(rows) if z[k]),-1)
    def peak(seq,k):return max(abs(z[k]) for z in seq)
    stop,veto,trip=[first(k) for k in ('stop','veto','trip')]
    need(prior['trial']==forecast['trial']==t.label and veto==forecast['frame'] and
        rows[-1]['veto']==forecast['reason'],'Different from prior replay')
    if veto>=0:need(stop==veto and not any(z['active'] for z in rows[stop+1:]),'Latch lost')
    active=[z for z in rows if z['active']]
    event=rows[origin:]
    response=peak(event[:100],'q')
    phase=peak(event[:100],'high')
    final=math.fsum(z['q'] for z in rows[-200:])/200.
    if not forecast['changed'] and origin==prior['origin']:
        need(math.isclose(response,prior['first5ms_q'],rel_tol=1.e-7,abs_tol=1.e-8) and
             math.isclose(final,prior['final_mean_A'],rel_tol=1.e-7,abs_tol=1.e-8),
             'Changed trajectory without a changed gate')
    if t.fault=='ok':state='early inhibit' if stop>=0 else 'normal'
    else:state='caught' if veto>=0 else 'escaped'
    result=dict(trial=t.label,reason=t.fault,policy=t.mode,speed=t.speed,request=t.demand,status=state,
        expected=forecast['frame'],original=prior['first_veto'],changed=forecast['changed'],
        stopped=stop,physical_trip_model=trip,cause=rows[-1]['veto'],origin=origin,
        disable_us=(stop+1-origin)*50 if stop>=origin else '',old_us=prior['before_disable_us'],
        peak_5ms_A=response,original_5ms_A=prior['first5ms_q'],phase_5ms_A=phase,
        mean_end_A=final,last_frame=max(z['frame'] for z in active),samples=r.n,
        guard_clocks=peak(active,'g_busy'),controller_clocks=peak(active,'c_busy'))
    for us in (0,16,24,32):
        result['margin_'+str(us)]=min(g.deadline(r,v,us) for v in active)
    return rounded(result)


def run(jobs,baseline,reference):
    header=g.ar.grids(g.ar.hm.read_checked(),{'warm'})
    path=WORK/'curve-trace.txt'
    text=''
    results=[]
    with build() as (wd,tool,meta),path.open('w') as f:
        for start in range(0,len(jobs),5):
            group=jobs[start:start+5]
            batch=''.join(t.code() for t in group)
            text+=batch
            (wd/'points').write_text(header+batch)
            raw=tool('bash','-ec','exec ./simulation <points')
            f.write(raw)
            it=iter(raw.splitlines())
            for job in group:
                packet=[]
                r=job.run
                for _ in range(r.frames):
                    name,*row=next(it).split()
                    need(name==r.name,'Wrong guard fixture')
                    packet.append(dict(zip(g.FIELDS,map(float,row),strict=True)))
                result=evaluate(job,packet,baseline[job.label],reference[job.label])
                print(job.label,result['status'],result['disable_us'],result['peak_5ms_A'],flush=True)
                results.append(result)
            need(next(it,None) is None,'Extra trace records')
            (WORK/'curve-guard.csv').write_text(tab(results))
    meta.update(stimulus=data_hash(text.encode()),curve=data_hash(header.encode()),trace=digest(path))
    return results,meta


def verify(record=False):
    tests=[t for t in g.trials() if t.enforce]
    ref={v['trial']:v for v in gate_result.read('curve-replay')}
    baseline={v['trial']:v for v in gate_result.read('guarded')}
    need(len(tests)==len(ref)==112 and len(baseline)==115,'Unmatched comparisons')
    results,meta=run(tests,baseline,ref)
    previous=json.loads((EVIDENCE/'guarded.json').read_text())
    need(meta['code_hash']==previous['code_hash'],'Controller changed')
    samples={v['trial']:v for v in results}
    for k in ('slow_both_frozen_3','slow_freeze_3','slow_reverse_3','step_v64'):
        need(samples[k]['disable_us'] in (50,100),'Late angular veto')
    need(samples['loaded_common_start_3']['mean_end_A']< -14. and
         samples['normal_j2']['status']=='early inhibit','Missed adverse result')
    meta.update(files={k:digest(HERE/k) for k in ('curve_guard.py','curve_bound.py','guarded.py',
       'evidence/guarded.json','evidence/curve-bound.json')},results=data_hash(tab(results).encode()))
    save(EVIDENCE/'curve-guard.csv',tab(results),record)
    save(EVIDENCE/'curve-guard.json',canonical(meta),record)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    verify(ap.parse_args().record)
