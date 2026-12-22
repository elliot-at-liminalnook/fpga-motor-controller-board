"""Test the same spans with a bound on compiler register lifetimes."""
import argparse
from pathlib import Path
import tempfile
from . import strip as s
from .strip import cc,thumb,receipt,check,OUT,EVIDENCE

SUBJECT='reve/lab/panel.c'
HEADERS=[*s.HEADERS,'reve/controller/panel.h']
INPUTS=[*s.INPUTS,s.__file__,HEADERS[-1],SUBJECT,__file__,EVIDENCE/'strip.json']


def run(record=False):
    data,rows=s.images()
    with tempfile.TemporaryDirectory(dir=OUT) as wd:
        path=Path(wd)/'span.dat'
        path.write_bytes(data)
        cost,info=thumb.execute(path,SUBJECT,HEADERS,cpu='m7',save='panel.asm')
    full=[dict(**r,**t)for r,t in zip(rows,cost,strict=True)]
    totals=[dict(**keys,calls=len(batch),**{k:max(t[k]for t in batch)for k in
                ('instructions','transfers','table','optimistic','busy')})
                for keys,batch in cc.group(full,['n'])]
    print(totals)
    files=cc.write('panel',[('work',full,True),('groups',totals,False)],record)
    receipt('panel',INPUTS,dict(compiler=info),record,files)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    run(**vars(ap.parse_args()))
