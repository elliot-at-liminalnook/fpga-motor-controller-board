"""Calculate overlap and other-net limits using lead-width-dependent positions.

Reference TI outline drawings. The reader uses datasheet callouts rather than
deriving tolerances from pad shape. Keep separately declared sensitivity
assumptions for corner, wide and heat contacts without a direct width frame.
Use mm throughout, including results of controlling inch conversions.
"""
from collections import Counter,defaultdict
from dataclasses import replace
import math
from pathlib import Path

from adjacent import BOARD,ROOT,LIVE,OUTLINES,THERMAL,TRIAL,Box,lead,pads,rectangle
from alignment import assess,ti_strip
from inventory import digest,table,write,rows
from outline_read import page_words,read_at,inches
from part_evidence import HERE,need,verify_sha,sets,read


# TI primary position zone at maximum material, keyed to drawing revision.
# Reference page location of the numerical callout. Position symbol and
# circled M verified visually. Do not treat the C/A/B datum letters as pins.
LIMIT={
 'D0008A':('4214825/C','330:360',0.254),
 'DBV0006A':('4214840/G','85:337',0.2),
 'DBZ0003A':('4214838/F','138:361',0.2),
 'DCK0003A':('4220745/F','114:343',0.1),
 'DCT0008A':('4220784/D','360:344',0.13),
 'DDA0008B':('4214849/B','330:328',0.25),
 'DDC0006A':('4214841/E','340:372',0.2),
 'DQA0010A':('4220328/A','319:568',0.1),
 'DRL0008A':('4224486/G','109:332',0.1),
 'DW0016B':('4221009/B','345:378',0.25),
 'DWV0008A':('4218796/A','355:305',0.25),
 'PW0008A':('4221848/A','352:324',0.1),
 'PW0014A':('4220202/B','355:364',0.1),
 'PW0016A':('4220204/B','355:371',0.1),
 'PW0020A':('4220206/A','355:392',0.1),
 'RMQ0024A':('4221088/B','344:577',0.1),
 'RTE0016C':('4219117/B','375:589',0.1),
 'RZE0008A':('4228328/A','319:552',0.1),
 'DWN0036A':('4225960/A','visual',.10),
}
TRIALS={k:TRIAL[k] for k in ('center','local20','tight','study','loose')}
R=0.050   # Assumed independent motion per axis for unframed pads ONLY.


def catalog(regular,ti):
    for code,r in sorted(regular.items()):
        pkg=r['package']
        drawing,pos,expected=LIMIT[pkg]
        if code=='LM5013DDAR':
            pos='336:325'
        need(drawing==r['drawing'] and pkg==ti[code]['package'],'Unknown drawing for '+code)
        path=ROOT/r['source']
        verify_sha(path,r['sha256'])
        words=page_words(path,int(r['pdf_page']))
        printed='0.1'
        if pos=='visual':
            need(code=='UCC14141QDWNRQ1' and not words,'Review DWN callout')
            value=.10
            units='mm'
        else:
            mark,=read_at(words,pos)
            printed=mark
            units='inch' if pkg=='D0008A' else 'mm'
            value=inches([mark])[0] if units=='inch' else float(mark)
            need(all(any(t==k and abs(y-float(pos.split(':')[1]))<2.
                         for t,_,y in words) for k in ('C','A','B')),'Datum check '+code)
            if pkg=='DQA0010A':
                special,=read_at(words,'324:513')
                need(float(special)==value,'Check wider contacts')
        need(value==expected,'Changed position on '+code)
        low,high=map(float,r['results_mm'].split())
        need(tuple(OUTLINES[pkg][5])==(low,high),'Lead width cross-check')
        yield dict(mpn=code,package=pkg,drawing=drawing,pdf_page=int(r['pdf_page']),sha256=r['sha256'],
                   source=r['source'],location_pt=pos,printed=printed,unit=units,position_mm=value,
                   min_width_mm=low,max_width_mm=high,
                   narrow_shift_mm=(value+high-low)/2.,max_width_shift_mm=value/2.,
                   full_band_mm=high+value)


def bonus(minimum,maximum,t,width):
    """One-dimensional side shift at a chosen (external) lead width."""
    need(0.<minimum<=width<=maximum and t>0.,'Invalid lead width or tolerance')
    return .5*(t+maximum-width)


def assumptions(pkg,k,count):
    # Assume a separate ±50 µm sensitivity for the four wide RMQ contacts,
    # the recessed corners and exposed metal with no attached position frame.
    if pkg in THERMAL and k==count:
        return 'assumed exposed contact'
    if pkg=='RMQ0024A' and k%6==0:
        return 'assumed recessed corner'
    if pkg=='RMQ0024A' and k%6==3:
        return 'assumed wide contact'
    return 'primary width frame'


def extremes(row,k,count):
    pkg=row['package']
    reason=assumptions(pkg,k,count)
    if reason!='primary width frame':
        return reason,None,None,R,R
    a,b=row['min_width_mm'],row['max_width_mm']
    if pkg=='DQA0010A' and k in (3,8):
        a,b=.35,.45
    t=row['position_mm']
    return reason,a,b,bonus(a,b,t,a),bonus(a,b,t,b)


def envelope(pkg,k,count,maximum):
    outer,axes=lead(pkg,k,count,None)
    if pkg=='RMQ0024A' and k%6==0:
        # TI 4221088/B depth starts at the BODY. No credit for reduced
        # outer reach due to the reference inset. Retain the other reading
        # in adjacent.py as an independent sensitivity case.
        distal=OUTLINES[pkg][0][1]*.5
        start=OUTLINES[pkg][0][0]*.5-OUTLINES[pkg][6][1]
        def side(low):
            return (-distal,-start) if low<0. else (start,distal)
        a,b=side(outer.left)
        c,d=side(outer.top)
        outer=Box(a,c,b,d)
    return outer.grow(maximum if 'x' in axes else 0.,maximum if 'y' in axes else 0.)


def candidates(land,stencil,k):
    net=land[k]['net']
    return [(i,name,rectangle(f[i])) for i in land if i!=k and land[i]['net']!=net
                       for name,f in (('metal',land),('stencil',stencil))]


def observations(part,spec):
    land,stencil=pads(part)
    pkg=spec['package']
    n=len(land)
    for k,pad in land.items():
        basis,a,b,inner_move,outer_move=extremes(spec,k,n)
        strip=ti_strip(pkg,k,n)
        ext=envelope(pkg,k,n,outer_move)
        others=candidates(land,stencil,k)
        need(bool(others),'Single net package')
        for name,t in TRIALS.items():
            trial=replace(t,lead=inner_move)
            own=assess(part,pad,strip,trial,True)
            shape=ext.spin(t.yaw)
            distance,other,layer=min((shape.distance(box)-t.paste if typ=='stencil'
                         else shape.distance(box.grow(t.edge,t.edge)),i,typ) for i,typ,box in others)
            clearance=distance-t.radius
            limit=min(own['placement_limit_mm'],distance)
            yield dict(ref=part['ref'],mpn=part['mpn'],package=pkg,pin=k,net=pad['net'],trial=name,
                       basis=basis,min_width_mm=a,max_width_mm=b,
                       at_min_width_mm=inner_move,at_max_width_mm=outer_move,
                       yaw_deg=t.yaw,translation_mm=t.radius,mask_mm=t.mask,print_mm=t.paste,edge_mm=t.edge,
                       overlap_x_mm=own['x_mm'],overlap_y_mm=own['y_mm'],overlap_mm2=own['area_mm2'],
                       own_radius_mm=own['placement_limit_mm'],neighbor_radius_mm=distance,
                       neighbor_pin=other,other_net=land[other]['net'],layer=layer,other_gap_mm=clearance,
                       joint_radius_mm=limit,own_open=own['area_mm2']<=1.e-12,other_open=clearance<=1.e-9)


def summarize(details):
    groups=defaultdict(list)
    for r in details:
        groups[r['ref'],r['trial']].append(r)
    for (ref,name),d in sorted(groups.items()):
        own=min(d,key=lambda r:r['own_radius_mm'])
        other=min(d,key=lambda r:r['neighbor_radius_mm'])
        need(sorted(i['pin'] for i in d)==list(range(1,len(d)+1)),'Lost a terminal on '+ref)
        yield dict(ref=ref,mpn=own['mpn'],package=own['package'],trial=name,pins=len(d),
                    own_open=sum(r['own_open'] for r in d),other_open=sum(r['other_open'] for r in d),
                    own_radius_mm=own['own_radius_mm'],own_pin=own['pin'],
                    other_radius_mm=other['neighbor_radius_mm'],other_pin=other['pin'],
                    neighbor=other['neighbor_pin'],layer=other['layer'],min_patch_mm2=min(i['overlap_mm2'] for i in d),
                    limiting_radius_mm=min(i['joint_radius_mm'] for i in d))


def run():
    rev=digest(BOARD)
    ti=read(LIVE/'ti.json')
    need(ti['board_sha256']==rev and read(LIVE/'ti-outline.json')['board_sha256']==rev,'Wrong board')
    regular={r['mpn']:r for r in rows(LIVE/'ti-outline.csv') if r['field']=='terminal_width_mm'}
    sets(regular,ti['devices'],'TI sources')
    notes=list(catalog(regular,ti['devices']))
    sets(LIMIT,{t['package'] for t in notes},'Drawing coverage')
    data={t['mpn']:t for t in notes}
    sites=[part for part in read(LIVE/'board.json').values() if part['mpn'] in regular]
    details=[r for part in sites for r in observations(part,data[part['mpn']])]
    summary=list(summarize(details))
    need(len(sites)==140 and len(summary)==len(TRIALS)*len(sites) and
         len(details)==len(TRIALS)*1681 and len(data)==37,'Reconcile TI population')
    inputs=[Path(__file__).resolve(),BOARD,*[HERE/(k+'.py') for k in
       ('adjacent','alignment','ti','terminal_shapes','outline_read','socket_seating')],
       *[LIVE/k for k in ('board.json','ti.json','ti-outline.csv','ti-outline.json')],
       *[ROOT/r['source'] for r in notes]]
    files={}
    for name,group in [('lead-frames',notes),('lead-positions',details),('lead-sites',summary)]:
        file=LIVE/(name+'.csv')
        table(file,group)
        files[file.name]=digest(file)
    write(LIVE/'lead-positions.json',dict(board_sha256=rev,
          inputs={str(p.relative_to(ROOT)):digest(p) for p in inputs},files=files,
          trials={k:vars(t) for k,t in TRIALS.items()},assumed_shift_mm=R,components=len(sites),
          scope='Maximum material position sensitivity for the main TI construction. No coplanarity, solder or assembly acceptance.'))
    print('Lead position',len(notes),len(sites),len(details),Counter(r['basis'] for r in details if r['trial']=='center'))
    for trial in TRIALS:
        d=[r for r in details if r['trial']==trial]
        print(trial,'own',Counter(r['package'] for r in d if r['own_open']),
                     'neighbor',Counter(r['package'] for r in d if r['other_open']))


if __name__=='__main__':
    run()
