"""Test whether distributing SW copper below the shunt reduces the local heating."""
import argparse
import numpy as np
from exit_trial import card
from metal import FOLDER,table
from loads import links,loads
from windows import location
from sheets import Network
import shunt_entry


def test(shapes,hs,strict):
    rows=[]
    for shape in shapes:
        shunt_entry.SHAPE=shape
        r=card('fan',strict,'AU_SW')
        if not r:
            continue
        m,rev=r
        for h in hs:
            mat=Network(m,links(m.net),h).compile()
            for key,amps in loads(m.net).items():
                sol=mat.solve(amps)
                stats=sol.summary()
                via=np.abs(sol.barrel).max()
                best=location(sol)
                pin=max(abs(stats['pin_A'][p]) for p in links(m.net)['upper'])
                row=[shape,h,key,len(m.barrels),sol.drop,sol.watts,via,pin,*best[:5],rev]
                rows.append(row)
                print(*row[:4],np.round(row[4:8],4),'spot mW',round(best[3],3),flush=True)
    if strict and {'original','offset'}<=set(shapes):
        for h in hs:
            for key in ('upper','lower'):
                before,after=([x for x in rows if x[:3]==[kind,h,key]][0] for kind in ['original','offset'])
                assert before[3]==after[3]
                assert after[5]<.90*before[5] and after[6]<.80*before[6] and after[11]<.8*before[11]
                assert after[7]<=before[7]
    table(FOLDER/'shunt-entry.csv','Pattern Spacing_mm Case Vias mV W WorstVia_A WorstUpper_A Layer X_mm Y_mm Spot_mW Effective_Amm2 FixtureSHA256',rows)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('choices',nargs='*',default=['original','toe','flank','equal','offset'])
    p.add_argument('--h',nargs='+',type=float,default=[.14,.07])
    p.add_argument('--strict',action='store_true')
    a=p.parse_args()
    test(a.choices,a.h,a.strict)
