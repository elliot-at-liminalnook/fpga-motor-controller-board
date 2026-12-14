"""Exercise the proposed separate monitor across clock frequencies and phases."""
import argparse
import json
from . import build
from .held import HERE,EVIDENCE,canonical,digest
from .baseline import save


def verify(record=False):
    target=build.Target('pulse_guard',(HERE/'rtl/pulse_guard.sv',),HERE/'test/guard.cpp',('-Wno-WIDTH',))
    exe=build.compile_top('guard',target)
    result=json.loads(build.run(exe))
    audit=canonical(dict(inputs=build.inputs(target),tools=build.versions(),flags=target.flags,
                         result=result,runner=digest(HERE/'guard.py')))
    save(EVIDENCE/'guard.json',audit,record)
    print(result)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true')
    verify(parser.parse_args().record)
