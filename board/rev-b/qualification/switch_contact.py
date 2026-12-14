"""Compare all PG-HSOF-8-1 solder openings to the supplier's assembled 3D model.

Retain only the lowest contact surfaces for the check. Sweep poses as
sensitivity examples. No assumption about molten solder, voids or wetting.
"""
from itertools import product
import math
import numpy as np
import shapely as sh
from shapely.affinity import rotate,translate,scale
from inventory import BOARD,DESIGN,ROOT,HERE,digest,table,write
from part_evidence import read,need,sets,LIVE
from terminal_shapes import additional
import switch_step as reader
from other_packing import TOLL
from alignment import TRIALS

TERMINALS=('gate','source','drain')
FACE_AREA=2.e-5 # mm², conversion from surface tessellation
MODEL_TOL=2.e-5 # mm, reader and STEP precision only


def plane(face):
    pts=face['xy']
    tiles=[sh.Polygon([pts[k] for k in t]) for t in face['cells']]
    need(all(len(c)==3 for c in face['cells']) and tiles,'Invalid mesh')
    g=sh.union_all(tiles)
    err=abs(face['area']-g.area)
    need(err<FACE_AREA and g.geom_type=='Polygon' and g.is_valid and
         abs(sum(t.area for t in tiles)-g.area)<FACE_AREA,'Triangle area or connectivity')
    # The model is right-handed. Board coordinates increase down the page.
    return scale(g,yfact=-1.,origin=(0.,0.)),err


def surface(model):
    """Identify contacts geometrically and then check the expected bottom view."""
    need(len(model['solids'])==24 and all(r['valid'] for r in model['solids']),'Incomplete or invalid solids')
    xmin,ymin,zmin,xmax,ymax,zmax=model['box']
    dim=[xmax-xmin,ymax-ymin,zmax-zmin]
    need(max(abs(x) for x in (xmax+xmin,ymax+ymin,zmin))<MODEL_TOL and
         math.dist(dim,(11.675,9.9,2.31))<MODEL_TOL,'Unexpected model extent')
    bodies=[q for q in model['solids'] if q['box'][2]>.4 and q['volume']>10.]
    need(len(bodies)==1,'Mold datum')
    box=bodies[0]['box']
    offset=-.5*(box[0]+box[3])
    candidates=[(f['area'],s['i'],f) for s in model['solids'] for f in s['planes']
                if abs(f['box'][2])<MODEL_TOL]
    need(len(candidates)==3,'Need three independent mounting faces')
    shapes={}
    refs={}
    err=[]
    for name,(_,i,face) in zip(TERMINALS,sorted(candidates),strict=True):
        g,value=plane(face)
        shapes[name]=g
        err.append(value)
        refs[name]=dict(solid=i,face=face['j'],area_mm2=g.area,box_mm=list(g.bounds))
    gate,source,drain=shapes.values()
    need(gate.centroid.y<-4. and source.centroid.y>0. and drain.centroid.x>2.,
         'Wrong package view')
    # In this STEP, one silver body ends 20 µm above the seating plane.
    # Keep its projected area separate. The model includes overlapping solids.
    other,=[p for v in model['solids'] for p in v['planes']
            if abs(p['box'][2]-.02)<MODEL_TOL and p['area']>50.]
    higher,delta=plane(other)
    need(higher.intersects(drain) and higher.disjoint(gate) and higher.disjoint(source),
         'Check recessed contour assignment')
    refs['higher']=dict(area_mm2=higher.area,extra_mm2=higher.difference(drain).area,
                       shared_projection_mm2=higher.intersection(drain).area)
    return shapes,higher,dict(faces=refs,dimensions_mm=dim,pickup_change_mm=offset,max_area_error_mm2=max(err+[delta]))


def lead_checks(body):
    """Test the printed foot interval against the independent supplier solid."""
    result=[]
    for i in range(1,9):
        y=(i-4.5)*1.2
        f=body['gate' if i==1 else 'source']
        def at(x):
            line=sh.LineString([(x,y-.5),(x,y+.5)])
            return sorted(seg.length for seg in sh.get_parts(line.intersection(f)))
        toes=at(-5.81)
        core=at(-5.50)
        need(len(toes)==2 and len(core)==1 and math.dist(toes,[.175,.175])<MODEL_TOL
             and abs(core[0]-.8)<MODEL_TOL,'Lead recess, order or pitch')
        outside=-5.8375
        old=sh.box(outside,y-.21,outside+1.,y+.21)
        t=additional(TOLL,str(i))
        retreat=5.74-t.ends_x[0]
        need(t.sign_x==-1 and t.sign_y==1 and
             abs(5.94-t.ends_x[1]-retreat)<MODEL_TOL and abs(t.ends_y[0]-t.h/2-y)<MODEL_TOL,
             'Lead strip anchor')
        new=sh.box(outside+retreat,y-t.h/2,outside+retreat+t.w,y+t.h/2)
        need(new.area>0. and f.covers(new) and old.difference(f).area>.09,
             'Expected metal on current strip and a notch in old one')
        result.append(dict(pin=i,pitch_coordinate_mm=round(y,5),width_mm=core[0],toe_metal_mm=sum(toes),
                      old_area_mm2=old.area,old_outside_mm2=old.difference(f).area,
                      inner_mm2=new.area,inner_outside_mm2=new.difference(f).area))
    tab=additional(TOLL,'9')
    need(body['drain'].covers(sh.box(tab.ends_x[0]-tab.w,tab.ends_y[0]-tab.h,
                                   tab.ends_x[0],tab.ends_y[0])),'Tab inner strip')
    return result


def geometry(part,segments):
    """Invert the actual placement using absolute pad centers from KiCad."""
    need(part['mpn']==TOLL and part['side']=='top' and not part['dnp'],'Wrong order or side')
    angle=math.radians(part['deg'])
    c,s=math.cos(angle),math.sin(angle)
    masks=[]
    paste=[]
    electrical={}
    for v in part['pads']:
        x0,y0=v['x']-part['x'],v['y']-part['y']
        x,y=round(c*x0-s*y0,6),round(s*x0+c*y0,6)
        u,w,a,b=v['xywh']
        need(math.dist((x,y),(u,w))<1e-6,'Footprint datum or orientation')
        if v['pin']:
            need(v['pin'] not in electrical,'Duplicate terminal')
            electrical[v['pin']]=(x,y)
        if not ('F.Paste' in v['layers'] or 'F.Mask' in v['layers']):
            continue
        if v['shape']=='RECT':
            shape=sh.box(x-a/2,y-b/2,x+a/2,y+b/2)
        else:
            need(v['shape']=='CIRCLE' and a==b==1. and x>-1.,'Unexpected stencil aperture')
            shape=sh.Point(x,y).buffer(a/2,quad_segs=segments)
        if 'F.Mask' in v['layers']:
            need(v['mask_margin_mm']==0.,'Mask expansion')
            masks.append(shape)
        if 'F.Paste' in v['layers']:
            need(v['paste_margin_mm']==[0.,0.],'Aperture reduction')
            paste.append((x,y,a,b,shape))
    need(len(electrical)==9 and electrical['9']==(2.65,0.) and
         all(math.dist(electrical[str(i)],(-5.25,(i-4.5)*1.2))<MODEL_TOL for i in range(1,9)),
         'Terminal orientation')
    regions=sorted(sh.get_parts(sh.union_all(masks,grid_size=.000001)),key=lambda g:g.area)
    need(len(regions)==3 and math.dist([q.area for q in regions],[2.24,17.60,75.40])<MODEL_TOL,
         'Wrong mask regions')
    layers={k:[] for k in TERMINALS}
    for x,y,a,b,g in sorted(paste,key=lambda t:t[:2]):
        owners=[k for k,r in zip(TERMINALS,regions,strict=True) if r.buffer(.000001).covers(g)]
        need(len(owners)==1,'Opening outside nominal mask')
        layers[owners[0]].append((x,y,a,b,g))
    need([len(g) for g in layers.values()]==[1,7,42],'Incorrect aperture counts')
    return dict(zip(TERMINALS,regions,strict=True)),layers


def pose(g,angle,x,y):
    return translate(rotate(g,angle,origin=(0.,0.)),x,y)


def nominal(part,body,higher,segments=128):
    regions,layers=geometry(part,segments)
    holes=[]
    areas=[]
    for k in TERMINALS:
        foot=body[k]
        mask=regions[k]
        need(foot.difference(mask).area<1.e-7,'Nominal floor outside mask')
        alternative=foot.union(higher) if k=='drain' else foot
        records=[]
        for j,(x,y,a,b,g) in enumerate(layers[k],1):
            actual=g.intersection(foot).area
            upper=g.intersection(alternative).area
            exact=math.pi/4 if k=='drain' else a*b
            row=dict(ref=part['ref'],terminal=k,hole=j,local_x_mm=x,local_y_mm=y,
                     aperture_mm2=exact,projected_mm2=actual,projected_share=actual/exact,
                     with_recess_mm2=upper,gas_or_wetting='unverified')
            records.append(row)
        holes.extend(records)
        total=sum(r['aperture_mm2'] for r in records)
        projected=sum(r['projected_mm2'] for r in records)
        union=sum(r['with_recess_mm2'] for r in records)
        areas.append(dict(ref=part['ref'],terminal=k,rotation_deg=part['deg'],qty=len(records),
               mask_mm2=mask.area,floor_mm2=foot.area,projected_mm2=projected,aperture_mm2=total,
               aperture_on_floor=projected/total,floor_under_print=projected/foot.area,
               worst_hole_share=min(r['projected_share'] for r in records),
               raised_union_mm2=alternative.area,with_recess_mm2=union,
               with_recess_share=union/total))
    return holes,areas


def sweep(part,body,offset):
    """Try independent signs of the shifts. Values describe sampled poses only."""
    regions,layers=geometry(part,128)
    views=[('full span',0.),('plastic center',offset)]
    for k in TERMINALS:
        pending=np.array([u[-1] for u in layers[k]],dtype=object)
        for trial,c in TRIALS.items():
            # Clearance in a common mask core, ignoring copper margin outside
            # the mask. No credit for any expansion of copper around it.
            core=regions[k].buffer(-c.mask,join_style=2)
            directions=range(8) if c.radius else [0]
            rotations=(-c.yaw,c.yaw) if c.yaw else [0.]
            prints=[(c.paste*math.cos(t*math.pi/2),c.paste*math.sin(t*math.pi/2)) for t in range(4)] if c.paste else [(0.,0.)]
            cache=[sh.intersection(sh.transform(pending,lambda xy:xy+[x,y]),core) for x,y in prints]
            for datum,move in views:
                for heading,theta in product(directions,rotations):
                    dx=c.radius*math.cos(heading*math.pi/4)
                    dy=c.radius*math.sin(heading*math.pi/4)
                    floor=pose(translate(body[k],move,0),theta,dx,dy)
                    for (px,py),stencil in zip(prints,cache,strict=True):
                        exposed=sh.area(sh.intersection(stencil,floor))
                        yield dict(terminal=k,trial=trial,datum=datum,delta_x_mm=dx,delta_y_mm=dy,
                                   turn_deg=theta,paste_x_mm=px,paste_y_mm=py,
                                   on_floor_mm2=float(sum(exposed)),
                                   contacted=int(sum(exposed>1.e-8)),minimum_mm2=float(min(exposed)),
                                   mask_core_mm2=core.intersection(floor).area)


def scene():
    part=reader.vetted()
    state=read(reader.WORK/'planes.json')
    need(state['source_sha256']==digest(part) and state['reader_sha256']==digest(HERE/'step_faces.py')
         and state['host']==reader.HOST and state['lock']==digest(reader.LOCK) and
         state['cadquery']==read(reader.SOURCE)['cadquery'],'Rebuild STEP extraction')
    return state


def audit(parts,body,higher):
    holes=[]
    groups=[]
    sample=None
    expected=None
    for k,part in sorted(parts.items()):
        need(part['ref']==k,'Wrong site')
        record,summary=nominal(part,body,higher,256)
        # The same stencil study applies only if every pose has the same
        # openings, mask and pad centers relative to its own placement.
        signature=sorted((tuple(p['xywh']),p['shape'],tuple(p['layers']),p['pin']) for p in part['pads'])
        if expected is None:
            expected=signature
            sample=part
        need(expected==signature,'Different switch printing pattern')
        holes.extend(record)
        groups.extend(summary)
    need(len(holes)==800 and len(groups)==48 and len(parts)==16,'Incomplete transistor check')
    need(all(r['projected_mm2']>0. for r in holes),'No nominal metal at opening')
    return holes,groups,sample


def run(folder):
    scene_data=scene()
    body,higher,stats=surface(scene_data)
    leads=lead_checks(body)
    metal=read(folder/'toll.json')
    rev=digest(BOARD)
    parts={k:v for k,v in read(folder/'board.json').items() if v['mpn']==TOLL}
    sets(parts,metal['results'],'Transistor positions')
    need(rev==metal['board_sha256'] and not metal['copper_gaps'] and
         all(r['passed'] and r['matched']==50 for r in metal['results'].values()),'Board and maker openings')
    apertures,contacts,sample=audit(parts,body,higher)
    poses=list(sweep(sample,body,stats['pickup_change_mm']))
    need(len(poses)==(3*64+1)*2*3,'Missing sampled pose')
    low,_=nominal(sample,body,higher,128)
    change=max(abs(r['projected_mm2']-s['projected_mm2']) for r,s in zip(low,apertures[:50],strict=True))
    need(change<=2.e-5,'Circle conversion not converged')
    print('Circles 128 to 256 segments per quadrant, max change mm²',change)
    print('Gate and source old strip outside, new area',leads[0]['old_outside_mm2'],leads[0]['inner_mm2'])
    for k in TERMINALS:
        m=next(z for z in contacts if z['terminal']==k)
        print(k,'direct mm², fraction of print, fraction of floor, smallest fraction',
              *(round(m[field],6) for field in ('projected_mm2','aperture_on_floor','floor_under_print','worst_hole_share')))
        for j in ('study','loose'):
            chosen=[r for r in poses if r['terminal']==k and r['trial']==j]
            print('  ',j,'sampled min count, projection, smallest and mask core mm²',
                  *(round(min(r[key] for r in chosen),6) for key in ('contacted','on_floor_mm2','minimum_mm2','mask_core_mm2')))
    files={}
    for name,data in [('switch-foot',leads),('switch-apertures',apertures),('switch-contacts',contacts),
                      ('switch-poses',poses)]:
        path=folder/(name+'.csv')
        table(path,data)
        files[path.name]=digest(path)
    from contact_drawing import draw
    picture=folder/'switch-foot.svg'
    draw(picture,*geometry(sample,128),body,contacts[2],leads[0],rev)
    files[picture.name]=digest(picture)
    sources=[ROOT/v['path'] for k,v in reader.MODEL.items() if k!='hirose']
    sources+=[reader.DOC,reader.SOURCE,reader.LOCK,folder/'board.json',folder/'toll.json',
              reader.WORK/'planes.json']
    sources+=[HERE/(k+'.py') for k in ('switch_contact','switch_step','step_faces','terminal_shapes','alignment','contact_drawing')]
    sources+=[DESIGN/'independent'/(k+'.py') for k in ('cq_runtime','isolate','solid_run','provenance')]
    write(folder/'switch-contact.json',dict(board_sha256=rev,files=files,
          inputs={str(v.relative_to(ROOT)):digest(v) for v in sources},parts=len(parts),
          apertures=len(apertures),trials=len(poses),circle_delta_mm2=change,
          projection_error_mm2=FACE_AREA,reader_tolerance_mm=MODEL_TOL,
          reference=sample['ref'],cadquery=scene_data['cadquery'],ocp=scene_data['ocp'],**stats,
          partial='Supplier STEP assembly. No inferred wetting under mold flash, no tolerance guarantee, no joint validation.'))


if __name__=='__main__':
    run(LIVE)
