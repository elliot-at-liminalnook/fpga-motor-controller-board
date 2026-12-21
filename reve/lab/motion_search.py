"""Select a bounded speed estimate by actual electromagnetic behavior."""
from concurrent.futures import ThreadPoolExecutor
from itertools import product
import argparse

from . import emf as e,field_search as f,coast_compare as cc,couple as c,wire
from .records import check,receipt,EVIDENCE

LOT='selection'
IDS=range(2700,2712)
INPUTS=[*e.INPUTS,e.__file__,__file__,EVIDENCE/'field-sources.json','docs/rev-e/MOTION-TEST.md']
DET=e.Detector
CH={
    'unchanged':DET(use=0.,phase=0.),
    'slow':DET(use=0.,phase=0.),
    'electrical':DET(.5,.1,phase=0.),
    'blend':DET(.5,.1),
    'prior':DET(.5,.1,phase=.96,options=1),
    'follow':DET(.78,.48,phase=.97,options=1),
    'steady':DET(.2,.04,phase=.97,options=1),
    'steady_low':DET(.13,.015,phase=.96,options=1),
    'variable':DET(.2,.04,phase=.97,options=3),
    'conditional':DET(.2,.04,phase=.96,options=3,quiet=.04),
    'late':DET(.2,.04,phase=.97,options=3,quiet=.07),
    'conservative':DET(.25,.04,phase=.8,options=3,quiet=.04,use=.85,change=.015),
    'near':DET(.65,.24,phase=.96,options=1,ahead=1.),
    'early':DET(.7,.28,phase=.965,options=1,ahead=2.75),
    'long':DET(.31,.058,phase=.99,options=1),
    'low':DET(.26,.058,phase=.97,options=1),
}
POLICIES={k:f.CHOICES['slow_change' if k=='slow' else 'change'] for k in CH}


def test(lib,x,n,config=None,det=None,cmd=None):
    controls=config or POLICIES[n]
    end,v,data=e.simulate(lib,x,det or CH[n],controls,cmd)
    return e.scoring(x,data,n,controls,end,v)


def block(arg):
    fn,lib,i,motor=arg
    reader=c.s.USERS[(i-IDS[0]+f.JOBS.index(motor))%4]
    fit=c.s.setup(fn,motor,reader,LOT,i)
    rows=[]
    for case in f.CASES:
        spec=c.Spec(motor=motor,case=case,reader=reader)
        x=c.prepare(fn,LOT,i,spec,fit)
        rows+=[test(lib,x,n) for n in CH]
    return rows


def run(record=False,workers=1):
    check(1<=workers<=4,'workers')
    path,meta=e.library()
    arrival,decoder=wire.library()
    fn=wire.connect(arrival)
    lib=e.connect(path)
    data=[]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for group in pool.map(block,product([fn],[lib],IDS,f.JOBS)):
            data+=group
            print(group[0]['index'],group[0]['motor'],len(data),flush=True)
    check(len(data)==len(CH)*len(f.CASES)*len(IDS)*len(f.JOBS),'run count')
    totals=f.compare(data,['mode'])
    winner=f.choose(totals,POLICIES)
    by_hardware=f.compare(data,['motor','mode'])
    per_motor=[f.choose(a,POLICIES) for _,a in cc.group(by_hardware,['motor'])]
    tactics=f.compare(data,['motion','mode'])
    files=cc.write('motion',[('trials',data,True),('selection',totals,False),
          ('cases',tactics,False),('motor',by_hardware,False)],record)
    print('winner',winner)
    receipt('motion',INPUTS,dict(lot=LOT,ids=list(IDS),compiled=meta,wire=decoder,
              overall=winner,per_motor=per_motor,options={k:vars(z) for k,z in CH.items()}),record,files)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    ap.add_argument('--workers',type=int,default=1)
    run(**vars(ap.parse_args()))
