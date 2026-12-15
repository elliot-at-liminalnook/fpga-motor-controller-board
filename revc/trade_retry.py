"""Re-test any failed fine integration under equivalent source constraints."""
import argparse
from dataclasses import asdict,replace
import json
from . import edge_trade as et,edge_trade_check as etc,driven,rail_form,edge_map as em,gate_result as gr
from .held import HERE,EVIDENCE,digest,data_hash,canonical,need
from .baseline import tab,save


class Retry(driven.Driven):
    def body(self):
        b=super().body()
        if self.snub_pf:
            b=rail_form.eliminate(b,self.boost)
            if self.attempt==2:
                # A voltage probe with a fixed numerical offset. Neither
                # terminal of the pull-up model reads that offset.
                b=b.replace('Vdch hrail sw 0','Vdch hrail sw 0.125')
        if self.solver=='ngspice':
            b+='\n.options itl1=300 itl4=150 gminsteps=2'
            if self.attempt==1:b+=' trtol=1'
            if self.attempt==3:
                # Only change the hints on the high side of the gate driver.
                hi=0. if self.up else self.rail-self.current*self.series
                guess=hi+(0. if self.snub_pf else self.boost)
                b+=f'\n.nodeset V(hrail)={guess:.12g}'
        return b


class Initial(Retry):attempt=0
class LocalError(Retry):attempt=1
class ProbeOffset(Retry):attempt=2
class MoreHints(Retry):attempt=3
VARIANTS=(Initial,LocalError,ProbeOffset,MoreHints)


def selection(case,variant):
    class Mode(em.Mode):
        def task(self,i):
            return variant(**asdict(super().task(i)))
    return Mode(**vars(case))


def token(q):return q['index'],q['solver'],q['step_ps']


def pending(fine,failures):
    keys=[token(z) for z in fine if z['quality']]+[token(f) for f in failures]
    need(len(set(keys))==len(keys),'Duplicate failed trial')
    return sorted(keys)


def run(grid,fine,failed):
    tasks=list(et.trials())
    modified=[]
    attempts=[]
    for idx,solver,ps in pending(fine,failed):
        x,amp=tasks[int(idx)]
        tail=grid[int(idx)]['after']+100.
        for variant in VARIANTS:
            rec=dict(index=idx,solver=solver,step_ps=ps,options=variant.__name__)
            m=selection(x,variant)
            try:
                row,_=em.capture(m,amp,solver=solver,ps=ps,tail=tail)
            except (RuntimeError,ValueError) as err:
                attempts.append(dict(**rec,issue=type(err).__name__,**etc.problem(err)))
                print(attempts[-1],flush=True)
                continue
            attempts.append(dict(**rec,issue=row['quality']))
            print(attempts[-1],flush=True)
            if not row['quality']:
                modified.append(dict(index=idx,rail_eliminated=int(bool(x.rc_pf)),**row))
                break
    return modified,attempts


def read_data(filename):
    return json.loads((EVIDENCE/(filename+'.json')).read_text())


def reconcile(fine,failures,retry):
    needed=set(pending(fine,failures))
    by={token(z):z for z in retry}
    need(len(by)==len(retry) and set(by)<=needed and all(not x['quality'] for x in retry),
         'Unrequested retry or unresolved replacement')
    successful=[z for z in fine if token(z) not in by]+list(by.values())
    return sorted(successful,key=lambda x:(x['index'],x['solver'],-x['step_ps'])),[z for z in failures if token(z) not in by]


def verify(record=False,local=False):
    if not em.transistor.device_model.MODEL.is_file():
        need(not local and not record,'Model needed')
        print('SKIP supplemental DC integration')
        return
    meta=read_data('trade-verify')
    need(meta['raw']==digest(EVIDENCE/'trade-fine.csv') and
          read_data('trade-grid')['grid']==digest(EVIDENCE/'trade-grid.csv'),'Unmatched source')
    fine=gr.read('trade-fine')
    grid=gr.read('trade-grid')
    etc.screen(grid)
    modified,attempts=run(grid,fine,meta['failed'])
    _,failed=reconcile(fine,meta['failed'],modified)
    s=tab(modified) if modified else ''
    receipt=dict(inputs=digest(EVIDENCE/'trade-verify.json'),startup=digest(HERE/'trade_retry.py'),
              attempts=attempts,unrecovered=failed,results=data_hash(s.encode()))
    save(EVIDENCE/'trade-retry.csv',s,record)
    save(EVIDENCE/'trade-retry.json',canonical(receipt),record)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    ap.add_argument('--local',action='store_true')
    args=ap.parse_args()
    verify(args.record,args.local)
