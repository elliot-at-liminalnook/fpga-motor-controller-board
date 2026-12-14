"""Reconstruct selected narrow contacts from the archive's measured artwork.

Keep fixture coordinates local to each package. Transform the actual
fabrication artwork back into that frame. Populated components are all
on the top in 90-degree rotations. Report the worst source pose again
using the exported shapes, including any difference in binary outcomes.
"""
from collections import defaultdict

import shapely as s
from shapely import affinity as move

from adjacent_review import poly
from lead_pose import ADC,PHY,TVS,ALT,metal
from part_evidence import need,sets


MODES={('study','primary'),('study','lower_frame'),('study','constant'),
       ('local20','primary'),('local30','primary')}
TYPES={'U2401':(PHY,25),'U2402':(TVS,10),'U1910':(ADC,17),'U2010':(ADC,17)}


def locate(part,shape):
    # KiCad's positive rotation in a downwards Y frame has the opposite
    # sign from shapely's mathematical convention. Invert the board pose.
    need(part['side']=='top' and part['deg']%90.==0.,'Unexpected orientation')
    return move.rotate(move.translate(shape,-part['x'],-part['y']),part['deg'],origin=(0.,0.))


def flash(part,r,take):
    u=float(r['w_mm'])/2.
    v=float(r['h_mm'])/2.
    w=float(r['radius_mm'])
    need(r['shape']=='ROUNDRECT' and min(u,v)>w>take>=0.,'Changed outline or etch range')
    core=s.box(w-u,w-v,u-w,v-w)
    result=move.translate(core.buffer(w-take,quad_segs=80),float(r['x_mm']),float(r['y_mm']))
    return locate(part,result)


def mask(part,contour):
    q=s.Polygon([list(map(float,p.split(','))) for p in contour.split()])
    need(q.is_valid and q.area>0.,'Invalid mask window')
    return locate(part,q)


def pose(part,r,surface,opened,printed):
    ref,pin=r['ref'],int(r['pin'])
    pkg,n=TYPES[ref]
    need(pkg==r['package'] or (pkg==TVS and r['package']==ALT),'Unknown lead construction')
    g,axis=metal(r['package'],pin,n,float(r['span_mm'])*.5,80)
    x,y=(float(r['sign']),0.) if axis==0 else (0.,float(r['sign']))
    need(r['row_axis']=='xy'[axis] and abs(x+y)==1.,'Wrong lead displacement')
    def shift(g,key):
        v=float(r[key])
        return move.translate(g,-v*x,-v*y)
    leaf=move.translate(g,x*float(r['lead_shift_mm']),y*float(r['lead_shift_mm']))
    leaf=move.rotate(leaf,float(r['turn_deg']),origin=(0.,0.))
    leaf=move.translate(leaf,float(r['body_dx_mm']),float(r['body_dy_mm']))
    exposed=shift(opened,'mask_mm')
    metal_pad=exposed.intersection(surface)
    paste=shift(printed,'paste_mm')
    usable=metal_pad.intersection(paste)
    metrics={k:r[k] for k in ('ref','mpn','package','pin','net','trial','model','lead_shift_mm',
           'turn_deg','body_dx_mm','body_dy_mm','edge_mm','mask_mm','paste_mm','span_mm')}
    need(r['mpn']==part['mpn'],'Incorrect package')
    metrics['changes']=0
    for key,shape in zip(('window','exposed','print','common'),(exposed,metal_pad,paste,usable),strict=True):
        area=leaf.intersection(shape).area
        gap=leaf.distance(shape)
        area_error=abs(area-float(r[key+'_mm2']))
        distance_error=abs(gap-float(r[key+'_gap_mm']))
        # The mask contour can differ by up to 6 µm. The flash
        # dimensions are separately checked at Gerber precision.
        need(distance_error<=(.000002 if key=='print' else .00601)
             and area_error<=(.000002 if key=='print' else .00201),'Contact disagreement '+ref+' '+str(pin)+' '+key)
        metrics['changes']+=int((area<=1.e-11)!=(float(r[key+'_mm2'])<=1.e-11))
        metrics.update({key+'_mm2':area,key+'_gap_mm':gap,key+'_area_delta_mm2':area_error,
                        key+'_gap_delta_mm':distance_error})
    metrics['artwork']='|'.join(poly(z) for z in [surface,exposed,paste,leaf,usable.intersection(leaf)])
    return metrics


def inspect(board,flashes,windows,source):
    bykey={}
    for obs in flashes:
        if obs['ref'] in TYPES and obs['layer'] in ('F_Cu','F_Paste'):
            key=obs['ref'],int(obs['ordinal']),obs['layer']
            need(key not in bykey,'Repeated contact flash')
            bykey[key]=obs
    masks={}
    for w in windows:
        if w['ref'] in TYPES and w['layer']=='F_Mask':
            key=w['ref'],int(w['ordinals'])
            need(key not in masks,'Repeated mask')
            masks[key]=w
    for r in source:
        if (r['trial'],r['model']) not in MODES:
            continue
        ref=r['ref']
        part=board[ref]
        i,=[j for j,u in enumerate(part['pads'],1) if u['pin']==r['pin']]
        copper=bykey[ref,i,'F_Cu']
        need(copper['net']==r['net'] and copper['pin']==r['pin']==masks[ref,i]['pins'],'Wrong contact')
        yield pose(part,r,flash(part,copper,float(r['edge_mm'])),mask(part,masks[ref,i]['outline_mm']),
                   flash(part,bykey[ref,i,'F_Paste'],0.))


def summarize(trials):
    keys={(q['ref'],str(q['pin']),q['package'],q['trial'],q['model']) for q in trials}
    need(len(keys)==len(trials)==64*len(MODES),'Missing or repeated exported lead')
    sets({r[0] for r in keys},TYPES,'Risk group')
    for k in TYPES:
        cases={(ref,p,pkg) for ref,p,pkg,_,_ in keys if ref==k}
        need(len(cases)==16 and all((q,t,g,m,n) in keys for q,t,g in cases for m,n in MODES),
             'Incomplete replay '+k)
    children=[(key+'_gap_delta_mm',key+'_area_delta_mm2') for key in ('window','exposed','print','common')]
    return dict(records=len(trials),changes=sum(int(r['changes']) for r in trials),
          max_gap_change_um=max(float(r[j])*1000 for r in trials for j,_ in children),
          max_area_change_mm2=max(float(r[j]) for r in trials for _,j in children))


def by_ref(rows):
    trial=defaultdict(list)
    for r in rows:
        v={k:(w if k in ('ref','mpn','package','net','trial','model') else float(w)) for k,w in r.items() if k!='artwork'}
        v['polygons']=r['artwork'].split('|')
        need(len(v['polygons'])==5,'Missing artwork layers')
        trial[v['ref']].append(v)
    for ref,items in trial.items():
        items.sort(key=lambda v:(v['package'],int(v['pin']),v['trial'],v['model']))
    return trial
