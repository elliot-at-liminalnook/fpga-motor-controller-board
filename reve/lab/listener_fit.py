"""Place the passive listener with the running journal and the original monitors."""
import argparse
from unittest.mock import patch
from . import compact
from .compact import full,f,receipt,compare,csv_text,EVIDENCE

EXTRA=['travel.sv','listener.sv']
SOURCES=[*full.SOURCES,'reduced.sv',*EXTRA]
INPUTS=[*compact.INPUTS,compact.__file__,__file__,*(f.RTL/k for k in EXTRA),
        'docs/rev-e/RAW-TEST.md','reve/reference/position.tsv']


def run(record=False):
    with patch.object(full,'TOP','e_listener'):
        rows,details=full.fit('listener',SOURCES)
    path=EVIDENCE/'listener-fit.csv'
    compare(path,csv_text(rows),record)
    receipt('listener_fit',INPUTS,details,record,[path])


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--record',action='store_true')
    run(**vars(p.parse_args()))
