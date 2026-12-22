"""Prove recorder metadata persistence and command gating in the RTL."""
import argparse
from . import scope_fit as fit
from .monitor_proof import f,FORM,Check,change
from .records import EVIDENCE,compare,csv_text,receipt

PROP=FORM/'capture.svh'
INPUTS=[*fit.INPUTS,PROP,fit.__file__,__file__,'reve/lab/monitor_proof.py']


def cases():
    subject=f.plant(['capture.sv'])
    marker=subject.rindex('endmodule')
    body=subject[:marker]+PROP.read_text()+'\n'+subject[marker:]
    yield Check('journal',body,'e_capture','prove',6,engine='smtbmc z3')


def run(record=False):
    jobs=list(cases())
    rows,info=f.proof(jobs,'journal')
    path=EVIDENCE/'storage-proof.csv'
    compare(path,csv_text(rows),record)
    receipt('storage_proof',INPUTS,info,record,[path])


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
