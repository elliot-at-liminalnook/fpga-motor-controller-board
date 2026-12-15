"""Reconstruct the mitigation grid without suppressing failed simulations."""
import argparse
import json
from . import edge_trade as et, gate_result, edge_map as em
from .held import HERE,EVIDENCE,digest,canonical,data_hash,need
from .baseline import tab,save


def partition(data,failures):
    tasks=list(et.trials())
    failed={r['case'] for r in failures}
    need(len(failed)==len(failures) and failed<=set(range(len(tasks))),'Invalid failure records')
    for p in failures:
        m,i=tasks[p['case']]
        need((p['profile'],p['amp'])==(m.name,i),'Mislabelled failure')
    rows={}
    for j,v in zip((k for k in range(len(tasks)) if k not in failed),data,strict=True):
        m,i=tasks[j]
        need((m.name,i,et.engine(m),50.)==(v['profile'],v['current'],v['solver'],v['step_ps']),
             'Displaced solver row')
        rows[j]=v
    return rows,sorted(failed)


def recover(data,failures):
    grid,missing=partition(data,failures)
    tasks=list(et.trials())
    retry=[]
    for j in missing:
        m,i=tasks[j]
        tail=700. if m.name.startswith('longer') else 395.
        for ps in (25.,12.5,37.5,6.25):
            entry=dict(index=j,profile=m.name,amp=i,solver=et.engine(m),step_ps=ps)
            try:
                row,_=em.capture(m,i,solver=et.engine(m),ps=ps,tail=tail)
                retry.append(dict(**entry,state=row['quality'] or 'complete'))
                grid[j]=row
                if not row['quality']:break
            except (ValueError,RuntimeError) as err:
                retry.append(dict(**entry,state=type(err).__name__))
                print(entry,str(err)[-150:])
    need(len(grid)==len(tasks),'Unresolved solver gap in mitigation grid')
    return [grid[j] for j in range(len(tasks))],retry


def verify(record=False,local=False):
    if not em.transistor.device_model.MODEL.is_file():
        need(not local and not record,'Local model required')
        print('SKIP failed mitigation retry')
        return
    path=EVIDENCE/'edge-trade.json'
    meta=json.loads(path.read_text())
    need(meta['detail']==digest(EVIDENCE/'edge-trade.csv'),'Changed initial scan')
    rows,retry=recover(gate_result.read('edge-trade'),meta['failed'])
    full=tab(rows)
    print(retry,flush=True)
    save(EVIDENCE/'trade-grid.csv',full,record)
    save(EVIDENCE/'trade-grid.json',canonical(dict(recipe=digest(HERE/'trade_restore.py'),
       raw=digest(path),retries=retry,grid=data_hash(full.encode()))),record)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--local',action='store_true')
    ap.add_argument('--record',action='store_true')
    a=ap.parse_args()
    verify(a.record,a.local)
