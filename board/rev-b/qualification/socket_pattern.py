"""Hirose DF40C receptacle. Test actual F.Cu at the inner edge of every finger.

The catalog p8 hatching is explicit in ETAD-H1015-00 §1.2.1 p7. Do not
project a component-side contact rule through the laminate. The separate
two-connector warning applies even with no interference at any one finger.
"""
from pathlib import Path
import math
import sys
from zipfile import ZipFile

import shapely as sh
from inventory import BOARD,DESIGN,ROOT,OUT,digest,write,table,unpack
from part_evidence import need,read,sets
sys.path.insert(0,str(DESIGN/'fields'))
from metal import CACHE,Cache

PART='DF40C-60DS-0.4V(51)'
SITES={'J2501':(192.,114.015,'SOM.J2'),'J2502':(192.,127.985,'SOM.J1')}
REFERENCE='07c0175a0133f222ef252702c53f04b91e3035957ce0c7b39d540e4941c6207a'
GUIDE='https://www.hirose.com/en/product/p/CL0684-4004-6-51/documents?path=%2Fapi%2Fv1%2Fproducts%2FCL0684-4004-6-51%2Fdocuments%2Fitems%2Fa9ab3174-51e4-49b5-b833-0f870ed96c22%2Fcontent%3Flang%3DEN'
PAD_LIMIT=.025  # additional comparison only. Not a drawing tolerance.


def strips(board):
    sets(SITES,[r for r,v in board.items() if v['mpn']==PART],'Both module sockets')
    for ref,(x,y,role) in SITES.items():
        socket=board[ref]
        need((socket['x'],socket['y'],socket['deg'],socket['function'],socket['dnp'])==
                (x,y,0.,role,False),'Socket center, population or orientation '+ref)
        pins={int(p['pin']):p for p in socket['pads'] if p['pin']}
        need(len(socket['pads'])==120 and set(pins)==set(range(1,61)),'Socket pad count')
        for i,pad in sorted(pins.items()):
            # Hirose catalog p8, no tabs, P=.40, B=11.60, land row 2.38 to
            # 3.78 across the body. Odd pins above the center on our PCB.
            u=x-5.8+.4*((i-1)//2)
            sign=-1 if i%2 else 1
            v=y+sign*1.54
            need(max(abs(u-pad['x']),abs(v-pad['y']))<1.e-6 and
                 pad['shape']=='RECT' and pad['xywh'][2:]==[.20,.70] and
                 pad['layers']==['F.Cu','F.Mask'] and pad['mask_margin_mm']==.025,
                 'Socket land '+ref+' '+str(i))
            near,far=sorted((y+sign*.750,y+sign*1.190))
            yield ref,i,pad['net'],sh.box(u-.100,near,u+.100,far)


def copper(cache):
    """Read the whole F.Cu union per net with holes removed, including pours."""
    with ZipFile(cache.path) as archive:
        for name,item in cache.nets.items():
            geom=sh.from_wkb(archive.read(str(item['id'])+'/0.wkb'))
            if not geom.is_empty:
                yield name,geom


def inspection(rectangles,metals):
    nets,polygons=zip(*metals)
    tree=sh.STRtree(polygons)
    for ref,pin,net,zone in rectangles:
        # Include touch in the hold. Use the actual net, never exemptions
        # for ground or unconnected pads. No judgment about same-net solder.
        hits=[]
        for k in tree.query(zone,predicate='dwithin',distance=1.):
            if nets[k]!=net:
                hits.append((polygons[k].distance(zone),nets[k],polygons[k].intersection(zone).area))
        need(bool(hits),'Missing different-net geometry within a millimeter')
        hits.sort()
        bad=[v for v in hits if v[0]<=1.e-8]
        yield dict(ref=ref,pin=pin,net=net,x0_mm=round(zone.bounds[0],6),y0_mm=round(zone.bounds[1],6),
              x1_mm=round(zone.bounds[2],6),y1_mm=round(zone.bounds[3],6),
              nearest_foreign=hits[0][1],clearance_mm=hits[0][0],conflict=bool(bad),
              foreign_nets=' '.join(str(v[1]) for v in bad),intersection_mm2=sum(v[2] for v in bad),
              near_edge=hits[0][0]<PAD_LIMIT)


def run(folder,*,observe=False):
    cache=Cache()
    doc=ROOT/'docs/datasheets/hirose_df40.pdf'
    need(digest(doc)==REFERENCE,'Check original DF40 catalog')
    board=unpack(BOARD)
    results=list(inspection(strips(board),copper(cache)))
    bad=[v for v in results if v['conflict']]
    close=[v for v in results if v['near_edge']]
    need(len(results)==120 and cache.header['sha256']==digest(BOARD),'Socket coverage or version')
    dest=folder/'socket-pattern.csv'
    folder.mkdir(exist_ok=True,parents=True)
    table(dest,results)
    write(folder/'socket-pattern.json',dict(board_sha256=digest(BOARD),source=REFERENCE,
        source_page='Hirose DF40 catalog January 2025 p8, DF40C, height 1.5 mm',
        guideline=dict(url=GUIDE,sha256=None,why='Observed online. Download returned 403.',
            revision='ETAD-H1015-00 rev 1, 2021-07-13',pages='5–9',two_rigid_pairs='discrepancy'),
        metal=digest(CACHE),checked=len(results),conflicts=len(bad),within_25um=len(close),
        minimum_mm=min(t['clearance_mm'] for t in results),files={dest.name:digest(dest)},
        inputs={p.name:digest(p) for p in (Path(__file__),Path(__file__).with_name('inventory.py'),
                DESIGN/'fields/metal.py')}))
    print('Inner strips',len(results),'foreign copper',len(bad),'within 25 µm',len(close),
          'minimum separation µm',1000.*min(t['clearance_mm'] for t in results))
    for p in close:
        print(p['ref'],p['pin'],p['net'],p['nearest_foreign'],round(p['intersection_mm2'],7))
    if not observe:
        need(not bad,'Move foreign F.Cu away from the DF40 inner fingers')
    return results


if __name__=='__main__':
    run(OUT/'live')
