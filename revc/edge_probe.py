"""Inspect anomalous native time steps in a switching solver without smoothing them away."""
import argparse
import numpy as np
from dataclasses import replace
from . import gate_result as results,edge_check as checks,edge_map,driven
from .held import HERE,EVIDENCE,WORK,digest,canonical,need,data_hash
from .baseline import tab,save,rounded


def diagnostics(z):
    t=z['t']*1.e9
    v=z['pole']
    dt=np.diff(t)
    need(np.min(dt)>0,'Nonincreasing solver time')
    rates=np.diff(v)/dt
    j=np.argmax(abs(rates))
    y=(t[j]+t[j+1])*.5
    local=max(0,j-6),min(len(v),j+8)
    events=[dict(relative=k-j,t_ns=float(f'{t[k]:.16g}'),v=float(f'{v[k]:.16g}'),
                 delta_ps=float((t[k]-t[k-1])*1000.) if k else 0.,
                 previous_rate=float(rates[k-1]) if k else 0.)
            for k in range(*local)]
    summary=dict(t_ns=float(y),native_ps=float(dt[j]*1000.),
                 min_ps=float(min(dt)*1000.),signed_step_mV=float(v[j+1]-v[j])*1000.,
                 native_V_ns=float(rates[j]),pole_min=float(min(v)),pole_max=float(max(v)))
    for width in (.01,.05,.1,.25,.5):
        # The largest signed slope of a piecewise-linear trace over
        # a fixed time interval occurs when an endpoint meets a knot.
        high=max(np.max(np.abs((np.interp(t+width,t,v)-v)/width)),
                 np.max(np.abs((v-np.interp(t-width,t,v))/width)))
        at=(np.interp(y+.5*width,t,v)-np.interp(y-.5*width,t,v))/width
        key=str(round(width*1000))+'_ps'
        summary['max_'+key]=float(high)
        summary['here_'+key]=float(at)
    return rounded(summary),events


def probes():
    data=results.read('edge-map')
    sizes=checks.choose(data)
    probes=[j for j,labels in sizes.items() if 'slope' in labels]
    print('Unusual steps',probes,flush=True)
    for j in probes:
        m,amp=list(edge_map.workload())[j]
        for method in ('ngspice','xyce'):
            for ps in (50.,25.,12.5):
                for up in (True,False):
                    task=replace(m.task(amp),after=360.,step_ps=ps,solver=method,up=up)
                    z,meta=driven.run(task)
                    if method=='ngspice' and ps==50.:
                        key='up_hash' if up else 'down_hash'
                        need(meta['sha256']==data[j][key],'Unmatched stress source')
                    summary,local=diagnostics(z)
                    head=dict(index=j,profile=m.name,current=amp,up=int(up),solver=method,max_ps=ps)
                    print(j,method,ps,int(up),summary['native_V_ns'],summary['native_ps'],
                          summary['signed_step_mV'],summary['max_10_ps'],meta['warnings'],flush=True)
                    yield dict(**head,**summary,warnings=len(meta['warnings']),deck=meta['sha256']),[
                            dict(**head,**line) for line in local]


def verify(record=False,local=False):
    if not edge_map.transistor.device_model.MODEL.is_file():
        need(not record and not local,'Local model required')
        print('SKIP voltage step review')
        return
    rows=[]
    raw=[]
    for summary,selected in probes():
        rows.append(summary)
        raw.extend(selected)
    need(len(rows)>0 and len(rows)%12==0,'Time-step comparison')
    meta=edge_map.gate_grid.info()
    meta.update(source=digest(HERE/'edge_probe.py'),selection=digest(HERE/'edge_check.py'),
                parent=digest(EVIDENCE/'edge-map.json'),summary=data_hash(tab(rows).encode()),
                native=data_hash(tab(raw).encode()))
    save(EVIDENCE/'edge-probe.csv',tab(rows),record)
    save(EVIDENCE/'edge-steps.csv',tab(raw),record)
    save(EVIDENCE/'edge-probe.json',canonical(meta),record)


if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--record',action='store_true')
    a.add_argument('--local',action='store_true')
    opt=a.parse_args()
    verify(opt.record,opt.local)
