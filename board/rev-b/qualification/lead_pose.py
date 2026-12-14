"""Replay the 56 flagged narrow leads at individual rigid positions.

Layer shifts are coherent. Try both signs and both span extremes for a
possible witness, and report area and separation. A distinct tolerance
interpretation is kept as a sensitivity trial on the same geometry.
"""
from collections import Counter
from dataclasses import replace
import math

import numpy as np
import shapely as s
from shapely import affinity as move

from adjacent import pads
from adjacent_pose import land
from lead_position import (TRIALS,OUTLINES,BOARD,ROOT,HERE,LIVE,need,read,verify_sha,
                           rows,digest,table,write,ti_strip)
from part_evidence import sets

ADC='RTE0016C'
PHY='RMQ0024A'
TVS='DQA0010A'
ALT='DQA0010B'
TRIALS={**TRIALS,'local30':replace(TRIALS['local20'],radius=.030)}
MODES=('zero','constant','lower_frame','primary')


def metal(pkg,k,count,reach,n):
    """One modeled underside at minimum width, coordinates in package mm."""
    base=TVS if pkg==ALT else pkg
    strip=ti_strip(base,k,count)
    u=0 if strip.lead_axis=='y' else 1
    side=(strip.sign_x,strip.sign_y)[u]
    tangent=(strip.ends_y[0]-strip.h/2. if u==0 else strip.ends_x[0]-strip.w/2.)
    width=OUTLINES[base][5][0]
    depth=.265 if pkg==ALT else OUTLINES[base][6][0]
    start=reach-depth
    r=width*.5
    shape=s.box(start,-r,reach,r)
    if pkg!=PHY:
        shape=s.Point(start+r,0.).buffer(r,quad_segs=n).union(s.box(start+r,-r,reach,r))
    transform=[side,0.,0.,1.,0.,tangent] if u==0 else [0.,1.,side,0.,tangent,0.]
    return move.affine_transform(shape,transform),1-u


def choices(primary):
    # Lower frame retried as if it too were fixed to the body. That is
    # deliberately more restrictive on translation. This is a sensitivity
    # test and is not a contractual interpretation of the composite frame.
    return dict(zero=0.,constant=.050,lower_frame=primary-.025,primary=primary)


def shrink(p,k,edge,n):
    # Uniform etch loss. All trial edges below the KiCad corner radius.
    a=p[k]
    need(0.<=edge<a['corner_mm'],'Check eroded pad geometry')
    return land(a,-edge,n)


def offsets(t,drawn,axis):
    # Positive tangential movement along a row. Turn the terminal about
    # the body origin. Registration of the mask and stencil is referenced
    # to the copper, not to each other.
    for sign in (-1,1):
        x,y=(sign,0.) if axis==0 else (0.,sign)
        for yaw in ((-t.yaw,t.yaw) if t.yaw else (0.,)):
            a=math.radians(yaw)
            sn,cs=math.sin(a),math.cos(a)
            yield x,y,yaw,[cs,-sn,sn,cs,
                x*t.radius+(cs*x-sn*y)*drawn,y*t.radius+(sn*x+cs*y)*drawn]


def risk_sites(positions):
    for v in positions:
        if v['trial']=='study' and str(v['own_open'])=='True' and v['basis']=='primary width frame':
            yield v


def check(part,k,pkg,max_shift,n=64,*,trials=TRIALS,modes=MODES):
    copper,stencil=pads(part)
    p=copper[k]
    need(p['shape']==stencil[k]['shape']=='ROUNDRECT' and
         'F.Mask' in p['layers'] and p['mask_margin_mm']==.025,'Opening profile changed')
    lim=OUTLINES[TVS if pkg==ALT else pkg][0]
    shapes=[metal(pkg,k,len(copper),span/2.,n) for span in lim]
    axis=shapes[0][1]
    need(axis==shapes[1][1] and abs(shapes[0][0].centroid.coords[0][axis]-p['xywh'][axis])<1.e-6,'Lead axis')
    mask=land(p,p['mask_margin_mm'],n)
    film=land(stencil[k],0.,n)
    for name,t in trials.items():
        pad=shrink(copper,k,t.edge,n)
        areas={}
        for x,y,yaw,_ in offsets(t,0.,axis):
            window=move.translate(mask,-t.mask*x,-t.mask*y)
            paste=move.translate(film,-t.paste*x,-t.paste*y)
            exposed=window.intersection(pad)
            areas[x,y]=(window,exposed,paste,exposed.intersection(paste))
        records=[]
        batch=[]
        for mode in modes:
            value=choices(max_shift)[mode]
            for (g,_),span in zip(shapes,lim,strict=True):
                for x,y,yaw,m in offsets(t,value,axis):
                    placed=move.affine_transform(g,m)
                    records.append(dict(ref=part['ref'],mpn=part['mpn'],package=pkg,pin=k,net=p['net'],
                        trial=name,model=mode,lead_shift_mm=value,span_mm=span,
                        body_dx_mm=x*t.radius,body_dy_mm=y*t.radius,turn_deg=yaw,
                        row_axis='xy'[axis],sign=x+y,mask_mm=t.mask,paste_mm=t.paste,edge_mm=t.edge))
                    batch.append((placed,*areas[x,y]))
        matrix=np.asarray(batch,dtype=object)
        a,b=matrix[:,:1],matrix[:,1:]
        values=s.area(s.intersection(a,b))
        gaps=s.distance(a,b)
        for row,vs,ds in zip(records,values,gaps,strict=True):
            for key,v,d in zip(('window','exposed','print','common'),vs,ds,strict=True):
                row[key+'_mm2']=float(v)
                row[key+'_gap_mm']=float(d)
            yield row


def worst(points):
    groups={}
    for row in points:
        key=tuple(row[k] for k in ('ref','package','pin','trial','model'))
        groups.setdefault(key,[]).append(row)
    for key,group in sorted(groups.items()):
        need(len(group)==(4 if key[-2]=='center' else 8),'Missing displacement on '+str(key))
        pick=min(group,key=lambda r:(r['common_mm2'],-r['common_gap_mm']))
        note={**pick,'poses':len(group)}
        for kind in ('window','exposed','print','common'):
            note[kind+'_misses']=sum(r[kind+'_mm2']<=1.e-11 for r in group)
        yield note


def collect(board,positions,n):
    risks=list(risk_sites(positions))
    need(Counter(v['ref'] for v in risks)==dict(U1910=16,U2010=16,U2401=16,U2402=8),'Recheck position gate')
    for r in risks:
        m=board[r['ref']]
        k=int(r['pin'])
        pkg=r['package']
        need(m['mpn']==r['mpn'] and pkg in (ADC,PHY,TVS),'DQA or other order changed')
        for case in ((pkg,ALT) if pkg==TVS else (pkg,)):
            yield from check(m,k,case,float(r['at_min_width_mm']),n)


def run():
    rev=digest(BOARD)
    src=read(LIVE/'lead-positions.json')
    need(rev==src['board_sha256'],'Wrong board')
    for f,sha in src['files'].items():
        verify_sha(LIVE/f,sha)
    board=read(LIVE/'board.json')
    positions=rows(LIVE/'lead-positions.csv')
    first=list(collect(board,positions,24))
    second=list(collect(board,positions,80))
    delta=gap=0.
    for a,b in zip(first,second,strict=True):
        for k,v in a.items():
            if k.endswith('_mm2'):
                delta=max(delta,abs(v-b[k]))
            elif k.endswith('_gap_mm'):
                gap=max(gap,abs(v-b[k]))
            else:
                need(v==b[k],'Repeated pose mismatch')
    need(delta<=.00002 and gap<=.0001,'Refine contacts')
    selected=list(worst(second))
    need(len(second)==64*4*44 and len(selected)==64*4*6,'Missing position results')
    inputs=[LIVE/'lead-positions.json',LIVE/'lead-positions.csv',LIVE/'board.json',
       *[HERE/(k+'.py') for k in ('lead_position','lead_pose','adjacent_pose','adjacent','ti','alignment')]]
    files={}
    for name,seq in [('lead-poses',second),('lead-worst',selected)]:
        dest=LIVE/(name+'.csv')
        table(dest,seq)
        files[dest.name]=digest(dest)
    write(LIVE/'lead-poses.json',dict(board_sha256=rev,inputs={str(f.relative_to(ROOT)):digest(f) for f in inputs},
        files=files,grid_mm={k:vars(r) for k,r in TRIALS.items()},modes=MODES,rows=len(second),
        area_change_mm2=delta,gap_change_mm=gap,scope='Specific post-etch poses on four packages. No solder motion or yield inference.'))
    print(len(second),'poses, refinement changes in mm², mm',delta,gap)
    for name in TRIALS:
        for mode in MODES:
            group=[x for x in selected if x['trial']==name and x['model']==mode]
            missing=[sum(bool(q[k+'_misses']) for q in group) for k in ('window','exposed','print','common')]
            print(name,mode,len(group),missing)


if __name__=='__main__':
    run()
