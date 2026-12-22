"""Shorten the carry chain in the absolute observer clock without changing the count."""
import argparse
from unittest.mock import patch
from . import renewal_fit as a
from .renewal_fit import f,p,cc,receipt,fit,digest,EVIDENCE

INPUTS=[*a.INPUTS,a.__file__,__file__,f.RTL/'split.sv']
SOURCES=[*a.SOURCES,'split.sv']


def inputs():
    start,keys=a.inputs()
    dest=p.OUT/'split'
    dest.mkdir(exist_ok=True)
    for k in SOURCES:
        data=(start/k if k!='split.sv' else f.RTL/k).read_text()
        if k=='monitor.sv':
            data=p.change(data,[('e_deadline absolute','e_split absolute')])
        (dest/k).write_text(data)
        keys[k]=digest(dest/k)
    return dest,keys


def run(record=False):
    dest,keys=inputs()
    with patch.object(f,'RTL',dest),patch.object(fit,'TOP','e_renewed'),patch.object(fit,'SAFETY',(
             *fit.SAFETY,'selected_n','shift_clock')):
        rows,data=fit.fit('split',SOURCES)
    paths=cc.write('split',[('fit',rows,False)],record)
    receipt('split_fit',INPUTS,dict(built=keys,routes=data),record,paths)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
