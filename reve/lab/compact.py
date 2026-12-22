"""Check the pin cost of a serialized alarm on the same storage design."""
import argparse
from unittest.mock import patch
from . import scope_fit as full
from .scope_fit import EVIDENCE, compare,csv_text,receipt,f

INPUTS=[*full.INPUTS,full.__file__,__file__,f.RTL/'reduced.sv',EVIDENCE/'scope_fit.json']


def run(record=False):
    with patch.object(full,'TOP','e_reduced'):
        rows,details=full.fit('reduced',[*full.SOURCES,'reduced.sv'])
    path=EVIDENCE/'reduced-fit.csv'
    compare(path,csv_text(rows),record)
    receipt('reduced_fit',INPUTS,details,record,[path])


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--record',action='store_true')
    run(**vars(p.parse_args()))
