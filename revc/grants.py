"""Exercise the actual C reservation and receipt logic at full lane width."""
import json
import math
from .dispatch import fixture
from .harness import Setting,size
from .held import need,digest
import argparse
from .build import HERE,Target,compile_top,run,versions,inputs
from .held import EVIDENCE,canonical
from .baseline import save,rounded,tab

TARGET=Target('transaction',(HERE/'rtl/allowance.sv',HERE/'test/transaction.sv'),
                  HERE/'test/transaction.cpp',('--threads','1'))


def conservative(s,state,bank_limit,spare,quantum=.125):
    """Current grants bound the vanishing of every regenerative contribution."""
    v=s.supply[0]
    wired=size('local_bus',s)
    tasks=fixture(wired,s,state,v)
    need(0<=spare<1 and 0<quantum and bank_limit>0,'Current allowance')
    budget=math.floor(bank_limit*(1.-spare)/quantum)
    need(budget<4096,'Exceeds trial grant width')
    # Count idle draw in each branch. The lower local voltage is the worst
    # at which we expect to meet its request from the assigned DC current.
    def unit(r):
        grants=[]
        for t in tasks:
            i=t.floor+r*(t.request-t.floor)
            grants.append(math.ceil(max(0.,t.watts(i))/(v*(1.-s.drop_target))/quantum))
        return sum(grants)
    lo=0.
    hi=1.
    if unit(1.)<=budget:
        lo=1.
    elif unit(0.)<=budget:
        for _ in range(28):
            mid=.5*(lo+hi)
            if unit(mid)<=budget:
                lo=mid
            else:
                hi=mid
    possible=unit(0.)<=budget
    need(not possible or unit(lo)<=budget,'Round grants UP, supply DOWN')
    return rounded(dict(axes=s.axes,cells=s.cells,gear=s.gear,request=state,reference_V=v,
              assumed_min_local_V=v*(1.-s.drop_target),pack_A=bank_limit,reserve_pct=100*spare,
              resolution_A=quantum,available_A=budget*quantum,
              floor_grants_A=unit(0.)*quantum,full_grants_A=unit(1.)*quantum,
              awarded_A=unit(lo)*quantum if possible else '',portion_pct=100*lo if possible else '',
              urgent_H_A=(30.+30.*lo)*8./s.gear if possible else '',
              decision='unavailable' if not possible else 'full' if lo==1. else 'partial'))


def verify(record=False):
    exe=compile_top('allowance',TARGET)
    result=json.loads(run(exe))
    save(EVIDENCE/'allowance.json',canonical(dict(inputs=inputs(TARGET),tools=versions(),
            result=result)),record)
    rows=[conservative(Setting(axes=n,cells=v,gear=g),command,150*n/24,spare)
         for n in (24,48) for v in (8,10) for g in (8,12)
         for command in ('two catch','all peak') for spare in (0.,.02,.05,.1,.2)]
    save(EVIDENCE/'grant-budget.csv',tab(rows),record)
    save(EVIDENCE/'grant-budget.json',canonical(dict(code=digest(HERE/'grants.py'),
            dispatch=digest(HERE/'dispatch.py'),allowances=digest(HERE/'rtl/allowance.sv'),
            demand=digest(EVIDENCE/'allocation.json'),scenarios=len(rows))),record)
    print('Independent allocation banks',result)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    verify(ap.parse_args().record)
