"""Measure every board aperture and group print risks by location.

This is a process screen. It cannot predict transfer efficiency from nominal
volume. Do not modify the artwork or infer that a stepped stencil will fit.
"""
from collections import Counter,defaultdict
import json
import math
from inventory import BOARD,OUT,HERE,digest,table,write
from ti import checked_file
from ti_audit import PRINT,area_ratio

TDK='B40910A0107M100'
FINE={'TPS628303KRZER','DF40C-60DS-0.4V(51)','DP83825IRMQR','TPD4E05U06DQAR'}
THICKNESS=(90,95,100,105,120,125,200)
LJ=dict(path='docs/datasheets/revb/laserjob.pdf',
        url='https://smtnet.com/library/files/upload/Step-Stencils-laserjob.pdf',
        sha256='d84f77da11d04dc7362ae459a9610493e545702dc1dc0fb953fd2a98630222b6',
        pages='7, table 2 and experiments',revision='C. Läntzsch and G. Kleemann, LaserJob, undated')


def radius(p):
    w,h=p['xywh'][2:]
    if p['shape']=='CIRCLE' and w==h:
        return w/2
    if p['shape']=='ROUNDRECT' and 0<p['corner_mm']<min(w,h)/2+.000001:
        return p['corner_mm']
    if p['shape']=='RECT':
        return 0.
    raise ValueError('Unknown or invalid aperture '+str(p))


def outline(p,deg,expand=0.):
    import shapely as sh
    x,y=p['x'],p['y']
    w,h=p['xywh'][2:]
    if deg%90:
        raise ValueError('Unknown component rotation')
    if deg%180:
        w,h=h,w
    r=radius(p)
    if p['shape']=='CIRCLE':
        return sh.Point(x,y).buffer(w/2+expand,quad_segs=48)
    a,b=w/2-r,h/2-r
    core=sh.box(x-a,y-b,x+a,y+b)
    return core.buffer(r+expand,quad_segs=48) if r+expand else core


def metrics(p):
    if p['paste_margin_mm']!=[0.,0.] or 'B.Paste' in p['layers']:
        raise ValueError('Back paste or aperture margin change needs fresh interpretation')
    r=radius(p)
    w,h=p['xywh'][2:]
    area=w*h-(4-math.pi)*r**2
    limit=min(area_ratio(w,h,r,.001)/.66,min(w,h)*1000/1.5)
    return dict(width_mm=w,height_mm=h,corner_mm=r,area_mm2=round(area,8),
                limit_um=round(limit,5),**{f'ratio_{t}um':round(area_ratio(w,h,r,t/1000),7)
                                      for t in THICKNESS},
                **{f'aspect_{t}um':round(min(w,h)*1000/t,6) for t in THICKNESS})


def print_risk(a,t):
    return a[f'ratio_{t}um']<.66 or a[f'aspect_{t}um']<=1.5


def aperture_set(board):
    import shapely as sh
    apertures=[]
    shapes=[]
    assignments=defaultdict(list)
    for ref,f in sorted(board.items()):
        smd=any(p['pin'] and 'F.Cu' in p['layers'] and not any(p['drill']) for p in f['pads'])
        wanted=smd and not f['dnp'] and not f['no_bom'] and f['maker']!='PCB'
        openings=[p for p in f['pads'] if 'F.Paste' in p['layers']]
        if any('B.Paste' in p['layers'] for p in f['pads']):
            raise ValueError(ref+' bottom layer paste')
        if bool(openings)!=wanted:
            raise ValueError(ref+' missing or unwanted paste')
        if not wanted:
            continue
        cu=[(p['pin'],outline(p,f['deg'])) for p in f['pads'] if p['pin'] and 'F.Cu' in p['layers']]
        mask=sh.union_all([outline(p,f['deg'],p['mask_margin_mm']) for p in f['pads'] if 'F.Mask' in p['layers']])
        # The two narrow copper-only sense fingers on the shunt connect
        # directly to the force lands. They share their joints.
        skip={'3','4'} if f['mpn']=='CSS2H-2512R-L500F' else set()
        covered=set()
        for j,p in enumerate(openings,1):
            a=outline(p,f['deg'])
            through=[k for k,g in cu if k not in skip and g.buffer(.0001).covers(a)]
            if len(through)!=1 or p['pin'] and through[0]!=p['pin']:
                raise ValueError(f'{ref}/{j} paste crosses copper edge or ambiguous pin')
            if not mask.buffer(.0001).covers(a):
                raise ValueError(f'{ref}/{j} paste crosses mask edge')
            covered.add(through[0])
            shapes.append(a)
            row=dict(ref=ref,mpn=f['mpn'],function=f['function'],opening=j,
                     pin=through[0],x_mm=p['x'],y_mm=p['y'],shape=p['shape'],**metrics(p))
            assignments[ref].append(len(apertures))
            apertures.append(row)
        if covered!={k for k,g in cu}-skip:
            raise ValueError(ref+' unprinted solder pad')
    tree=sh.STRtree(shapes)
    for i,g in enumerate(shapes):
        for j in tree.query(g,predicate='intersects'):
            if i<j:
                raise ValueError(f'Overlapping deposits {apertures[i]["ref"]} and {apertures[j]["ref"]}')
    return apertures,assignments,shapes


def neighbors(a,groups,shapes):
    """Measure nearest different-thickness opening for each local step.

    The 36x distance is applied only to the thin side of a transition. This
    deliberately optimistic test leaves no allowance at all on the thick side.
    """
    import shapely as sh
    buckets=[]
    for row in a:
        buckets.append(200 if row['mpn']==TDK else 90 if row['mpn'] in FINE else 125)
    other={t:([i for i,b in enumerate(buckets) if b==t],
              sh.STRtree([g for g,b in zip(shapes,buckets,strict=True) if b==t])) for t in set(buckets)}
    for ref,indices in groups.items():
        t=buckets[indices[0]]
        if t==125:
            continue
        for u,(index,tree) in other.items():
            if t==u:
                continue
            distances=[]
            for i in indices:
                j=index[tree.nearest(shapes[i])]
                distances.append((shapes[i].distance(shapes[j]),i,j))
            gap,i,j=min(distances)
            rule=abs(t-u)*.036
            yield dict(ref=ref,proposed_um=t,pin=a[i]['pin'],nearest=a[j]['ref'],
                       nearest_pin=a[j]['pin'],neighbor_um=u,edge_gap_mm=round(gap,6),
                       thin_side_screen_mm=round(rule,5),remaining_mm=round(gap-rule,6))


def thin_region(a,groups,shapes,obstacles,ref,members,t):
    import shapely as sh
    xmin,ymin,xmax,ymax=sh.total_bounds([shapes[k] for r in members for k in groups[r]])
    d=.036*(120-t)
    rect=sh.box(xmin-d,ymin-d,xmax+d,ymax+d)
    nearby=obstacles.query(rect,predicate='dwithin',distance=10.)
    distance,pin=min((rect.distance(shapes[j]),j) for j in nearby if a[j]['ref'] not in members)
    return dict(ref=ref,includes=' '.join(sorted(members)),thickness_um=t,
                left_mm=round(xmin-d,6),top_mm=round(ymin-d,6),
                right_mm=round(xmax+d,6),bottom_mm=round(ymax+d,6),nearest=a[pin]['ref'],
                remaining_mm=round(distance,6),overlap=bool(rect.intersects(shapes[pin])))


def alternate(a,groups,shapes,group=False):
    """Screen local recesses with a 120 µm main foil. Keep the 95 µm comparison.


    Calculate optimistic rectangular local windows and how near the remaining
    deposits are. The critical distance is to the rectangle, not only the pins.
    """
    import shapely as sh
    obstacles=sh.STRtree(shapes)
    regions=[]
    sockets='DF40C-60DS-0.4V(51)'
    challenge=[]
    supply={'U902','C906','C907','C908','L902','R903','R904'} if group else set()
    if supply:
        regions.append(thin_region(a,groups,shapes,obstacles,'U902',supply,100))
    for ref,indices in groups.items():
        item=a[indices[0]]
        thin=item['mpn'] in FINE-{sockets}
        t=100 if ref in supply else 95 if thin else 120
        if thin and ref not in supply:
            regions.append(thin_region(a,groups,shapes,obstacles,ref,{ref},t))
        for i in indices:
            row=a[i]
            target=None
            if row['mpn']==TDK:
                target=row['area_mm2']*.2
            elif row['mpn']==sockets:
                target=.2*.7*.8*.12
            label='grouped' if group else 'alternate'
            row[label+'_um']=t
            row[label+'_ratio']=row[f'ratio_{t}um']
            row[label+'_mm3']=round(row['area_mm2']*t/1000,8)
            row.update(drawing_mm3=target,
                       short_volume_mm3=None if target is None else round(target-row['area_mm2']*t/1000,8))
            if print_risk(row,t):
                challenge.append(row['ref'])
    return regions,dict(Counter(challenge))


def run(folder):
    report=json.loads((folder/'reconciliation.json').read_text())
    if report['board_sha256']!=digest(BOARD) or report['mismatches']:
        raise ValueError('Stale PCB input')
    tdk=json.loads((HERE/'maker-sources.json').read_text())['tdk_b40910']
    for doc in (tdk,PRINT,LJ):
        checked_file(doc)
    board=json.loads((folder/'board.json').read_text())
    a,groups,shapes=aperture_set(board)
    parts=[]
    for ref,ii in groups.items():
        mpn=board[ref]['mpn']
        area=sum(a[i]['area_mm2'] for i in ii)
        parts.append(dict(ref=ref,mpn=mpn,openings=len(ii),area_mm2=round(area,6),
                          min_limit_um=min(a[i]['limit_um'] for i in ii),
                          **{f'at_risk_{t}um':sum(print_risk(a[i],t) for i in ii) for t in THICKNESS},
                          **{f'ideal_mm3_{t}um':round(area*t/1000,6) for t in THICKNESS}))
    steps=list(neighbors(a,groups,shapes))
    alternate_regions,alternate_risks=alternate(a,groups,shapes)
    table(folder/'alternate-steps.csv',alternate_regions)
    grouped,risks=alternate(a,groups,shapes,group=True)
    table(folder/'grouped-steps.csv',grouped)
    totals={t:sum(print_risk(item,t) for item in a) for t in THICKNESS}
    tightest=min(x['min_limit_um'] for x in parts)
    limits=[item for item in a if item['limit_um']==tightest]
    hirose=json.loads((HERE/'maker-sources.json').read_text())['hirose_df40']
    checked_file(hirose)
    result=dict(board_sha256=report['board_sha256'],sources=[PRINT,LJ,tdk,hirose],
        alternate_at_risk=alternate_risks,grouped_at_risk=risks,
        alternate_collisions=[r['nearest'] for r in alternate_regions if r['overlap']],
        grouped_collisions=[r['nearest'] for r in grouped if r['overlap']],
        alternate_cap_gap_mm3=round(sum(row['short_volume_mm3'] for row in a if row['mpn']==TDK),6),printed=len(parts),openings=len(a),
        max_nominal_um=limits[0]['limit_um'],tightest_refs=sorted({v['ref'] for v in limits}),
        challenging=totals,unprinted=[r for r,f in board.items() if r not in groups and not f['no_bom']
                              and not f['board_only'] and f['maker'] not in ('','PCB')],
        sites_too_close=sorted(set(s['ref'] for s in steps if s['remaining_mm']<0)),
        risk_by_code=dict(Counter(x['mpn'] for x in a if print_risk(x,125))),
        scope='Nominal aperture and containment screen. Area ratio ≥ 0.66 and aspect > 1.5. No print yield claim.')
    table(folder/'apertures.csv',a)
    table(folder/'print.csv',parts)
    table(folder/'steps.csv',steps)
    write(folder/'print.json',result)
    print(len(a),'openings on',len(parts),'parts. Area or aspect concerns by foil thickness in µm',totals)
    print('Tightest ceiling',limits[0]['limit_um'],'µm. Conflicting steps',result['sites_too_close'])
    return result


if __name__=='__main__':
    run(OUT/'live')
