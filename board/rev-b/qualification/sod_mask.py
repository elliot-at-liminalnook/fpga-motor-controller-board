"""Read Nexperia Fig 2 and test alternative mask windows on the real board.

The drawing gives the land and stencil sizes. Its resist window is drawn
to scale without a size callout. Never treat it as a fabrication tolerance.
"""
import math
from pathlib import Path
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

import numpy as np
import shapely as sh

from inventory import BOARD,ROOT,DESIGN,digest,rows,table,write
from part_evidence import HERE,LIVE,read,need,sets,verify_sha
from mask_plot import outline
sys.path.insert(0,str(DESIGN/'fields'))
from metal import CACHE,Cache
MPN='BAT54H,115'
MARGINS=(.025,.050,.075,.100)


def figure(svg):
    # Poppler groups the two rectangular outlines, two interrupted mask
    # outlines and occupied area in one local coordinate frame.
    candidates=[]
    for path in ET.fromstring(svg).iter():
        if not path.tag.endswith('}path') or path.get('stroke-width') not in ('0.72','0.54'):
            continue
        words=path.attrib['d'].split()
        pts=np.array([float(c) for c in words if c[0] in '-.0123456789']).reshape(-1,2)
        a,b=pts.min(axis=0),pts.max(axis=0)
        size=b-a
        if size.min()<24. or size.max()>150.:
            continue
        kind='solid' if path.get('stroke-width')=='0.72' else 'dash'
        candidates.append((kind,path.get('transform'),size,(a+b)*.5))
    need(len(candidates)==7 and len({v[1] for v in candidates})==1,'Unexpected drawing transforms')
    squares=[v for v in candidates if abs(v[2][0]-v[2][1])<.1]
    box,=[v for v in candidates if v[2][0]>100. and v[0]=='dash']
    solids=sorted((v for v in squares if v[0]=='solid'),key=lambda v:float(v[2].mean()))
    dashed=[v for v in squares if v[0]=='dash']
    need(len(dashed)==2 and len(solids)==4,'Missing mask or copper outline')
    # Calibrate with the printed 2.80 mm pitch between the larger lands.
    pitch=abs(solids[2][3][0]-solids[3][3][0])
    scale=2.80/pitch
    out={'mm_per_unit':float(scale),'occupied_mm':[float(z*scale) for z in box[2]]}
    for label,items,goal in [('copper',solids[2:],1.20),('paste',solids[:2],1.10),('resist',dashed,1.40)]:
        spans=np.stack([x[2] for x in items])*scale
        centers=np.stack([x[3] for x in items])*scale
        need(np.max(abs(spans-goal))<.003 and
             np.max(np.abs(abs(centers-box[3]*scale)-[1.4,0.]))<.003,'Inconsistent '+label+' scale')
        out[label+'_mm']=float(spans.mean())
    need(np.max(np.abs(np.asarray(out['occupied_mm'])-[4.4,2.1]))<.003,'Occupied area')
    return out


def reference():
    spec=read(HERE/'maker-online.json')['bat-package']
    source=ROOT/spec['path']
    verify_sha(source,spec['sha256'])
    with tempfile.TemporaryDirectory() as tmp:
        target=Path(tmp)/'sod.svg'
        subprocess.run(['pdftocairo','-f','3','-l','3','-svg',str(source),str(target)],check=True)
        return source,figure(target.read_bytes())


def land(p):
    pads=[v for v in p['pads'] if v['pin']]
    mask=[v for v in p['pads'] if 'F.Mask' in v['layers']]
    paste=[v for v in p['pads'] if 'F.Paste' in v['layers']]
    need(p['mpn']==MPN and p['deg'] in (-90.,90.) and not p['dnp'] and mask==pads
         and len(pads)==len(paste)==2 and len(p['pads'])==4,'Unexpected diode land count or angle')
    for pin,sign in (('1',-1.),('2',1.)):
        a,=[v for v in pads if v['pin']==pin]
        b,=[v for v in paste if math.dist((a['x'],a['y']),(v['x'],v['y']))<1.e-6]
        need(a['shape']==b['shape']=='RECT' and b['paste_margin_mm']==[0.,0.] and
             a['xywh']==[1.4*sign,0.,1.2,1.2] and b['xywh']==[1.4*sign,0.,1.1,1.1] and
             'F.Cu' in a['layers'] and a['mask_margin_mm']==.025 and
             math.dist([a['x'],a['y']],[p['x'],p['y']-sign*1.4*p['deg']/90.])<1.e-6,
             'Check actual diode pin, angle or stencil')
    return pads


def edges(margin,shift=.05):
    # One axis at a time. At maximum offsets on opposite sides, the
    # stencil-to-mask displacement can be the sum of the two offsets.
    return dict(over_copper_mm=margin-shift,over_print_mm=margin+.05-2.*shift)


def wet(shape,mask,copper,paste,shift=.05):
    """Sensitivity to registration in each coordinate independently.

    Track exposure can wick solder even when all neighboring nets are
    clear. Count simultaneous print, copper and resist overlap. The grid
    is a finite set of registration trials, not a continuous material model.
    """
    from shapely.affinity import translate
    def copies(a):
        return np.array([translate(a,xoff=x,yoff=y) for x in (-shift,0.,shift) for y in (-shift,0.,shift)])
    extra=mask.difference(shape).intersection(copper).area
    on_land=sh.intersection(copies(mask),shape)
    centered=sh.intersection(copies(paste)[None,:],on_land[:,None])
    overlap=float(np.min(sh.area(centered)))
    return dict(extra_metal_mm2=extra,metal_growth_pct=100.*extra/shape.area,
                least_open_mm2=float(np.min(sh.area(on_land))),least_print_mm2=overlap,
                print_loss_pct=max(0.,100.*(1.-overlap/paste.area)))


def run():
    board=read(LIVE/'board.json')
    rev=digest(BOARD)
    need(read(LIVE/'reconciliation.json')['board_sha256']==rev,'Stale diode sites')
    source,drawing=reference()
    selected={r:p for r,p in board.items() if p['mpn']==MPN}
    need(len(selected)==12,'Check number of gate clamps')
    bodies={}
    for p in rows(LIVE/'body-clearance.csv'):
        if p['kind']=='component' and p['id'] not in selected:
            x,y,w,h=(float(p[s]) for s in ['x','y','w','h'])
            bodies[p['id']]=sh.box(x-w/2,y-h/2,x+w/2,y+h/2)
    masks=[]
    for ref,p in board.items():
        if ref not in selected:
            masks.extend(outline(p,z) for z in p['pads'] if 'F.Mask' in z['layers'])
    m=Cache()
    holes=np.array([(x,y,d*.5) for v in m.nets.values() for x,y,d,*_ in v['barrels']]+
                   [(x,y,d*.5) for x,y,d,*_ in m.header['holes']])
    top=[(p.net,geom) for p in m.many(sorted(m.nets)) for geom in sh.get_parts(p.layers[0]) if geom.area]
    names,regions=zip(*top,strict=True)
    tree=sh.STRtree(regions)
    other=sh.STRtree(masks)
    body=sh.STRtree(list(bodies.values()))
    results=[]
    for ref,p in sorted(selected.items()):
        x,y=p['x'],p['y']
        # The 4.4 by 2.1 bounding rectangle conservatively fills the
        # recessed corners on the manufacturer's occupied-area outline.
        occupied=sh.box(x-1.05,y-2.20,x+1.05,y+2.20)
        near=list(bodies)[body.nearest(occupied)]
        gap=occupied.distance(bodies[near])
        pins=land(p)
        for margin in MARGINS:
            trial={(k,q['pin']):outline(v,dict(q,mask_margin_mm=margin))
                   for k,v in selected.items() for q in land(v)}
            for g in pins:
                pin=g['pin']
                mask=trial[ref,pin]
                distances=sh.distance(mask,sh.points(holes[:,:2]))-holes[:,2]
                hole=distances.min()
                i=distances.argmin()
                other_pin=min(mask.distance(a) for key,a in trial.items() if key!=(ref,pin))
                web=min(other_pin,mask.distance(masks[other.nearest(mask)]))
                # A trial can move the edge outside the first search
                # radius. Expand until the nearest other net is proved.
                for radius in (1.,4.,20.,400.):
                    group=tree.query(mask,predicate='dwithin',distance=radius)
                    options=[(mask.distance(regions[j]),names[j]) for j in group if names[j]!=g['net']]
                    if options:
                        break
                need(options,'No foreign copper on this board')
                space,signal=min(options)
                physical=outline(p,dict(g,mask_margin_mm=0.))
                stencil=outline(p,dict(g,xywh=[*g['xywh'][:2],1.10,1.10],mask_margin_mm=0.))
                same=sh.union_all([regions[j].intersection(mask) for j in tree.query(mask) if names[j]==g['net']])
                need(abs(physical.difference(same).area)<1.e-8,'Missing gate diode copper')
                metal=wet(physical,mask,same,stencil)
                results.append(dict(ref=ref,pin=pin,mpn=MPN,net=g['net'],center_x_mm=g['x'],center_y_mm=g['y'],
                    trial_mm=margin,opening_mm=1.2+2.*margin,actual=margin==.025,
                    web_mm=web,via_or_hole_mm=float(hole),hole_x_mm=holes[i,0],hole_y_mm=holes[i,1],
                    nearest_signal=signal,other_net_mm=space,body_near=near,body_gap_mm=gap,
                    meets_hole_screen=bool(hole>=.150-1.e-6),meets_web_screen=web>=.075-1.e-6,**edges(margin),**metal))
    need(len(results)==96 and digest(BOARD)==rev,'Missing mask window or changing board')
    for m in MARGINS:
        group=[r for r in results if r['trial_mm']==m]
        print(m,'worst mm',*(round(float(min(r[k] for r in group)),6) for k in
              ('web_mm','via_or_hole_mm','other_net_mm','body_gap_mm')),
              'hole conflicts',sum(not r['meets_hole_screen'] for r in group))
    dump=LIVE/'sod-margins.csv'
    table(dump,results)
    inputs=[CACHE,source,HERE/'maker-online.json',HERE/'sod_mask.py',HERE/'mask_plot.py',
            HERE/'cam_dimensions.py',LIVE/'board.json',LIVE/'body-clearance.csv']
    write(LIVE/'sod-margin.json',dict(board_sha256=rev,inputs={str(p.relative_to(ROOT)):digest(p) for p in inputs},
          files={dump.name:digest(dump)},drawing=drawing,
          scope='Inferred mask, dimensioned land, stencil and occupied area. Alternative sizes are simulations.'))


if __name__=='__main__':
    run()
