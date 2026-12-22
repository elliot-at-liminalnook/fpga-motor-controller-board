"""Charge staged message and timer work. A utilization pass is a necessary condition only."""
import argparse
from math import ceil
from . import endpoint as e,combined as c
from .combined import cc,receipt,EVIDENCE

INPUTS=[*e.INPUTS,e.__file__,__file__,c.b.__file__,
        *(EVIDENCE/k for k in ('periodic.json','endpoint.json','timer_table.json',
                       'periodic-summary.csv','endpoint-work.csv'))]


def estimates():
    values=c.b.read('endpoint-work')
    for level in ('optimistic','table','busy'):
        def cost(cpu,task):
            code,which=task.split('/') if '/'in task else(task,None)
            return max(int(r[level])for r in values if r['cpu']==cpu and r['path']==code and
                       (which is None or r['test']==which))
        for cpu,rate in [('m4',168),('m7',480)]:
            for scale in (1.,1.2):
                def cycles(key):return ceil(cost(cpu,key)*scale)
                functions=['check','check_apply','state','prepare_review','check_apply/empty']
                terms=[cycles(k) for k in functions]
                check,accepted,status,page,mid=terms
                total=accepted+status+page+mid
                for share in (1,2,4,8):
                    yield dict(cpu=cpu,level=level,stretch=scale,motors=share,
                         **dict(zip(['check','boundary','state','page','half'],terms,strict=True)),
                         per_ms=total*share,occupancy=round(total*share/(rate*1000),5),
                         validation_ns=ceil(1000*share*check/rate),state_ns=ceil(1000*status*share/rate),
                         update_ns=ceil(1000*page*share/rate),
                         within=int(check*share<=25*rate and status*share<=20*rate
                                    and page*share<=100*rate))


def budget():
    workload=c.b.read('periodic-summary')
    time=list(estimates())
    for level in ('optimistic','table','busy'):
        for line in ('extra','wire'):
            power,=[v for v in workload if (v['sender'],v['kind'],v['link'])==('report_clock',level,line)]
            for u in time:
                if u['cpu']!='m7' or u['level']!=level or u['motors']!=1 or u['stretch']!=1:continue
                # Time in shortest 1 ms period. Keep at least 20% unallocated.
                max_clocks=(480000-128)*4//5
                base=int(power['cycles'])*20
                for aux in (0,8,16):
                    slots=base+60*aux
                    for strategy,extra in [('none',0),('timer',u['page']),
                          ('all',u['per_ms']),('no_table',u['per_ms']-u['page'])]:
                        yield dict(level=level,line=line,extra=aux,strategy=strategy,
                             drive=slots,jobs=extra,limit=max_clocks,room=max_clocks-slots-extra,
                             initial=int(power['screen']),capacity=int(slots+extra<=max_clocks))


def run(record=False):
    costs=list(estimates())
    total=list(budget())
    files=cc.write('endpoint',[('allowances',costs,False),('total',total,False)],record)
    receipt('endpoint_budget',INPUTS,dict(estimates=len(costs),millisecond=len(total)),record,files)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
