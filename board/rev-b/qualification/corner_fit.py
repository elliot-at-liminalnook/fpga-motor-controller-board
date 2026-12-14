"""Geometric sensitivity of U2401's four corner contacts.

Use an outward diagonal offset towards each corner in separate experiments.
The full rectangular contact is an upper bound on direct intersection for
any radius cut out of its outer corner. Round the copper per the actual pad.
"""
from functools import lru_cache
import itertools
import json
import math
from inventory import BOARD,OUT,digest,write,table
from ti import checked_file
import shapely as sh
from shapely import affinity


@lru_cache(None)
def land(radius,grow,shrink,resolution):
    # Mirror all four corner shapes into the +X,+Y quadrant.
    # The optional extra length extends the outside edges only.
    return sh.box(1.2+radius,1.2+radius,1.45+grow-radius,1.45+grow-radius).buffer(
             radius-shrink,quad_segs=resolution)


def shape(side,depth,interpretation,fillet,resolution):
    # 4221088/B, 24X 0.25 +0.05/-0.10. The 0.05 setback in each
    # direction is typical. Compare two readings of the dimension.
    hi=side*.5-.05
    lo=(side*.5 if interpretation=='edge' else hi)-depth
    if interpretation not in ('edge','metal') or hi<=lo or not 0.<=fillet<=1.:
        raise ValueError('Wrong outline parameters')
    r=(hi-lo)*fillet
    if not r:
        return sh.box(lo,lo,hi,hi)
    arc=sh.Point(hi-r,hi-r).buffer(r,quad_segs=resolution)
    corner=sh.box(hi-r,hi-r,hi,hi)
    return sh.box(lo,lo,hi,hi).difference(corner.difference(arc))


def evaluate(side,depth,reading,fillet,offset,yaw,etch,grow=0.,steps=48):
    pad=land(.05,grow,etch,steps)
    lead=shape(side,depth,reading,fillet,steps)
    d=offset/math.sqrt(2.)
    shifted=affinity.translate(affinity.rotate(lead,yaw,origin=(0.,0.)),d,d)
    copper=pad.intersection(shifted)
    return dict(body_mm=side,depth_mm=depth,reading=reading,fillet_fraction=fillet,
                diagonal_mm=offset,yaw_deg=yaw,etch_mm=etch,added_outer_mm=grow,
                area_mm2=copper.area,contact_fraction=copper.area/lead.area,
                gap_mm=pad.distance(shifted))


def run(folder):
    def read(name):
        return json.loads((folder/(name+'.json')).read_text())
    comp=read('board')['U2401']
    data=read('ti')
    sha=digest(BOARD)
    assert digest(folder/'board.json')==read('terminal-fit')['inputs']['board']
    assert sha==data['board_sha256']==read('terminal-fit')['sha256']
    assert comp['mpn']=='DP83825IRMQR'
    src=data['devices'][comp['mpn']]
    assert src['package']=='RMQ0024A'
    checked_file(src['source'])
    results=[]
    # Validate symmetry before reducing to one corner. Placement directions
    # rotate with the corner, so these are four alternative displacements.
    for k,(sx,sy) in zip((6,12,18,24),[(-1,1),(1,1),(1,-1),(-1,-1)],strict=True):
        pad,=[p for p in comp['pads'] if p['pin']==str(k)]
        if (pad['xywh']!=[sx*1.325,sy*1.325,.25,.25] or pad['corner_mm']!=.05 or
                pad['shape']!='ROUNDRECT' or pad['paste_margin_mm']!=[0.,0.]):
            raise ValueError('Re-measure the corner pad')
        results.append(dict(pin=k,role=src['roles'][k-1],net=pad['net'],
                  mask_expansion_mm=pad['mask_margin_mm'],center=pad['xywh'][:2]))
    raw=[]
    for (side,depth),reading,r,shift,yaw,etch,grow in itertools.product(
            ((3.,.25),(3.1,.15),(3.1,.25),(2.9,.15)),('edge','metal'),(0.,.5),
            (0.,.025,.05,.10),(0.,.5,1.),(0.,.01,.02),(0.,.05,.10)):
        raw.append(evaluate(side,depth,reading,r,shift,yaw,etch,grow))
    def center(**kwargs):
        return evaluate(3.1,.15,'edge',0.,**kwargs)
    control=center(offset=0.,yaw=0.,etch=0.,steps=128)
    # At this combined corner of the model, the inner point of the contact
    # coincides with the center of the outer quarter circle. This gives
    # an independent area check and a 50 µm tangency displacement.
    quarter=math.pi*.05**2/4.
    if abs(control['area_mm2']-quarter)>1.e-7:
        raise ValueError('Corner area control failed')
    check=center(offset=.05,yaw=0.,etch=.01,steps=128)
    if check['area_mm2']>1.e-12 or abs(check['gap_mm']-.01)>1.e-8:
        raise ValueError('Expected adverse corner witness')
    samples=[t for t in raw if t['body_mm']==3.1 and t['depth_mm']==.15 and t['fillet_fraction']==0.
             and t['reading']=='edge']
    coarse=max(abs(t['area_mm2']-center(offset=t['diagonal_mm'],yaw=t['yaw_deg'],
               etch=t['etch_mm'],grow=t['added_outer_mm'],steps=128)['area_mm2']) for t in samples)
    if coarse>1.e-6:
        raise ValueError('Increase arc resolution')
    summary=[]
    for reading,grow in itertools.product(('edge','metal'),(0.,.05,.1)):
        trials=[r for r in raw if r['reading']==reading and r['added_outer_mm']==grow and
                r['fillet_fraction']==0.]
        worst=min(r['area_mm2'] for r in trials)
        zeros=sum(r['area_mm2']<1.e-12 for r in trials)
        print(reading,grow,len(trials),'trials, minimum mm²',round(worst,6),'zero patch',zeros)
        summary.append(dict(reading=reading,outward_mm=grow,trials=len(trials),
                            zero_area=zeros,minimum_mm2=worst))
    table(folder/'phy-corner.csv',raw)
    write(folder/'phy-corner.json',dict(sha256=sha,source=src['source'],contacts=results,
              modeled=len(raw),control=control,adverse=check,max_step_mm2=coarse,trial=summary))
    print('Contact roles',results,'arc change',coarse)


if __name__=='__main__':
    run(OUT/'live')
