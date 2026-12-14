"""Compare every solder-mask polygon with the registered board dimensions.

All coordinates below are in board millimeters. Round corners are described
by a circle swept over the inset rectangle. Keep individual openings, even
when a mask window intentionally exposes several ground or source terminals.
"""

import numpy as np
import shapely as s

from part_evidence import need
from cam_dimensions import placed

ARC=64  # quarter-circle subdivisions


def outline(p,g):
    w,h=placed(p,g)
    x,y=g['x'],g['y']
    d=g['mask_margin_mm']
    if g['shape']=='CIRCLE':
        return s.Point(x,y).buffer(w*.5+d,quad_segs=ARC)
    need(g['shape'] in ('RECT','ROUNDRECT'),'Mask shape')
    r=g['corner_mm']
    need(0<=r<=.5*min(w,h) and r+d>=0,'Invalid rounding')
    rect=s.box(x-w*.5+r,y-h*.5+r,x+w*.5-r,y+h*.5-r)
    return rect.buffer(r+d,quad_segs=ARC) if r+d else rect


def expected(board,layer):
    out=[]
    for ref,p in board.items():
        shapes=[]
        for i,g in enumerate(p['pads'],1):
            if layer.replace('_','.') in g['layers']:
                shapes.append((i,g,outline(p,g)))
        if not shapes:
            continue
        joined=s.union_all([a for _,_,a in shapes])
        for piece in s.get_parts(joined):
            need(piece.geom_type=='Polygon' and piece.is_valid,'Mask area')
            members=[(i,g) for i,g,a in shapes if piece.covers(a.representative_point())]
            need(members,'Unassigned mask shape')
            out.append((ref,members,piece))
    return out


def match(board,layer,contours):
    observed=s.polygons([s.linearrings(ring) for ring in contours])
    need(bool(np.all(s.is_valid(observed))) and float(s.area(observed).min())>0,'Invalid mask region')
    shapes=expected(board,layer)
    actual=s.STRtree(observed)
    ideal=np.array([g for ref,m,g in shapes])
    u,v=actual.query(s.point_on_surface(ideal),predicate='within')
    need(len(u)==len(set(u))==len(ideal),'Missing or ambiguous mask')
    need(len(v)==len(set(v))==len(observed),'Merged, split or extra mask opening')
    order=v[np.argsort(u)]
    obs=observed[order]
    return shapes,ideal,obs


def compare(board,layer,contours,web=.075):
    shapes,ideal,obs=match(board,layer,contours)
    # Compare the complete outlines as well as area and extremities. The
    # smallest web is a check on two separate manufactured openings.
    haus=s.hausdorff_distance(s.boundary(ideal),s.boundary(obs))
    compensated=ideal.copy()
    for i,(_,members,geom) in enumerate(shapes):
        if len(members)>1:
            # Removing webs narrower than the project minimum also fills
            # inside corners. Test the corresponding geometric closing.
            compensated[i]=geom.buffer(.5*web,quad_segs=ARC).buffer(-.5*web,quad_segs=ARC)
    residual=s.hausdorff_distance(s.boundary(compensated),s.boundary(obs))
    delta=s.area(obs)-s.area(ideal)
    err=np.max(np.abs(s.bounds(obs)-s.bounds(ideal)),axis=1)
    tree=s.STRtree(obs)
    (i,j),gap=tree.query_nearest(obs,exclusive=True,all_matches=False,return_distance=True)
    need(len(i)==len(obs) and len(set(i))==len(obs),'Mask adjacency')
    neighbor=j[np.argsort(i)]
    gap=gap[np.argsort(i)]
    # Project curve allowance 5 µm with 1 µm for repeated offset and
    # faceting. This tolerance describes output geometry only.
    need(np.all(np.isfinite(residual)) and np.max(residual)<=.006 and np.max(err)<=.006,
         'Mask outline or extent changed '+layer)
    need(np.min(gap)+1.e-6>=web,'Insufficient mask web '+layer)
    results=[]
    for n,(ref,group,g) in enumerate(shapes):
        x0,y0,x1,y1=obs[n].bounds
        results.append(dict(ref=ref,layer=layer,ordinals=' '.join(str(i) for i,_ in group),
            pins=' '.join(a['pin'] for _,a in group if a['pin']),
            left_mm=round(x0,6),top_mm=round(y0,6),width_mm=round(x1-x0,6),height_mm=round(y1-y0,6),
            area_mm2=round(obs[n].area,9),difference_mm2=round(float(delta[n]),9),
            edge_um=round(float(err[n])*1000,5),distance_um=round(float(haus[n])*1.e3,5),
            closed_um=round(float(residual[n])*1.e3,5),
            nearest_ref=shapes[neighbor[n]][0],web_mm=round(float(gap[n]),7),
            outline_mm=' '.join(f'{x:.6f},{y:.6f}' for x,y in obs[n].exterior.coords[:-1])))
    return results
