"""Find how close the discontinuous 100 V decision is to mesh uncertainty."""
import argparse
from . import edge_map as em,gate_result
from .held import HERE,WORK,EVIDENCE,digest,canonical,need,data_hash
from .baseline import rounded,tab,save


def points(rows):
    # Preserve a borderline voltage separately from the native slope
    # check. The 30 mV region exceeds the observed change on refinement.
    return [j for j,r in enumerate(rows) if abs(r['drain_V']-100.)<=.030]


def assess(experiments):
    g={(p['solver'],p['step_ps']):p for p in experiments}
    need(len(experiments)==4 and len(g)==4,'Incomplete boundary pair')
    p,q,x,y=[g[(s,t)] for s in ('ngspice','xyce') for t in (6.25,3.125)]
    def differences(key):return max(abs(p[key]-q[key]),abs(x[key]-y[key]),abs(q[key]-y[key]))
    return rounded(dict(index=q['index'],profile=q['profile'],amp=q['current'],
         ng_V=q['drain_V'],xy_V=y['drain_V'],span_V=differences('drain_V'),
         ng_ns=q['above100_ns'],xy_ns=y['above100_ns'],span_ns=differences('above100_ns'),
         same_side=int(len({r['drain_V']>=100. for r in experiments})==1),
         numerical=int(not any(r['quality'] for r in experiments) and differences('drain_V')<.005)))


def verify(record=False,local=False):
    if not em.transistor.device_model.MODEL.is_file():
        need(not record and not local,'Missing local model')
        print('SKIP voltage boundary')
        return
    jobs=list(em.workload())
    original=gate_result.read('edge-map')
    selected=points(original)
    raw=[]
    reviews=[]
    need(selected,'No close cases')
    for j in selected:
        m,amp=jobs[j]
        rows=[]
        for s in ('ngspice','xyce'):
            for step in (6.25,3.125):
                r,_=em.capture(m,amp,solver=s,ps=step,tail=370.)
                rows.append(dict(index=j,**r))
                print(j,s,step,r['drain_V'],r['above100_ns'],r['quality'],flush=True)
        raw+=rows
        reviews.append(assess(rows))
    info=em.gate_grid.info()
    info.update(profile=digest(HERE/'edge_map.py'),
                review=digest(HERE/'edge_boundary.py'),parent=digest(EVIDENCE/'edge-map.csv'),
                cases=data_hash(tab(raw).encode()),validation=data_hash(tab(reviews).encode()))
    save(EVIDENCE/'edge-boundary.csv',tab(raw),record)
    save(EVIDENCE/'edge-fence.csv',tab(reviews),record)
    save(EVIDENCE/'edge-boundary.json',canonical(info),record)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    ap.add_argument('--local',action='store_true')
    opt=ap.parse_args()
    verify(opt.record,opt.local)
