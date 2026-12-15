"""Recoverable solver difficulties on a short, controlled waveform prefix."""
import argparse
from dataclasses import asdict,replace
import re
from . import edge_map as em,edge_dc,edge_check,driven
from .held import HERE,EVIDENCE,need,canonical,digest,data_hash
from .baseline import tab,rounded,save


def equations(body):
    return '\n'.join(x for x in body.splitlines() if not x.startswith(('.options','.nodeset')))


def cases():
    trials=list(em.workload())
    for j in (30,67,301,400):
        m,i=trials[j]
        t=replace(m.task(i),step_ps=12.5,up=False,after=36.)
        reference=edge_dc.solve(t)[0]['sw']
        for name,model in [('nominal',driven.Driven),('channel',edge_check.Guess),
                           ('coupled',edge_dc.Coupled),('SPICE3',edge_dc.Alternative)]:
            y=model(**asdict(t))
            need(equations(t.body())==equations(y.body()),'Circuit changed during DC search')
            err=warning=voltage=failed_ns=deck=''
            try:
                z,meta=driven.run(y)
                voltage=float(z['pole'][0])-reference
                warning=' '.join(meta['warnings'])
                deck=meta['sha256']
                classification='warned' if warning else 'computed'
            except ValueError as e:
                match=re.search(r'Timestep too small; time = ([\de.+-]+),.*trouble with node "([^"]+)"',str(e))
                if not match:raise
                failed_ns=float(match[1])*1e9
                err='time step '+match[2]
                classification='failed'
            yield rounded(dict(index=j,profile=m.name,current=i,method=name,result=classification,
                   initial_V=reference,error_V=voltage,warning=warning,failure=err,
                   time_ns=failed_ns,body=data_hash(y.body().encode()),solver_deck=deck))


def verify(record=False,local=False):
    if not em.transistor.device_model.MODEL.is_file():
        need(not record and not local,'Local model required')
        print('SKIP initial conditions')
        return
    rows=list(cases())
    need(len(rows)==16,'Initial conditions coverage')
    for j in sorted({x['index'] for x in rows}):
        need(any(x['result']=='computed' and abs(x['error_V'])<.000002 for x in rows if x['index']==j),
             'No matched steady solution')
    report=em.gate_grid.info()
    report.update(comparison=digest(HERE/'edge_start.py'),dc=digest(HERE/'edge_dc.py'),
                  initial=digest(HERE/'edge_check.py'),trial=digest(HERE/'edge_map.py'),
                  result=data_hash(tab(rows).encode()))
    print([(x['index'],x['method'],x['result']) for x in rows])
    save(EVIDENCE/'edge-start.csv',tab(rows),record)
    save(EVIDENCE/'edge-start.json',canonical(report),record)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--record',action='store_true')
    p.add_argument('--local',action='store_true')
    opts=p.parse_args()
    verify(opts.record,opts.local)
