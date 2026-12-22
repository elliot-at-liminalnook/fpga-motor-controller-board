"""Compare the simplified landing search to the compiled servo with rotating magnetics and supply."""
from . import touchdown as t
import json
from .touchdown import fl, Candidate, dataclass, ct, replace, l, s, p, check, EVIDENCE, np, receipt, argparse, product

INPUTS=[*t.INPUTS,t.__file__,__file__,EVIDENCE/'touchdown.json',EVIDENCE/'touchdown-prediction.csv',
         EVIDENCE/'touchdown-rank.csv']
ENTER=None
PROGRAM="""
#include "../../controller/touchdown.h"
static thread_local EArrival goal_entry{};
extern "C" void announce(unsigned timed,unsigned until,unsigned when,float amps){
    goal_entry=EArrival{timed,until,when,amps};
}
"""


def insert(body):
    return PROGRAM+s.f.a.changed(body,
        ('el_update(&state,&plan,&packet)','e_touchdown(&state,&plan,&packet,&goal_entry)'),
        ('1u,8000u,0,60000,','1u,8000u,-60000,60000,'))


def library():
    global ENTER
    meta=fl.library(insert)
    ENTER=ct.CDLL(str(fl.OUT/'bin/arrival.so')).announce
    ENTER.argtypes=[ct.c_uint]*3+[ct.c_float]
    ENTER.restype=None
    return meta


@dataclass(frozen=True)
class Event:
    lot:str
    id:int
    choice:Candidate
    record:bool=False
    case:str='standard'

    def adapt(self,z,r,law):
        g=self.choice
        ENTER(g.scheduled,g.until,g.respond,g.pull)
        return z,t.start(r),replace(law,ceiling=g.ceiling,rate=g.rate,damping=g.zeta)

    def score(self,y,signals,waves):
        timed=self.choice.scheduled
        # An activation on the host clock is not evidence of contact.
        y.update(id=self.id,mode=self.choice.mode(),case=self.case,scheduled=timed,lot=self.lot,
                 prior_result=y['good'],prior_alarm_before_contact=y['early'],
                 pull_A=min(waves['issued']),draw_high=max(waves['link']),
                 before_contact=int(y['touch']>=0 and np.any(waves['issued'][:y['touch']]<0.)))
        if timed:
            y['bad']=int(y['status']!='ok')
            y['early']=''
            y['good']=int(not y['bad']and y['resting'] and y['touch']>=0 and y['effort']>=0)
        y['both']=y['good']*y['stable']
        y['clear']=y['both']*(1-y['impact'])
        y['with_warning']=y['good']*(1-y['impact'])
        for row in signals:row.update(id=self.id,case=self.case,mode=y['mode'],lot=self.lot)


def evaluate(job):
    i,event,speed,frac=job
    return fl.impact((i,'long',speed,frac),event)


def summarize(rows):
    groups=[]
    for (attrs,records) in p.cc.group(rows,['case','lot','id','mode','speed','L']):
        def high(k):return max(r[k]for r in records)
        def count(k):return sum(r[k]for r in records)
        groups.append(dict(**attrs,n=len(records),clear=count('clear'),good=count('good'),stable=count('stable'),
          worst=high('ground'),mean=np.mean([r['ground']for r in records]),warnings=count('impact'),
          stops=count('bad'),stroke=high('stroke_mm'),phase=high('peak_A'),peak_line=high('line_A'),
          peak_speed=high('peak_rad_s'),winding=np.mean([r['copper_J']for r in records]),
          returns=np.mean([r['returned_J']for r in records])))
    return groups


def run(record=False,workers=1):
    meta=library()
    grid=t.choices()
    keys=json.loads((EVIDENCE/'touchdown.json').read_text())['results']['choices']
    choices=[Event('selection',k,grid[k])for k in keys]
    jobs=list(product(t.SELECTION,choices,[1.2],[0.]))
    result,empty=s.a.collect(jobs,evaluate,workers)
    check(not empty and len(result)==len(jobs),'landing screening')
    prediction={(int(y['device']),int(y['id'])):y for y in fl.d.c.tables('touchdown-prediction')}
    for y in result:
        prev=prediction[y['device'],y['id']]
        peak=float(prev['peak'])
        y.update(predicted_N=peak,estimated_clear=int(peak<=t.LIMIT and float(prev['complete'])),
            estimated_settle=int(float(prev['complete'])))
    score=sorted(summarize(result),key=t.ranking)
    winners={name:next(y['id'] for y in score if y['mode']==name)
             for name in ('feedback','clock','retract')}
    files=p.cc.write('arrival',[('cases',result,True),('summary',score,False)],record)
    receipt('arrival',INPUTS,dict(compiled=meta,winners=winners,compared=len(result)),record,files)
    print(winners)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--workers',type=int,default=1)
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
