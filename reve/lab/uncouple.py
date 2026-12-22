"""Compare two passive formulations on all nominal and negative C cases."""
from concurrent.futures import ThreadPoolExecutor
import argparse
import csv
from revc import coast
from . import passive as m,coast_compare as cc
from .records import EVIDENCE,receipt,check

CASES=coast.EVIDENCE/'coast.csv'
INPUTS=[*m.CORE,'docs/rev-e/CUT-TEST.md',__file__,coast.__file__,'revc/island.py',
        'revc/actuator.py','revc/plant/motor.hpp','revc/tools/coast.cpp',
        CASES,coast.PROFILES,coast.EVIDENCE/'coast.json']
REF={'terminal_V':'peak_terminal_V','cap_V':'final_cap_V','dc_A':'peak_dc_A',
     'phase_A':'peak_phase_A','shaft_J':'shaft_mJ','initial_J':'initial_mJ'}
BOUNDS={'terminal_V':.020,'cap_V':.020,'dc_A':.1,'shaft_J':.0005}


def replay(fn,spec,legacy):
    p,path=m.compare_c(spec)
    old={k:float(legacy[v])*(1.e-3 if v.endswith('_mJ') else 1.) for k,v in REF.items()}
    rows=[]
    last=None
    for grid in (25.,12.5,6.25):
        t,_=m.study(fn,p,grid*1.e-9,spec.horizon_us*1.e-6,path)
        delta={k:t[k]-v for k,v in old.items()}
        check(abs(delta['initial_J'])<5.e-8,'initial field mismatch '+spec.name)
        below=old['terminal_V']<=float(legacy['limit_V'])
        row=dict(case=spec.name,ns=grid,losses=int(spec.losses),backdrive=int(spec.start is not None),
            above=int(not below),
            flip=int(below!=(t['terminal_V']<=float(legacy['limit_V']))),
            outside=int(any(abs(delta[k])>v for k,v in BOUNDS.items())),
            **{k:t[k] for k in old},
            **{'error_'+k:v for k,v in delta.items()},
            **{'change_'+k:t[k]-last[k] if last else '' for k in BOUNDS},
            artificial_J=t['numerical_J'],identity_J=t['residual_J'],last_A=t['last_A'])
        rows.append(row)
        last=t
    return rows


def run(workers=1,record=False):
    check(1<=workers<=4,'workers')
    program,info=m.library()
    fn=m.connect(program)
    with CASES.open() as f:table={r['name']:r for r in csv.DictReader(f)}
    trials=list(coast.jobs())
    check(len(trials)==len(table)==483,'passive originals changed')
    data=[]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for batch in pool.map(lambda t:replay(fn,t,table[t.name]),trials):data.extend(batch)
    groups=[]
    for key,rows in cc.group(data,['ns','backdrive']):
        g=dict(**key,count=len(rows),outside=sum(a['outside'] for a in rows),
           flip=sum(a['flip'] for a in rows),
           **{k:max(abs(t['error_'+k]) for t in rows) for k in BOUNDS},
           residual=max(t['identity_J'] for t in rows),
           artificial=max(t['artificial_J'] for t in rows))
        groups.append(g)
        print(g)
    files=cc.write('uncouple',[('cases',data,True),('comparison',groups,False)],record)
    receipt('uncouple',INPUTS,dict(tool=info,cases=len(data),thresholds=BOUNDS),record,files)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--record',action='store_true')
    p.add_argument('--workers',type=int,default=1)
    run(**vars(p.parse_args()))
