"""Compare two positive bus geometries at identical mesh and current."""
import argparse
import csv
from pathlib import Path
import numpy as np

from metal import Cache,FOLDER,BOARD,table
from loads import links,loads
from sheets import Network,Process
from windows import location


def copper(db):
    # Nominal foil, no mask, tin, leads or paste. The barrel approximation
    # uses the same nominal outside diameter as the resistance estimate.
    with (db.path.parent/'copper.csv').open() as f:
        area=sum(sum(map(float,row[4:10])) for row in list(csv.reader(f))[1:])
    holes=[d for a in db.nets.values() for _,_,d,*_ in a['barrels']]
    tube=Process().annulus(np.array(holes)).sum()*1.6
    return len(holes),area,(area*.035+tube)*.00896


def run(db,h):
    n=Network(db.read('LINK'),links('LINK'),h)
    mat=n.compile()
    data={}
    for tag,load in loads('LINK').items():
        sol=mat.solve(load)
        info=sol.summary()
        window=location(sol)[:5] if tag in ('far60','return120','single60') else ['']*5
        i=np.argmax(abs(sol.barrel).max(axis=1)*(n.diam<1.))
        data[tag]=[sol.watts,sol.drop,abs(sol.barrel[i]).max(),*n.xy[i],*window]
    return data


def compare(a,b,steps,out):
    assert a.header['stack']==b.header['stack']
    # A 1 cm square of 35 µm copper weighs 0.03136 g at 8.96 g/cm³.
    assert abs(100*.035*.00896-.03136)<1.e-12
    rows=[]
    material=[]
    for d in (a,b):
        material.append([d.header['sha256'],*copper(d)])
        print('Nominal copper',*material[-1],flush=True)
    table(out/'mass.csv','Board Plated Foil_mm2 Copper_g',material)
    for h in steps:
        before=run(a,h)
        after=run(b,h)
        for tag in before:
            old,new=before[tag],after[tag]
            delta=100*(new[0]/old[0]-1)
            print(h,tag,'W via A, delta %',np.round([old[0],old[2],new[0],new[2],delta],4),flush=True)
            rows.append([h,tag,a.header['sha256'],*old,b.header['sha256'],*new,delta])
        # Verify only the claimed improvements against the stated design.
        # These relative checks are not current or loss ratings.
        for tag in ('far60','single60','return120'):
            assert after[tag][0]<before[tag][0]*.90,tag
        assert after['far60'][2]<before['far60'][2]*.85
        assert after['return120'][2]<before['return120'][2]*1.10
    columns='Board W Drop_mV Via_A X Y Layer Hot_X Hot_Y mW J_Amm2'
    table(out/'transfer.csv','Mesh Case '+' '.join(q+'_'+key for q in ('Old','New')
                                                   for key in columns.split())+' LossChange_pct',rows)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--original',type=Path,required=True,help='folder containing metal.zip and copper.csv')
    p.add_argument('--original-board',type=Path,required=True)
    p.add_argument('--current',type=Path,default=FOLDER)
    p.add_argument('--board',type=Path,default=BOARD)
    p.add_argument('--h',nargs='+',type=float,default=[.14,.07])
    a=p.parse_args()
    compare(Cache(a.original/'metal.zip',a.original_board),Cache(a.current/'metal.zip',a.board),
            a.h,a.current/'transfer')
