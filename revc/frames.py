"""Independent width integrals on constant and changing carrier requests."""
import argparse
import json
from .held import HERE,HDL,EVIDENCE,canonical,need
from . import build
from .baseline import save
from .drive import CARRIER


def verify(record=False):
    case=build.Target('frame_bank',(HDL[7],CARRIER,HERE/'test/frame.sv'),HERE/'test/frame.cpp',('-Wno-WIDTH',))
    exe=build.compile_top('frame_bank',case)
    result=json.loads(build.run(exe))
    need(result['widths']==901*7*3 and result['periods']==901*19,'Incomplete carrier test')
    print('Pulse integral and mutual exclusion',result)
    save(EVIDENCE/'frames.json',canonical(dict(inputs=build.inputs(case),tools=build.versions(),
                flags=case.flags,result=result)),record)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true')
    verify(parser.parse_args().record)
