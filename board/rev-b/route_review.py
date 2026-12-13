"""Evaluate and compare central routing candidates before full-board DRC."""
from collections import Counter,defaultdict
import json
import argparse
import math
from design import OUT,LEGS,table
from layout import TOP,BOT,MID


def dimensions(parts):
    d=defaultdict(Counter)
    for n,l,w,x,y,*v in parts:
        if l=='via':
            d[n][l]+=1
        else:
            z=math.dist((x,y),v)
            d[n][l]+=z
            d[n]['total']+=z
            d[n]['tracks']+=1
            d[n]['tiny']+=z<.05-1.e-6
    return d


def compare(file):
    d=dimensions(json.loads(file.read_text()))
    add=sum(d.values(),Counter())
    print(f"{file.name} {len(d)} nets, {add['via']} vias, {add['total']:.1f} mm "
          f"({add[TOP]:.1f} front {add[BOT]:.1f} back {add[MID]:.1f} mid). "
          f"{add['tracks']} segments, {add['tiny']} under 50 um.")
    print('Most vias',sorted([(v['via'],n) for n,v in d.items()],reverse=True)[:5])
    for n in [leg+'_'+s for leg in LEGS for s in ('MCLK','SD')]+['BOOT','ALLOW_A','BLOCK_B',
                'DRIVER_EN','SCAN_CLK','MON_CLK','MOD_3V3']:
        if n in d:
            z=d[n]
            print(n,f"{z['total']:.2f} mm ({z[MID]:.1f} mid), {z['via']} vias")
    table(OUT/(file.stem+'-dimensions.csv'),'Signal Length_mm Front_mm Back_mm In3_mm Vias Tracks Under50um',
          [[n,*[round(v[k],5) for k in ['total',TOP,BOT,MID,'via','tracks','tiny']]]
           for n,v in sorted(d.items())])


if __name__=='__main__':
    from pathlib import Path
    p=argparse.ArgumentParser()
    p.add_argument('paths',type=Path,nargs='+')
    for file in p.parse_args().paths:
        compare(file)
