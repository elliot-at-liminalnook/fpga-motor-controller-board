"""Swap real update rate and resolution, then isolate timing with an artificial hybrid."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from itertools import product
from unittest.mock import patch
from . import edge_guard as e
from .edge_guard import d,p,travel,orig,base,check

INPUTS=[*e.INPUTS,e.__file__,__file__,orig.EVIDENCE/'edge_guard.json',orig.EVIDENCE/'position-sources.json']
OLD=((11221,'MJ'),(11222,'M83'))
IDS=range(11300,11304)
READERS=('poll','light','fast14')


def run(workers=1,record=False):
    check(1<=workers<=4,'workers')
    binary,info=travel.library()
    fn=travel.connect(binary)
    lib,bench=d.sc.library()
    w,api=d.sc.wire.library()
    tool=d.sc.Instrument(lib,d.sc.wire.connect(w))
    pairs=[*OLD,*product(IDS,d.c.DUTY)]
    data=[]
    totals=[]
    for label in READERS:
        reader='poll' if label=='fast14' else label
        optical=p.SENSORS[reader]
        if label=='fast14':optical=optical[:-1]+(p.SENSORS['light'][-1],)
        def measure(pair):
            i,motor=pair
            trials=d.generate(tool,'confirmation',i,motor,True)
            return e.live(fn)(trials)
        with patch.object(d.c.s,'USERS',(reader,)*4),patch.dict(p.SENSORS,{reader:optical}), \
                ThreadPoolExecutor(max_workers=workers) as pool:
            subset=[]
            for group in pool.map(measure,pairs):
                for row in group:
                    check(row['reader']==reader,'bad replacement')
                    if row['rule'] in ('two','same'):
                        data.append(dict(comparison=label,test='old' if row['index'] not in IDS else 'fresh',**row))
                        if row['index'] in IDS:subset.append(row)
            for line in base.summary(subset):
                print(label,line,flush=True)
                totals.append(dict(comparison=label,**line))
    check(len(data)==3*34*43*2,'scope')
    files=orig.cc.write('disc_speed',[('trial',data,True),('options',totals,False)],record)
    orig.receipt('disc_speed',INPUTS,dict(library=info,plant=bench,reader=api,ids=list(IDS),
                 lot='confirmation',variants=list(READERS)),record,files)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    ap.add_argument('--workers',type=int,default=1)
    run(**vars(ap.parse_args()))
