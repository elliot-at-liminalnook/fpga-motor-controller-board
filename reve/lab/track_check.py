"""Fresh moving cases, including hidden timing, common noise and frozen words."""
from concurrent.futures import ThreadPoolExecutor
from itertools import product
import argparse
import json

from . import moving as m,track_search as search,wire,coast_compare as cc
from .records import check,receipt,EVIDENCE

LOT='challenge'
IDS=range(2560,2576)
CENTER='M83'
FAULTS=('locked','colored','lag','trigger','drift','noisy','thermal','moved','stale',
        'garbled','drop','late','cross','open')
HARSH=('positive','reverse','rest','collision')
CHOICE=EVIDENCE/'tracking.json'
INPUTS=[*search.INPUTS,__file__,search.__file__,CHOICE]


def batch(args):
    fn,lib,i,selected=args
    data=[]
    for k,q in product(m.SPEED,m.USERS):
        dev=m.setup(fn,k,q,LOT,i)
        pick=search.config(selected,q)
        for case in m.MOTIONS:
            data+=search.run_one(lib,dev,q,LOT,i,case,'plain',[(0,.1),pick])
        if k==CENTER:
            for stress,case in product(FAULTS,HARSH):
                data+=search.run_one(lib,dev,q,LOT,i,case,stress,[pick])
    return data


def faults(rows):
    out=[]
    for key,part in cc.group(rows,['fault','reader']):
        before=[r for r in part if r['delay_us']=='']
        late=[r for r in before if r['first']<2400]
        live=[r for r in before if r['first']==2400]
        out.append(dict(**key,runs=len(part),stopped=len(part)-len(live),before=len(late),
            detected0=sum(r['delay_us']==0 for r in part),undetected=len(live),
            angle_bad_while_live=sum(not r['within'] for r in live),
            median=cc.quantile(live,'upcoming_rms',.5),
            worst=cc.quantile(live,'upcoming_peak',1.),max_emf=cc.quantile(live,'emf_rms',1.)))
    return out


def run(record=False,workers=1):
    check(1<=workers<=4,'workers')
    path,flags=wire.library()
    so,meta=m.compile_track()
    fn=wire.connect(path)
    lib=m.attach(so)
    selected=json.loads(CHOICE.read_text())['results']['configurations']
    rows=[]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for part in pool.map(batch,product([fn],[lib],IDS,[selected])):
            rows+=part
            print(part[0]['index'],len(rows),flush=True)
    normal=[r for r in rows if r['fault']=='plain']
    adverse=[r for r in rows if r['fault']!='plain']
    check(len(normal)==len(IDS)*len(m.SPEED)*len(m.MOTIONS)*len(m.USERS)*2 and
          len(adverse)==len(IDS)*len(FAULTS)*len(HARSH)*len(m.USERS),'case coverage')
    base=search.report(normal,['reader','method','step'])
    detail=search.report(normal,['motor','reader','method','step'])
    cases=search.report([r for r in normal if r['method']!='difference'],['reader','motion'])
    files=cc.write('predict',[('summary',base,False),('motor',detail,False),
            ('paths',cases,False),('fault',faults(adverse),False),('trials',rows,True)],record)
    receipt('predict',INPUTS,dict(encoders=flags,tracker=meta,lot=LOT,ids=list(IDS),
            speeds=m.SPEED,uncertain=FAULTS,stress_motions=HARSH),record,files)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    ap.add_argument('--workers',type=int,default=1)
    run(**vars(ap.parse_args()))
