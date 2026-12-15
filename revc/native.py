"""Compile and run serial C++ checks without using the held board's build tree."""
import argparse
import json
import subprocess as sp
from .held import HERE,ROOT,WORK,EVIDENCE,canonical,digest,need,data_hash
from . import circuit,analog

CXX=('g++','-O2','-std=c++17','-Wall','-Wextra','-Werror')
PERMIT=('plant/permission.hpp','plant/permission.inc')
SUITES={'friction': ('test/friction.cpp','plant/friction.hpp','plant/servo.hpp'),
        'discipline': ('test/discipline.cpp','network/discipline.hpp'),
        'permit': ('test/permit.cpp','network/permit.hpp','network/message.hpp','network/route.hpp','m0/intention.c'),
        'biss': ('test/biss.cpp','m4/biss.h'),
        'tracker': ('test/tracker.cpp','m4/tracker.h'),
        'curvature': ('test/curvature.cpp','m4/curvature.h','m4/angle_guard.h'),
        'angle_guard': ('test/angle_guard.cpp','m4/angle_guard.h'),
        'flux': ('test/flux.cpp','plant/flux.hpp','plant/charge.hpp'),
        'inline': ('test/inline.cpp','plant/inline.hpp'),
        'banks': ('test/banks.cpp','m4/bank.h'),
        'packed': ('test/packed.cpp','m0/packed.c'),
        'effort': ('test/effort.cpp','plant/effort.hpp','plant/link.hpp','plant/loadcell.hpp',
                   'plant/servo.hpp','plant/torque_guard.hpp'),
        'pairing': ('test/pairing.cpp','m4/pairing.h','m4/edges.h'),
        'edges': ('test/edges.cpp','m4/step.c','m4/edges.h'),
        'transfer': ('test/transfer.cpp','plant/transfer.hpp','plant/servo.hpp'),
        'servo': ('test/servo.cpp','plant/servo.hpp','plant/link.hpp'),
        'loadcell': ('test/loadcell.cpp','plant/loadcell.hpp'),
        'hall': ('test/hall.cpp','plant/hall.hpp'),
        'supply': ('test/supply.cpp','plant/supply.hpp'),
        'bridge': ('test/bridge.cpp','plant/bridge.hpp','plant/sites.hpp',*PERMIT),
        'charge': ('test/charge.cpp','plant/motor.hpp','plant/charge.hpp'),
        'motor': ('test/motor.cpp','plant/motor.hpp','plant/charge.hpp'),
        'permission': ('test/permission.cpp',*PERMIT,'circuit.py','evidence/permission.json')}


def compile_native(name,source,files,extra=()):
    inputs={str(p.relative_to(ROOT)):digest(p) for p in [source,*files]}
    version=sp.check_output(['g++','--version'],text=True).splitlines()[0]
    info=dict(sources=inputs,version=version,options=[*CXX,*extra])
    key=data_hash(canonical(info).encode())[:18]
    dest=WORK/'native'/f'{name}-{key}'
    dest.mkdir(parents=True,exist_ok=True)
    binary=dest/name
    receipt=dest/'receipt'
    if not (binary.is_file() and receipt.is_file() and receipt.read_text()==digest(binary)):
        sp.run(['nice','-n','12',*CXX,*extra,'-o',str(binary),str(source)],check=True,cwd=dest)
        need(all(digest(ROOT/p)==v for p,v in inputs.items()),'Inputs changed during build')
        receipt.write_text(digest(binary))
    return binary,info


def verify(name,record=False):
    circuit.verify()
    if name=='bridge':
        analog.verify()
    source,*files=[HERE/p for p in SUITES[name]]
    binary,info=compile_native(name,source,files)
    observed=json.loads(sp.check_output(['nice','-n','12',str(binary)],cwd=binary.parent,timeout=60))
    evidence=EVIDENCE/(name+'-test.json')
    result=canonical(dict(**info,result=observed))
    if record:
        evidence.write_text(result)
    else:
        need(evidence.read_text()==result,f'Review {name} findings or inputs')
    print(name,observed)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('test',choices=SUITES)
    parser.add_argument('--record',action='store_true')
    opts=parser.parse_args()
    verify(opts.test,opts.record)
