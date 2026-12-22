"""Generate the prior paced files in scratch. Only add a new command observer."""
import argparse
from unittest.mock import patch
from . import pacing as p
from .pacing import f,fit,cc,EVIDENCE,digest,receipt

NEW=['renewal.sv','renewed.sv']
SOURCES=[*p.SOURCES,*NEW]
INPUTS=[*p.INPUTS,p.__file__,*(f.RTL/k for k in NEW),__file__,'docs/rev-e/RENEWAL-TEST.md']


def inputs():
    dest,keys=p.build()
    for name in NEW:
        (dest/name).write_bytes((f.RTL/name).read_bytes())
        keys[name]=digest(dest/name)
    return dest,keys


def run(record=False):
    dest,keys=inputs()
    with patch.object(f,'RTL',dest),patch.object(fit,'TOP','e_renewed'),patch.object(fit,'SAFETY',(
             *fit.SAFETY,'selected_n','shift_clock')):
        rows,data=fit.fit('renewal',SOURCES)
    for row in rows:print(row['device'] if 'device'in row else row,flush=True)
    paths=cc.write('renewal',[('fit',rows,False)],record)
    receipt('renewal_fit',INPUTS,dict(built=keys,routes=data),record,paths)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    run(**vars(ap.parse_args()))
