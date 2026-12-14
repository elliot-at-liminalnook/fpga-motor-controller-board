"""Executed two-channel controller. C logic surrounds the frozen arithmetic."""
import argparse
import json
from . import build,circuit,pins
from .held import HERE,ROOT,HDL,EVIDENCE,canonical,need

RTL=(pins.TOP,HERE/'rtl/node.sv',HERE/'rtl/serial.sv',build.ACQ,
     HDL[0],HDL[1],HDL[5],HDL[6],HDL[7])
BOARD=(pins.HEADER,circuit.INC,HERE/'plant/permission.hpp',HERE/'plant/carrier.hpp',
       EVIDENCE/'article.json',pins.INFO,circuit.INFO,HDL[-1])


def target(bench,*,extra=(),flags=(),rtl=RTL):
    return build.Target('machine',rtl,HERE/bench,('-Wno-WIDTH',*flags),
                        (*BOARD,*[HERE/p for p in extra]))


def check_sources():
    build.test_article()
    pins.verify()
    circuit.verify()


def verify(record=False):
    check_sources()
    trial=target('test/node.cpp')
    exe=build.compile_top('node',trial)
    result=json.loads(build.run(exe,timeout=120))
    observed=canonical(dict(result=result,tools=build.versions(),flags=trial.flags,
                            inputs=build.inputs(trial)))
    evidence=EVIDENCE/'node.json'
    if record:
        evidence.write_text(observed)
    else:
        need(evidence.read_text()==observed,'Review the node test result')
    print('node',result)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true')
    verify(parser.parse_args().record)
