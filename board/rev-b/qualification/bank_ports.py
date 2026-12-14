"""Extract transfer resistances between all link cans and the actual power contacts.

Both sheet matrices use the input-terminal pair as voltage datum. Positive
test current enters the named pad and leaves the datum. All other contacts
remain open. Use each sheet separately since the return may be on a
different motor phase. Does not extract inductance.
"""
import argparse
import json
from pathlib import Path
import sys

import numpy as np

from inventory import DESIGN,OUT,BOARD,digest,write
sys.path[:0]=[str(DESIGN/'fields'),str(DESIGN)]
from loads import links,model,ref
from metal import Cache,FOLDER,LEGS
from sheets import Network,Process
from guard_screen import actual

CAN='B40910A0107M100'
BRAKES=('D1','D2')
CAPS=tuple(x+'.'+k for x in LEGS for k in ('BK','BK2'))+('D1.CL','D2.CL','IN.CL1','IN.CL2')
SINKS=tuple(LEGS)+BRAKES
DRIVEN=CAPS+SINKS


def population(board,keys=CAPS):
    """Independent check from every physical footprint, including the input."""
    placed={r['function']:r for r in board.values() if not r['dnp'] and r['mpn']==CAN}
    if len(keys)!=len(set(keys)) or set(keys)!=set(placed):
        raise ValueError('Missing or extra bulk capacitor '+str(set(keys)^set(placed)))
    for name,r in placed.items():
        if ({p['pin']:p['net'] for p in r['pads'] if p['pin']}!={'1':'LINK','2':'GND'}
            or r['ref']!=model().parts[name].ref or r['value']!='100u 80V'):
            raise ValueError('Bulk capacitor net, polarity or size at '+name)


def terminals(rail):
    folder=OUT/'live'
    if json.loads((folder/'reconciliation.json').read_text())['board_sha256']!=digest(BOARD):
        raise ValueError('Stale footprint population')
    population(json.loads((folder/'board.json').read_text()))
    pins=links(rail)
    if rail not in ('LINK','GND'):
        raise ValueError(rail)
    for k in CAPS:
        part=model().parts[k]
        n=1 if rail=='LINK' else 2
        if (part.mpn,part.dnp,part.net(n))!=(CAN,False,rail):
            raise ValueError('Unexpected link capacitor at '+k)
        pins[k]=[ref(k,n)]
    if rail=='LINK':
        extra=[('A',1),('CLAMP',9)]
    else:
        extra=[('C',2),('REF',2),('CMP',4),('FILTER',2)]
    for k in BRAKES:
        for suffix,n in extra:
            tag=k+'.'+suffix
            assert model().parts[tag].net(n)==rail
            pins[tag]=[ref(tag,n)]
    assert list(pins)[0]=='branch' and len(DRIVEN)==24
    return pins


def verify(ports,R):
    n=len(ports)
    a=np.array(R)
    if a.shape!=(n,n) or not np.all(np.isfinite(a)) or len(set(ports))!=n:
        raise ValueError('Malformed contact matrix')
    if abs(a-a.T).max()>1.e-7 or np.linalg.eigvalsh(a).min()<=0:
        raise ValueError('Contact matrix is not passive and reciprocal')


def extract(cache,rail,h,folder):
    actual()
    contacts=terminals(rail)
    path=folder/f'bank-{rail}-{h:g}.json'
    net=Network(cache.read(rail),contacts,h,verbose=True)
    mat=net.compile()
    ports=list(contacts)[1:]
    matrix=[]
    max_error=0.
    for key in ports:
        res=mat.solve({key:1.,'branch':-1.})
        assert abs(res.port[key]*.001-res.watts)<1.e-10
        matrix.append([res.port[k] for k in ports])
        max_error=max(max_error,res.residual)
    R=np.array(matrix).T
    verify(ports,R)
    # Check predictions against a separate simultaneous solve. Sum the
    # injected phase currents into both resistor branches with no battery.
    carry={'AW':30.,'BU':30.,'D1':-20.,'D2':-35.,'D2.CL':-5.}
    if rail=='GND':
        carry={'AV':-30.,'BV':-30.,'D1':20.,'D2':35.,'D2.CL':5.}
    target=mat.solve(carry)
    current=np.array([carry.get(k,0.) for k in ports])
    delta=R@current
    err=max(abs(delta[i]-target.port[p]) for i,p in enumerate(ports))
    if err>1.e-6 or abs(.001*current@delta-target.watts)>1.e-7:
        raise ValueError('Superposition or energy mismatch')
    print(rail,h,len(ports),'contacts, max residual A',max_error,'composite check mV',err,flush=True)
    write(path,dict(rail=rail,board_sha256=cache.header['sha256'],geometry=digest(FOLDER/'metal.zip'),
               source=digest(__file__),h_mm=h,process=vars(Process()),pins=contacts,ports=ports,
               mOhm=R.tolist(),max_error_A=float(max_error),validation_mV=float(err)))


def load(folder,rail,h):
    data=json.loads((folder/f'bank-{rail}-{h:g}.json').read_text())
    ports=data['ports']
    if (data['rail']!=rail or data['board_sha256']!=digest(BOARD) or data['source']!=digest(__file__)
            or data['geometry']!=digest(FOLDER/'metal.zip') or data['h_mm']!=h
            or data['pins']!=terminals(rail) or data['process']!=vars(Process())
            or ports!=list(terminals(rail))[1:]):
        raise ValueError('Wrong bank contacts or stale geometry')
    R=np.array(data['mOhm'])
    verify(ports,R)
    return ports,R*.001


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--h',type=float,default=.07)
    parser.add_argument('--rail',choices=['GND','LINK'],required=True)
    args=parser.parse_args()
    extract(Cache(),args.rail,args.h,OUT/'live')
