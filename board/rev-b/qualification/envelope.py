"""Compare maker envelopes on the actual board, including both thermal interfaces.

Lengths in mm. Right on the board is +x, down is +y, component height is +z.
Body extremes include leads. A cylinder describes a screw, a wire or a tail.
The independent CAD tool receives only physical dimensions and coordinates.
"""
from dataclasses import asdict,dataclass
from itertools import combinations
import json
import math
from inventory import BOARD,OUT,digest,table,write

W,H=294.,242.
THICK=1.60
PAD=1.
MODULE=(22.9,17.8,3.1)
STRIPS=((64.,32.,282.,64.),(64.,178.,282.,210.))
FILES=('board','reconciliation','devices','ti','chip-sources','module-check')
FILLER=0.10
YAW=1.


@dataclass(frozen=True)
class Body:
    id:str
    kind:str
    x:float
    y:float
    z:float
    w:float
    h:float
    dz:float
    cylinder:bool=False
    mpn:str=''
    note:str=''
    optional:bool=False
    tol:float=.0

    def __post_init__(self):
        if min(self.w,self.h,self.dz)<=0. or (self.cylinder and self.w!=self.h):
            raise ValueError(f'Degenerate body {self.id}')
        if not all(math.isfinite(v) for v in (self.x,self.y,self.z,self.w,self.h,self.dz,self.tol)):
            raise ValueError('Nonfinite dimensions')
        if self.kind=='component' and not self.mpn:
            raise ValueError('Missing order code')


def place(f,xyz,delta,note):
    """Rotate the center offset independently of the PCB's global pad list."""
    w,h,z=xyz
    dx,dy=delta
    a=f['deg']
    if f['side']!='top' or not a%90.==0.:
        raise ValueError(f"Orientation requires review {f['ref']}")
    c,s=round(math.cos(math.radians(a))),round(math.sin(math.radians(a)))
    x=f['x']+dx*c+dy*s
    y=f['y']-dx*s+dy*c
    if s:
        w,h=h,w
    # Rotation through one degree about the placement datum can displace
    # a corner by at most the chord below. Translation is a radial budget.
    r=math.hypot(w/2,h/2)+math.hypot(dx,dy)
    margin=FILLER+2*r*math.sin(math.radians(YAW)/2)
    return Body(f['ref'],'component',x,y,0.,w,h,z,False,f['mpn'],note,f['dnp'],margin)


def dimensions(devices,ti,chips):
    yield from ((k,(d['envelope_mm'],d['center_offset_mm'],d['envelope_scope']))
                for k,d in devices['devices'].items())
    for k,v in ti['devices'].items():
        d=v['dimensions']
        extent=max(d['lead_span_x_mm'][1],d['body_x_mm'][1])
        yield k,((extent,d['body_y_mm'][1],d['max_height_mm']),(0.,0.),
                 v['package']+' envelope including leads. Check flash and board stand-off.')
    for k,v in chips.items():
        yield k,(tuple(v['dims_mm'][dim][1] for dim in 'LWT'),(0.,0.),
                 'Order drawing upper L, W and T. Excludes fillets.')


def panel_result(board):
    """Würth 7499010121A drawing p1. +X mouth faces a flat panel.

    10.8 from locating pins, 2.03 setback to the panel interior face.
    Try combined adverse lip ±0.25, panel offset ±0.10, drill placement
    ±0.10 and routing ±0.10. Lateral panel alignment is a separate issue.
    """
    jack=board['J2401']
    loc=[p for p in jack['pads'] if p['pin']=='']
    if jack['mpn']!='7499010121A' or jack['deg'] or len(loc)!=2 or loc[0]['x']!=loc[1]['x']:
        raise ValueError('Review jack orientation')
    nose=loc[0]['x']+10.8
    inner=nose-2.03
    return dict(face_x_mm=round(nose,6),overhang_mm=round(nose-W,6),panel_x_mm=round(inner,6),
                panel_gap_mm=round(inner-W,6),adverse_gap_mm=round(inner-W-.55,6),
                side_at_max_body_mm=round((16.60-.10-16.35)*.5,6),
                top_at_max_body_mm=round(14.05-.10-13.8,6))


def actual(folder):
    board,inv,dev,tex,chips,module=[json.loads((folder/(key+'.json')).read_text()) for key in FILES]
    sha=digest(BOARD)
    if any(d['board_sha256']!=sha for d in (inv,dev,tex,module)) or any((
            inv['mismatches'],dev['violations'],dev['wrong'],any(tex['failures'].values()))):
        raise ValueError('Stale or contested physical inputs')
    raw=list(dimensions(dev,tex,chips))
    dims=dict(raw)
    if len(dims)!=len(raw) or len(dims)!=inv['counts']['component_codes']:
        raise ValueError('Duplicate or absent manufacturer dimensions')
    models=[]
    holes=[]
    features=[]
    for name,t in sorted(board.items()):
        code=t['mpn']
        x,y=t['x'],t['y']
        if code in dims:
            models.append(place(t,*dims[code]))
        elif code=='WIRE_6MM2':
            models.append(Body(name,'wire',x,y,0.,7.,7.,24.,True,code,
                         'Straight 7 mm jacket, no bend or strain relief.',tol=.25))
        elif code=='TEST_PAD':
            features.append(name)
        elif not t['board_only'] or not name.startswith('H'):
            raise ValueError('Unknown part '+name)
        else:
            pad,=t['pads']
            d=pad['drill'][0]
            if pad['drill']!=[d,d] or d not in (3.2,1.7):
                raise ValueError('Review hardware '+name)
            small=d==1.7
            size=3.2 if small else 6.4
            models.append(Body(name,'module post' if small else 'mount',x,y,0.,
                   size,size,1.5 if small else 4.,True,
                   note='Unselected fastener. Check actual head and assembly tool.',tol=.1))
            models.append(Body(name+'-rear','spacer',x,y,-THICK-9.,size,size,9.,True,tol=.1))
        for j,p in enumerate(t['pads']):
            if max(p['drill'])==0.:
                continue
            if p['drill'][0]!=p['drill'][1]:
                raise ValueError('Slotted hole needs explicit model')
            holes.append(dict(ref=name,pin=p['pin'],x=p['x'],y=p['y'],d=p['drill'][0]))
            if t['board_only']:
                continue
            cable=code=='WIRE_6MM2'
            if not cable and code!='7499010121A':
                raise ValueError('Additional through component '+name)
            size=7. if cable else max(p['xywh'][2:4])
            depth=3. if cable else 2.5
            models.append(Body(f'{name}-rear{j}','rear lead',p['x'],p['y'],-THICK-depth,
                               size,size,depth,True,note='Assumed tail and fillet allowance',tol=.2))
    if len([v for v in models if v.kind=='component'])!=inv['counts']['orderable']:
        raise ValueError('Missing component models')
    if len(features)!=12 or sum(b.kind=='wire' for b in models)!=14:
        raise ValueError('Missing board features')
    # Nominal Sipeed 52300 drawing. The plug and under-board components
    # project 1.1 mm below the underside at 1.5 mm stack height. The two
    # sockets and four mounting holes are separately checked interfaces.
    j1,j2=board['J2502'],board['J2501']
    x,y=(j1['x']+j2['x'])/2,(j1['y']+j2['y'])/2
    module=Body('SOM','module',x,y,.4,*MODULE,note='Includes bottom components and mated overlap',tol=.20)
    models.append(module)
    for label,(x1,y1,x2,y2) in zip(('A','B'),STRIPS,strict=True):
        center=((x1+x2)/2,(y1+y2)/2)
        width,height=x2-x1,y2-y1
        # A 5.31 mm aluminium bar on each strip represents about 200 g
        # in total at 2.70 g/cm³ before holes, fins or mounts.
        models.append(Body('Pad'+label,'interface',*center,-THICK-PAD,width,height,PAD,tol=.5))
        models.append(Body('Bar'+label,'cooler',*center,-THICK-PAD-5.31,width,height,5.31,tol=.5))
    if len(set(b.id for b in models))!=len(models):
        raise ValueError('Repeated body ID')
    return dict(board_sha256=sha,source_hashes={k:digest(folder/(k+'.json')) for k in FILES},
                size_mm=[W,H,THICK],features=features,models=[asdict(b) for b in models],holes=holes)


def gap(a,b):
    """Positive Euclidean surface separation. Return zero for intersection."""
    dx=abs(a.x-b.x)
    dy=abs(a.y-b.y)
    height=max(0.,a.z-b.z-b.dz,b.z-a.z-a.dz)
    if a.cylinder and b.cylinder:
        planar=max(0.,math.hypot(dx,dy)-(a.w+b.w)*.5)
    elif a.cylinder or b.cylinder:
        p,q=(a,b) if a.cylinder else (b,a)
        planar=max(0.,math.hypot(max(0.,dx-q.w*.5),max(0.,dy-q.h*.5))-p.w*.5)
    else:
        planar=math.hypot(max(0.,dx-(a.w+b.w)*.5),max(0.,dy-(a.h+b.h)*.5))
    return math.hypot(planar,height)


def mating(a,b):
    """Only these named interfaces are allowed to occupy a common envelope."""
    if b.kind=='module':
        a,b=b,a
    if a.kind=='module':
        return b.id in ('J2501','J2502') or b.kind=='module post'
    return {a.kind,b.kind}=={'interface','cooler'} and a.id[-1]==b.id[-1]


def proximity(models):
    """Account for every pair. Separate top-side and rear comparisons."""
    closest={}
    pairs=set()
    near=[]
    total=cross=contact=0
    for a,b in combinations(models,2):
        total+=1
        if (a.z<0.)!=(b.z<0.):
            cross+=1
            continue
        if mating(a,b):
            contact+=1
            continue
        d=gap(a,b)
        safe=d-a.tol-b.tol
        pair=tuple(sorted((a.id,b.id)))
        for left,right in ((a,b),(b,a)):
            key=(d,right.id)
            if key<closest.get(left.id,(math.inf,'')):
                closest[left.id]=key
        if d<=1. or safe<.25 or (a.kind in ('interface','cooler') or b.kind in ('interface','cooler')):
            pairs.add(pair)
            near.append(dict(left=pair[0],right=pair[1],distance_mm=round(d,6),
                             with_shift_mm=round(safe,6),default=not (a.optional or b.optional)))
    if set(closest)!={a.id for a in models}:
        raise ValueError('Missing nearest-neighbor coverage')
    pairs.update(tuple(sorted((k,n))) for k,(_,n) in closest.items())
    index={v.id:v for v in models}
    check=[dict(left=x,right=y,mm=round(gap(index[x],index[y]),8)) for x,y in sorted(pairs)]
    envelope=[]
    for item in models:
        d,n=closest[item.id]
        sides=[item.x-item.w/2,item.y-item.h/2,H-item.y-item.h/2]
        e=W-item.x-item.w/2
        if item.id!='J2401':
            sides.append(e)
        envelope.append(dict(**asdict(item),neighbor=n,nearest_gap_mm=round(d,6),
                             edge_mm=round(min(sides),6),east_mm=round(e,6)))
    return dict(all_pairs=total,opposite_sides=cross,intended_contacts=contact,checks=check,
                nearby=sorted(near,key=lambda x:x['distance_mm']),positions=envelope)


def run(folder):
    geometry=actual(folder)
    bodies=[Body(**x) for x in geometry['models']]
    audit=proximity(bodies)
    fitted=proximity([b for b in bodies if not b.optional])
    contacts={tuple(sorted((v['left'],v['right']))) for v in audit['checks']}
    for r in fitted['checks']:
        if (r['left'],r['right']) not in contacts:
            audit['checks'].append(r)
    geometry['pairs']=[[r['left'],r['right']] for r in audit['checks']]
    audit['board_sha256']=geometry['board_sha256']
    audit['jack']=panel_result(json.loads((folder/'board.json').read_text()))
    print('Jack',audit['jack'])
    audit['fitted_pairs']=fitted['all_pairs']
    table(folder/'body-clearance.csv',audit['positions'])
    table(folder/'neighbors.csv',audit['nearby'])
    write(folder/'model-input.json',geometry)
    write(folder/'model-gaps.json',audit)
    print('Bodies',len(bodies),'pins and holes',len(geometry['holes']),
          'comparisons',audit['all_pairs'],'independent subset',len(audit['checks']))
    print('Smallest gaps',audit['nearby'][:3])
    print('Smallest shifted',min(audit['nearby'],key=lambda x:x['with_shift_mm']))
    edge=min(audit['positions'],key=lambda x:x['edge_mm'])
    print('Smallest edge setback',edge['id'],edge['edge_mm'])
    if any(r['with_shift_mm']<=0. for r in audit['nearby']) or edge['edge_mm']<0.:
        raise ValueError('Overlap or tolerance concern')
    if audit['jack']['adverse_gap_mm']<=0.:
        raise ValueError('Panel passes through board or touches despite tight registration')
    return audit


if __name__=='__main__':
    run(OUT/'live')
