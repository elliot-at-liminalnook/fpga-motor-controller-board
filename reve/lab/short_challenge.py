"""Compare every timing winner against the intact physical model."""
import argparse
import json

from . import pulse_budget as b
from .short_select import comp
from .records import EVIDENCE,check,receipt

INPUTS=[*b.INPUTS,b.__file__,__file__,EVIDENCE/'allocation.json']
IDS=range(4380,4386)


def chosen():
    entries=json.loads((EVIDENCE/'allocation.json').read_text())['results']['finish']
    check(set(entries)==set(b.work.CLASSES),'missing schedule')
    plans=b.work.keys(b.work.PLANS)
    names=['coarse','fine',*(item['name'] for item in entries.values())]
    return [plans[k] for k in dict.fromkeys(names)]


def run(record=False,workers=1):
    info,tables=comp.evaluate('challenge',IDS,chosen(),workers,True,True,b.work.build,b.work.connect)
    files=b.cc.write('held_cpu',tables,record)
    receipt('held_cpu',INPUTS,info,record,files)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    ap.add_argument('--workers',type=int,default=1)
    run(**vars(ap.parse_args()))
