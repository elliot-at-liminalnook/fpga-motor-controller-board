"""Run the same input bank with five parts and with the fifth disconnected."""
from . import spectrum as s
from .replacement import argparse,BUILDERS,product,check,EVIDENCE,receipt
from . import replacement as repl

INPUTS=[*repl.INPUTS,repl.__file__,__file__,EVIDENCE/'replacement.json']
DEVICES=range(11520,11524)


def duty(job):
    i,j,k,v=job
    row,_=s.duty(i,j,'ZU'+str(k),'reserve',600000,v,'hot' if i%2 else 'low')
    return [row],[]


def run(record=False,workers=1):
    tool=s.library()
    s.connect()
    cases=list(product(DEVICES,range(6),(5,4),('low','aged')))
    check(set(DEVICES).isdisjoint(BUILDERS)and 1<=workers<=4,'held devices')
    rows,_=s.a.collect(cases,duty,workers)
    files=s.p.cc.write('fifth',[('duty',s.d.l.h.land.columns(rows),True)],record)
    receipt('fifth',INPUTS,dict(compiler=tool,n=len(rows)),record,files)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    cli.add_argument('--workers',type=int,default=1)
    run(**vars(cli.parse_args()))
