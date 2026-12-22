"""Split the pinned paired EPC2361 energy experiment into rising and falling events."""
from dataclasses import replace
from itertools import product
import argparse
import csv
import json

from revc import pack_edges as pe,heat_map as hm,gate_grid,drive_heat as dh
from . import open_spice as circuit,coast_compare as cc
from .records import check,ROOT,EVIDENCE,digest,receipt

em=pe.edge_map
ev=em.ev
CLOCK=60000.
PRE=ROOT/'revc/evidence'
SOURCE=PRE/'pack-edges.json'
REF=PRE/'pack-edges.csv'
SETUP=json.loads(SOURCE.read_text())
BASE=tuple(pe.AMPS)
GRID=(-72.,-68.,-64.,*BASE,64.,68.,72.)
CHECK=(-72.,-62.,-30.,-1.,0.,.7,30.,62.,72.)
INPUTS=[__file__,circuit.__file__,cc.__file__,dh.__file__,hm.__file__,SOURCE,REF,
        'docs/rev-e/POWER-TEST.md','revc/device_model.py','revc/reference/stage-switches.csv',
        'revc/evidence/driver-curve.json',*('revc/'+name for k in ('analysis','software') for name in SETUP[k])]
LIMIT=pe.edge_check.LIMIT


def split(task,traces):
    data=[ev.d.report(replace(task,up=first),z) for first,z in zip((True,False),traces,strict=True)]
    out={}
    for j,k in enumerate(('rise','fall')):
        r=data[j]
        for key in hm.LOSS:
            # subtract the static energy that would have occurred in
            # these intervals if the change at the command were ideal.
            field=key+'_W'
            before=task.before*r[field]
            after=(task.end-task.before)*data[1-j][field]
            out[k+'_'+key+'_uJ']=r[key+'_uJ']-.001*(before+after)
        out[k+'_bridge_uJ']=sum(out[k+'_'+n+'_uJ'] for n in hm.LOSS)
        out[k+'_upper_nC']=r['high_supply_nC']
        out[k+'_lower_nC']=r['low_supply_nC']
    return out


def point(i,step,solver):
    profile=pe.mode(42.)
    task=replace(profile.task(i),after=395.,step_ps=step,solver=solver)
    row,traces=em.capture(profile,i,ps=step,solver=solver,tail=395.,keep=True)
    check(not pe.edge_map.gate.quality(row) or row['quality'],'undisclosed quality')
    event=split(task,traces)
    maxerr=0.
    for k in (*hm.LOSS,'bridge'):
        key=k+'_uJ'
        delta=event['rise_'+key]+event['fall_'+key]-row[key]
        maxerr=max(maxerr,abs(delta))
    check(maxerr<1.e-5,'split event units')
    return dict(**row,**{k:float(x) for k,x in event.items()},edge_error=float(maxerr))


def experiment():
    with circuit.solvers():
        for i in (-72.,0.,60.,68.,72.):
            q=point(i,50.,'ngspice')
            print(i,*[q[k]for k in ['drain_V','pin_min_V','warnings','quality','rise_bridge_uJ',
                         'fall_bridge_uJ','edge_error']],flush=True)


def jobs():
    # Check withheld current points. Choose actual modeled
    # conditions and a lower time step for both independent solvers.
    for i in GRID:yield i,50.,'ngspice'
    for i in CHECK:
        if i not in GRID:yield i,50.,'ngspice'
        yield i,25.,'ngspice'
        yield i,25.,'xyce'


def task(args):
    name=','.join(map(str,args))
    try:
        row=point(*args)
    except (ValueError,RuntimeError) as exc:
        return name,None,str(exc)[-140:]
    return name,row,None


def evaluate(records):
    prev={r['current']:r for r in dh.read() if r['rail']==42. and r['purpose']=='grid'}
    checks=[];sequence=[]
    for amp in BASE:
        before=prev[amp]
        current=records[amp,50.,'ngspice']
        mismatch=[]
        for k,v in current.items():
            if k not in before:continue
            if v!=before[k] and str(v)!=str(before[k]):
                mismatch.append(k)
        sequence.append(dict(amp=amp,changed=' '.join(mismatch),quantity=len(mismatch),
            hashes=int(all(before[k]==current[k] for k in ('up_hash','down_hash')))))
    for i in CHECK:
        for which,a,b in [('step',(50.,'ngspice'),(25.,'ngspice')),
                          ('solver',(25.,'ngspice'),(25.,'xyce'))]:
            x,y=records[i,*a],records[i,*b]
            values={k:abs(x[k]-y[k]) for k in LIMIT}
            issues=[k for k,v in LIMIT.items() if values[k]>=v]
            for k in ('quality','warnings','over_1A'):
                if x[k]!=y[k] or (k=='quality' and x[k]):issues.append(k)
            checks.append(dict(amp=i,comparison=which,disagreement=' '.join(issues),**values,
                rise_uJ=abs(x['rise_bridge_uJ']-y['rise_bridge_uJ']),
                fall_uJ=abs(x['fall_bridge_uJ']-y['fall_bridge_uJ'])))
    return sequence,checks


def run(record=False,workers=1):
    from multiprocessing import get_context
    check(1<=workers<=4,'worker limit')
    work=list(jobs())
    check(len(work)==len(set(work)),'duplicate event')
    data={};failed=[]
    with circuit.solvers():
        meta=gate_grid.info()
        check(meta['device']==SETUP['device'],'EPC2361 model mismatch')
        with get_context('fork').Pool(workers) as pool:
            for arg,result in zip(work,pool.imap(task,work),strict=True):
                label,item,msg=result
                if item is None:
                    failed.append(label)
                    print('failed',label,msg,flush=True)
                    continue
                data[arg]=item
                print(len(data),len(work),label,item['quality'],item['warnings'],flush=True)
    check(not failed,('failed circuit executions',failed))
    replay,checks=evaluate(data)
    files=cc.write('line',[('cases',list(data.values()),True),('replay',replay,False),
                    ('check',checks,False)],record)
    receipt('line',INPUTS,dict(sources=meta,grid=GRID,solves=len(data)*2,
            changed=sum(bool(x['quantity']) for x in replay),
            discrepancies=sum(bool(x['disagreement']) for x in checks),
            warnings=sum(bool(z['warnings'] or z['quality']) for z in data.values())),record,files)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--workers',type=int,default=1)
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
