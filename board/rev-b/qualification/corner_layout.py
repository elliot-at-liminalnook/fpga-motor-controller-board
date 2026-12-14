"""Compare disposable Ethernet corner land alternatives to current filled copper."""
import json
import math
import sys
from zipfile import ZipFile
import shapely as sh
from inventory import BOARD,OUT,DESIGN,digest,write,table
from stencil import outline,area_ratio

sys.path.insert(0,str(DESIGN/'fields'))
from metal import Cache


def measure(board,cache):
    phy=board['U2401']
    x,y=phy['x'],phy['y']
    area=(x-4.,y-4.,x+4.,y+4.)
    copper={}
    via=[]
    with ZipFile(cache.path) as z:
        for name,v in cache.nets.items():
            top=sh.from_wkb(z.read(f"{v['id']}/0.wkb"))
            g=sh.clip_by_rect(top,*area)
            if not g.is_empty:
                copper[name]=g
            for a,b,d,*_ in v['barrels']:
                if math.dist((x,y),(a,b))<5.:
                    via.append((sh.Point(a,b),d/2.,name))
    masks={}
    for ref,t in board.items():
        for i,p in enumerate(t['pads']):
            if 'F.Mask' in p['layers'] and math.dist((p['x'],p['y']),(x,y))<=6.:
                masks[ref+'.'+(p['pin'] or 'extra'+str(i))]=outline(p,t['deg'],p['mask_margin_mm'])
    for p in phy['pads']:
        if p['pin'] not in ('6','12','18','24'):
            continue
        for extra in (0.,.025,.05,.075,.10):
            shift=.5*extra
            side=.25+extra
            target=dict(p,xywh=[0.,0.,side,side],
                  x=p['x']+math.copysign(shift,p['x']-x),y=p['y']+math.copysign(shift,p['y']-y))
            land=outline(target,0)
            mask=outline(target,0,p['mask_margin_mm'])
            name=p['net']
            # metal.py requests an inside approximation with 1 µm chord
            # error. The 16-sided equivalent here misses up to 0.000199 mm².
            # Bound that residual rather than treating it as missing copper.
            if not extra and not copper[name].buffer(.001002).covers(land):
                raise ValueError('Copper missing under existing corner')
            cg,n=min((land.distance(shape),net) for net,shape in copper.items() if net!=name)
            mg,r=min((mask.distance(g),k) for k,g in masks.items() if k!='U2401.'+p['pin'])
            vg,v=min((mask.distance(pt)-rad,net) for pt,rad,net in via)
            volume=(side**2-(4.-math.pi)*.05**2)/(.25**2-(4.-math.pi)*.05**2)
            yield dict(pin=p['pin'],net=name,added_mm=extra,copper_gap_mm=cg,neighbor_net=n,
                     mask_web_mm=mg,neighbor_land=r,opening_to_hole_mm=vg,hole_net=v,
                     area_ratio_100um=area_ratio(side,side,.05,.1),paste_volume_change_pct=100.*(volume-1.),
                     copper_and_holes=cg>=.15-1.e-6 and vg>=.15-1.e-6,
                     source='as saved' if not extra else 'proposal without refill or trace retuning')


def run(folder):
    c=Cache()
    board=json.loads((folder/'board.json').read_text())
    report=json.loads((folder/'phy-corner.json').read_text())
    assert report['sha256']==digest(BOARD)==c.header['sha256']
    data=list(measure(board,c))
    assert len(data)==20
    table(folder/'phy-layout.csv',data)
    for k in sorted(set(r['added_mm'] for r in data)):
        g=[r for r in data if r['added_mm']==k]
        print(k,'min Cu/mask/via mm and paste change %',
            *[round(min(t[key] for t in g),5) for key in ['copper_gap_mm','mask_web_mm',
                 'opening_to_hole_mm','paste_volume_change_pct']],min(g,key=lambda t:t['copper_gap_mm'])['neighbor_net'])
    write(folder/'phy-layout.json',dict(sha256=report['sha256'],maps=digest(c.path),records=data))
    return data


if __name__=='__main__':
    run(OUT/'live')
