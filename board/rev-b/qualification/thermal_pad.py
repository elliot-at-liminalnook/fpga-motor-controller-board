"""Check two real regulator footprints against both exposed-pad constructions.

Compare each drawing in its own coordinate system before converting to the
mounting view. Keep ideal print volume separate from joint or heat transfer.
"""
import itertools
import math
from pathlib import Path
import sys

from inventory import ROOT,DESIGN,table,digest,write
from part_evidence import HERE,LIVE,need,read,observe,verify_sha,sets
from stencil import outline
from alignment import TRIALS

sys.path.insert(0,str(DESIGN/'fields'))

# Page numbers are one-based PDF indices. Both products give both examples.
SOURCES={'LM5013DDAR':('U701',32,35),'LM5164DDAR':('U801',31,28)}
# Pin 1 top left. The older drawing puts pin 1 at bottom left, so rotate
# clockwise by 90 degrees for the board. Dimensions below include that turn.
EXAMPLES={
    '4206322-6/L':dict(minimum=(1.65,2.65),maximum=(2.40,3.10),n=6,drill=.33,
        lead=(5.75,2.20,.50),lead_paste=(2.15,.45),r=0.,foil=127,
        windows={100:(2.60,3.30),127:(2.40,3.10),152:(2.20,2.90),178:(2.10,2.80)}),
    '4214849/B':dict(minimum=(2.11,2.80),maximum=(2.71,3.40),n=8,drill=.20,
        lead=(5.40,1.55,.60),lead_paste=(1.55,.60),r=.05,foil=125,
        windows={100:(3.03,3.80),125:(2.71,3.40),150:(2.47,3.10),175:(2.29,2.87)})}


def area(w,h,r):
    need(w>0 and h>0 and 0<=2*r<=min(w,h),'Invalid print geometry')
    return w*h-(4.-math.pi)*r*r


def check_features(part):
    ref=part['ref']
    need(part['side']=='top' and part['deg']==0 and len(part['pads'])==11,'Regulator orientation '+ref)
    pads={p['pin']:p for p in part['pads'] if p['pin']}
    need(set(pads)==set('123456789'),'Check numbered pads '+ref)
    centre=pads['9']
    need(centre['layers']==['F.Cu'] and centre['net']=='GND' and centre['xywh']==[0.,0.,2.95,4.90],
         'Ground copper '+ref)
    mask,paste=([p for p in part['pads'] if not p['pin'] and p['layers']==[k]]
                for k in ('F.Mask','F.Paste'))
    need(len(mask)==len(paste)==1,'Independent regulator openings '+ref)
    for p in (mask[0],paste[0]):
        need(p['xywh']==[0.,0.,2.71,3.40] and p['corner_mm']==.05 and
             p['shape']=='ROUNDRECT' and (p['x'],p['y'])==(part['x'],part['y']),
             'DDA0008B opening '+ref)
    for i in range(1,9):
        p=pads[str(i)]
        x,y,w,h=p['xywh']
        need(abs(x-(-2.7 if i<=4 else 2.7))<1.e-6 and
             abs(y-(min(i,9-i)-2.5)*1.27)<1.e-6 and (w,h)==(1.55,.6) and
             p['corner_mm']==.05 and p['shape']=='ROUNDRECT' and
             set(p['layers'])=={'F.Cu','F.Paste','F.Mask'},'Power lead pattern '+ref)
    return centre,mask[0],paste[0],pads['1']


def board_measure(part,holes,ground):
    """Inspect actual filled top layer, via drilling and connection to ground."""
    import shapely as sh
    centre,m,p,lead=check_features(part)
    mask=outline(m,part['deg'],m['mask_margin_mm'])
    paste=outline(p,part['deg'])
    need(p['paste_margin_mm']==[0.,0.] and m['mask_margin_mm']==0.,'Check regulator local margins')
    top=sh.clip_by_rect(ground,*mask.buffer(.3).bounds)
    if not top.is_valid:
        top=sh.make_valid(top)
    need(sh.difference(mask,top,grid_size=.000001).area<1.e-9,'Hole or broken top copper under regulator')
    need(mask.symmetric_difference(paste).area<1.e-9,'Unexpected center window difference')
    x,y=part['x'],part['y']
    local=[]
    for net,px,py,d in holes:
        dx,dy=px-x,py-y
        if abs(dx)<=4. and abs(dy)<=4.:
            gap=mask.distance(sh.Point(px,py))-d/2.
            need(gap>=.15-1.e-6,'Drill by regulator opening')
            local.append(dict(ref=part['ref'],net=net,x_mm=px,y_mm=py,dx_mm=round(dx,6),
                              dy_mm=round(dy,6),drill_mm=d,gap_mm=round(gap,6)))
    g=[v for v in local if v['net']=='GND']
    need(g,'No regulator heat path in local window')
    return dict(ref=part['ref'],mpn=part['mpn'],pad_w_mm=centre['xywh'][2],pad_h_mm=centre['xywh'][3],
                mask_w_mm=m['xywh'][2],mask_h_mm=m['xywh'][3],
                print_area_mm2=area(*p['xywh'][2:],p['corner_mm']),
                lead_area_mm2=area(*lead['xywh'][2:],lead['corner_mm']),
                nearest_ground_drill_mm=min(v['gap_mm'] for v in g),
                ground_vias_8x8=len(g),drills_in_window=0),local


def volumes(site,key,example,pages):
    w,h=site['mask_w_mm'],site['mask_h_mm']
    a=site['print_area_mm2']
    for foil in sorted(set(example['windows'])|{90,100,120,125,127}):
        window=example['windows'].get(foil)
        reference=area(*window,example['r']) if window else None
        periphery=area(*example['lead_paste'],example['r'])
        yield dict(ref=site['ref'],mpn=site['mpn'],drawing=key,pages=pages,
                   foil_um=foil,example_foil=foil==example['foil'],
                   board_mm3=round(a*foil*.001,8),
                   example_w_mm=window[0] if window else '',example_h_mm=window[1] if window else '',
                   example_mm3=round(reference*foil*.001,8) if window else '',
                   vs_example_pct=round(100.*(a/reference-1.),6) if window else '',
                   lead_mm3=round(site['lead_area_mm2']*foil*.001,8),
                   lead_example_mm3=round(periphery*foil*.001,8) if foil==example['foil'] else '',
                   lead_row_spacing_mm=example['lead'][0],lead_length_mm=example['lead'][1],
                   lead_width_mm=example['lead'][2],example_holes=example['n'],
                   example_drill_mm=example['drill'],board_mask_w_mm=w,board_mask_h_mm=h)


def patches(site,key,ex,pages):
    """Finite overlay scenarios. No claim of a full tolerance or wetting bound."""
    import shapely as sh
    from shapely.affinity import rotate,translate
    shape=lambda x,y,r:sh.box(-x/2+r,-y/2+r,x/2-r,y/2-r).buffer(r,quad_segs=32) if r else sh.box(-x/2,-y/2,x/2,y/2)
    nominal=shape(site['mask_w_mm'],site['mask_h_mm'],.05)
    for size in ('minimum','maximum'):
        a,b=ex[size]
        metal=shape(a,b,0.)
        for label,trial in TRIALS.items():
            if label=='center':
                cases=[(0.,0.,0.)]
            else:
                cases=itertools.product((-1.,1.),(-1.,1.),(-1.,1.))
            # Opposing translation about the same diagonal at each trial.
            # The mask and print can move differently. The part rotates.
            worst=math.inf
            n=0
            for sx,sy,yaw in cases:
                def side(item,r):
                    return translate(item,sx*r/math.sqrt(2),sy*r/math.sqrt(2))
                contact=side(rotate(metal,yaw*trial.yaw,origin=(0.,0.)),trial.radius+trial.lead)
                mask=side(nominal,-trial.mask)
                paste=side(nominal,-trial.paste)
                common=contact.intersection(mask).intersection(paste)
                worst=min(worst,common.area)
                n+=1
            yield dict(ref=site['ref'],mpn=site['mpn'],drawing=key,pages=pages,size=size,
                       width_mm=a,length_mm=b,trial=label,scenarios=n,
                       joint_projection_mm2=round(worst,7),metal_with_print_pct=round(worst/(a*b)*100.,5),
                       print_outside_common_pct=round((1.-worst/nominal.area)*100.,5))


def run():
    from metal import Cache
    rev,_=observe(LIVE)
    ti=read(LIVE/'ti.json')
    parts=read(LIVE/'board.json')
    sets([p['ref'] for p in parts.values() if p['mpn'] in SOURCES],[x[0] for x in SOURCES.values()],
         'Power regulators')
    cache=Cache()
    ground=cache.read('GND').layers[0]
    holes=[(net,x,y,d) for net,record in cache.nets.items() for x,y,d,pin,_ in record['barrels'] if not pin]
    inputs=[cache.path,HERE/'stencil.py',HERE/'alignment.py',Path(__file__).resolve(),
            DESIGN/'fields/metal.py',LIVE/'board.json',LIVE/'ti.json']
    sites=[]
    nearby=[]
    regions=[]
    deposits=[]
    for mpn,(ref,old,new) in SOURCES.items():
        src=ti['devices'][mpn]['source']
        path=ROOT/src['path']
        verify_sha(path,src['sha256'])
        inputs.append(path)
        need(parts[ref]['mpn']==mpn and ti['board_sha256']==rev,'Stale regulator '+ref)
        site,local=board_measure(parts[ref],holes,ground)
        sites.append(site)
        nearby.extend(local)
        for key,start in zip(EXAMPLES,(old,new),strict=True):
            ex=EXAMPLES[key]
            pages=f'{start}–{start+2}'
            regions.extend(patches(site,key,ex,pages))
            deposits.extend(volumes(site,key,ex,pages))
    tables={'dda-sites':sites,'dda-vias':nearby,'dda-patches':regions,'dda-print':deposits}
    for name,t in tables.items():
        table(LIVE/(name+'.csv'),t)
    write(LIVE/'dda.json',dict(board_sha256=rev,inputs={str(p.relative_to(ROOT)):digest(p) for p in inputs},
        files={k+'.csv':digest(LIVE/(k+'.csv')) for k in tables},trials={k:vars(v) for k,v in TRIALS.items()},
        examples=EXAMPLES))
    for s in sites:
        print(s['ref'],s['ground_vias_8x8'],'neighboring ground holes, closest edge',s['nearest_ground_drill_mm'],'mm')
    for r in deposits:
        if r['ref']=='U701' and r['foil_um'] in (100,125,127):
            if r['vs_example_pct']!='':
                print(r['drawing'],r['foil_um'],'µm',r['board_mm3'],'mm³',r['vs_example_pct'],'%')


if __name__=='__main__':
    run()
