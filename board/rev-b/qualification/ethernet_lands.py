"""U2402. Compare two supplier constructions with actual exposed ground.

The independent drawings are local technical references. The resulting CSVs
retain measured dimensions, areas and differences, never plan coordinates
derived from the footprint being assessed. Window in top-board coordinates.
"""
import math
import sys
from zipfile import ZipFile

import shapely as s
from shapely import affinity as move

from ethernet_art import TVS,PHY,read_art,section
from inventory import DESIGN,table,write
from part_evidence import ROOT,BOARD,HERE,LIVE,need,read,digest,sets
from mask_plot import outline

ORDER=('MDI_TP','MDI_TN','GND','MDI_RP','MDI_RN','MDI_RN','MDI_RP','GND','MDI_TN','MDI_TP')
ORIGIN=(268.7,120.5)
FIELD=(-.95,-1.18,.95,1.18)
WINDOW=tuple(x+y for x,y in zip(ORIGIN*2,FIELD,strict=True))
CLIP=s.box(-.70,-.274,.70,.274)
CENTER=s.Point(0.,0.)


def validate(part):
    need(part['mpn']==TVS and not part['dnp'] and part['deg']==0.
         and (part['x'],part['y'])==ORIGIN,'Locate and orient the DQA section again')
    # Table 4-2 permits using the four isolated pins for through routing.
    pins=sorted((int(p['pin']),p['net']) for p in part['pads'] if p['pin'])
    need(pins==list(enumerate(ORDER,1)),'TPD4E05U06 protection and straight-through connection')
    need(len(part['pads'])==12,'Ground stencil apertures')


def local(shape):
    return move.translate(shape,-ORIGIN[0],-ORIGIN[1]).intersection(s.box(*FIELD))


def section_y(shape):
    return shape.intersection(s.LineString([(0.,-.30),(0.,.30)])).length


def physical(metal,mask,paste,drills):
    # Via centers up to 2 mm away. Include drill radius in the clearance.
    layer={key:local(geom) for key,geom in metal.items()}
    exposed=local(mask)
    deposit=local(paste)
    sets(layer,set(ORDER),'Signal or ground copper is missing')
    need(all(a.is_valid and not a.is_empty and all(a.disjoint(b) for m,b in layer.items() if m!=n)
             for n,a in layer.items()),'Short under U2402')
    holes=[(x-ORIGIN[0],y-ORIGIN[1],d) for x,y,d in drills if math.dist(ORIGIN,(x,y))<2.]
    hits=[s.Point(x,y).buffer(d/2,quad_segs=72) for x,y,d in holes]
    need(len(hits)==2 and all(not g.intersects(CLIP) for g in hits),'DQA drill change')
    # All signal pads must remain continuous through the footprint.
    for j,key in enumerate(ORDER[:5]):
        row=-1.+.50*j
        left=s.Point(-.4175,row)
        right=s.Point(.4175,row)
        need(any(g.contains(left) and g.contains(right) for g in s.get_parts(layer[key])),
             'Break in U2402 '+key)
        need(all(geom.contains(left) and geom.contains(right) for geom in (exposed,deposit)),
             'Missing U2402 mask or paste')
    ground=layer['GND']
    a=ground.intersection(CLIP)
    visible=ground.intersection(exposed).intersection(CLIP)
    printed=deposit.intersection(CLIP)
    for g in [visible,printed]:
        need(g.is_valid and len(s.get_parts(g))==2,'DQA center mask or stencil joined')
    need(.25999<=section_y(a)<=.26001 and section_y(visible)==0. and
         section_y(printed)==0.,'Reassess ground web under U2402')
    info=dict(bridge_mm=section_y(a),open_gap_mm=2*CENTER.distance(visible),
              stencil_gap_mm=2*CENTER.distance(printed),
              nearest_drill_edge_mm=min(CENTER.distance(g) for g in hits),
              drills_within_2mm=len(hits),via_in_ground_land=False,
              ground_in_box_mm2=a.area,ground_visible_mm2=visible.area,
              ground_print_mm2=printed.area,printed_on_metal_mm2=printed.intersection(visible).area,
              paste_over_mask_mm2=printed.difference(exposed).area)
    return info,visible,printed


def compare(geo,targets,origin):
    info,visible,printed=geo
    trials=[]
    for page,(record,example) in targets.items():
        actual=visible if record['layer']=='metal' else printed
        common=actual.intersection(example).area
        missing=example.difference(actual).area
        extra=actual.difference(example).area
        need(abs(missing+common-example.area)<1.e-8 and abs(extra+common-actual.area)<1.e-8,
             'Polygon comparison did not close')
        trials.append(dict(ref='U2402',mpn=TVS,origin=origin,**record,
                     observed_mm2=actual.area,common_mm2=common,missing_mm2=missing,extra_mm2=extra,
                     common_pct=100*common/example.area,**info))
    checks(trials)
    return trials


def checks(rows):
    need(len(rows)==4 and [int(x['page']) for x in rows]==[29,30,32,33],'Both DQA options required')
    for r in rows:
        a,b,c,d,e=[float(r[k+'_mm2']) for k in ('observed','ground','common','extra','missing')]
        need(r['ref']=='U2402' and r['mpn']==TVS and min(a,b,c)>0. and
             min(d,e)>=0. and max(abs(a-c-d),abs(b-c-e))<1.e-8,'DQA overlap and area balance')
        need(r['package']==('DQA0010A' if int(r['page'])<31 else 'DQA0010B')
             and r['layer']==('metal' if int(r['page']) in (29,32) else 'paste'),'Mixed drawings')
    need(float(rows[1]['common_pct'])>99.8 and float(rows[1]['extra_mm2'])<.001,
         'A stencil changed materially')


def source(part,cache):
    from adjacent_pose import land
    from adjacent import pads
    validate(part)
    signals={}
    with ZipFile(cache.path) as z:
        for k,q in cache.nets.items():
            g=s.clip_by_rect(s.from_wkb(z.read(str(q['id'])+'/0.wkb')),*WINDOW)
            if not g.is_empty:
                need(g.is_valid,'Invalid clipping at '+k)
                signals[k]=g
    mask=s.union_all([outline(part,p) for p in part['pads'] if 'F.Mask' in p['layers']])
    stencil=pads(part)[1]
    printed=s.union_all([move.translate(land(p,res=96),*ORIGIN) for p in stencil.values()])
    holes=[h[:3] for q in cache.nets.values() for h in q['barrels']]
    return physical(signals,mask,printed,holes)


def run():
    sys.path.insert(0,str(DESIGN/'fields'))
    from metal import Cache
    cache=Cache()
    rev=digest(BOARD)
    ti=read(LIVE/'ti.json')
    need(rev==ti['board_sha256']==cache.header['sha256'],'Mismatched DQA artwork')
    datum,targets=read_art(ti['devices'])
    data=read(LIVE/'board.json')
    need(data['U2401']['mpn']==PHY,'Changed PHY')
    trial=compare(source(data['U2402'],cache),targets,'source')
    records=[ti['devices'][k]['source'] for k in (TVS,PHY)]
    files=[BOARD,cache.path,LIVE/'board.json',LIVE/'ti.json',DESIGN/'fields/metal.py',
        *[ROOT/r['path'] for r in records],
        *[HERE/(k+'.py') for k in ('ethernet_lands','ethernet_art','adjacent_pose','adjacent',
                                      'mask_plot','cam_dimensions')]]
    path=LIVE/'ethernet-lands.csv'
    table(path,trial)
    need(digest(BOARD)==rev,'Board changed')
    write(LIVE/'ethernet-lands.json',dict(board_sha256=rev,inputs={str(f.relative_to(ROOT)):digest(f) for f in files},
        files={path.name:digest(path)},datum=datum,sources_checked=records,window_mm=WINDOW,
        scope='Illustrative drawing comparison. Ground inspection clipped to ±0.70 × ±0.274 mm. Reel, paste transfer and corner limits unknown.'))
    print('RMQ pin 6 extension lines',datum['origin'],datum['body_depth_mm'],datum['metal_depth_mm'])
    for r in trial:
        print(r['package'],r['layer'],'mm² maker, board, missing, extra and common %',
              *(round(r[k],6) for k in ('ground_mm2','observed_mm2','missing_mm2','extra_mm2','common_pct')))


if __name__=='__main__':
    run()
