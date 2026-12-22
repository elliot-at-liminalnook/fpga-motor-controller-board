"""Test impulse damping, agreement, time step, delay and payload independently."""
import argparse
from . import compliance as c

INPUTS=[*c.INPUTS,c.__file__,__file__,'docs/rev-e/PAD-TEST.md',c.EVIDENCE/'compliance.json']
PADS=(c.PADS[0],c.PADS[1],c.PADS[3])


def cases():
    for i,wall in enumerate((25000,100000)):
        for drag in (0,5,12,18,30):
            for k,mm in PADS:
                yield 'slow',24,wall,k,mm,7300+i,drag,'challenge'+str(i),'base'
    for label in ('late','slack','weak','loaded','refine','missing'):
        for k,mm in PADS:
            yield 'slow',24,25000,k,mm,7300,18,'challenge0',label


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    cli.add_argument('--workers',type=int,default=1)
    c.model('pad',cases(),INPUTS,**vars(cli.parse_args()))
