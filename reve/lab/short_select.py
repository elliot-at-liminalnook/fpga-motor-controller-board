"""Choose one finalist within each timing class, keeping failed schedules visible."""
from . import advance_cost as ac,short_compare as comp,short as d
from .short import Plan
from .records import EVIDENCE,receipt,check
import argparse
import json

INPUTS=[*comp.INPUTS,comp.__file__,*ac.INPUTS,ac.__file__,EVIDENCE/'prepared.json',
        EVIDENCE/'ahead.json',EVIDENCE/'high_cpu.json',__file__]
IDS=range(4200,4204)
PLANS=[
    Plan('coarse',divider=1),Plan('fine'),Plan('small',1,n=8),
    Plan('mixed',2,.98,n=8),Plan('mixed_low',2,.98,'fast_soft',8),
    Plan('mixed_short',2,.98,'fast_mid',6),
    Plan('late12',0),Plan('split12',0),Plan('split10',0,n=10),
    Plan('split8',0,n=8),Plan('split_soft',0,mode='fast_soft',n=8),
    Plan('split_mid',0,mode='fast_mid',n=12),Plan('split16',0,n=16)]
CLASSES=dict(g4=['small','mixed','mixed_low','mixed_short'],
             h7_mapped=['split8','split_soft','split10','split12','split_mid'],
             h7_fixed=['split8','split_soft','split10','split12','split_mid','split16'])


def build():
    options=dict(small=d.library(),late=d.library(high=True),early=d.library(high=True,early=True))
    return {k:v[0] for k,v in options.items()},{k:v[1] for k,v in options.items()}


def connect(libs):
    all_libs={k:d.connect(v) for k,v in libs.items()}
    def bind(p):
        name='early' if p.name.startswith('split') else ('late' if p.name=='late12' else 'small')
        return all_libs[name](p)
    return bind


def keys(plans):
    return {p.name:p for p in plans}


def run(record=False,workers=1):
    info,tables=comp.evaluate('selection',IDS,PLANS,workers,False,False,build,connect)
    files=comp.cc.write('pulse_choice',tables,record)
    receipt('pulse_choice',INPUTS,info,record,files)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--workers',type=int,default=1)
    ap.add_argument('--record',action='store_true')
    run(**vars(ap.parse_args()))
