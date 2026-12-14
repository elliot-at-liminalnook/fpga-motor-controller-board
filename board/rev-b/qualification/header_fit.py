"""Check JST's top-entry drawing independently of the KiCad courtyard.

Use the dimension arrows for the board pattern and overall height. Use the
dashed figure at p2 only to set up sensitivity comparisons. It does not
supply a tolerance or true position for individual solder tails.
"""
from collections import Counter
from pathlib import Path
import math
import shutil
import subprocess
import xml.etree.ElementTree as ET

from inventory import ROOT,BOARD,OUT,digest,table,write,rows
from part_evidence import read,need,sets,verify_sha
from alignment import TRIALS,Strip,assess,extents

DOC=ROOT/'docs/datasheets/jst_gh.pdf'
HASH='b1dcb317b6b9a4fbbedd2dbf42c64c95306a252d23de8933b85fcf161240b722'
# JST eGH p3, top-entry header. A spans the outer circuits. B is the body width.
WIDTHS={4:(3.75,8.25),6:(6.25,10.75),8:(8.75,13.25),12:(13.75,18.25)}
SIZES={f'BM{n:02d}B-GHS-TBT(LF)(SN)':n for n in WIDTHS}


def boxes(path):
    """Extract bounding boxes for the nine dashed subpaths in the p2 illustration."""
    data=path.attrib['d'].strip().split('M ')
    items=[]
    for segment in data[1:]:
        coords=segment.split(' L ')
        if len(coords)!=4:
            return None
        pts=[list(map(float,v.split())) for v in coords]
        x,y=zip(*pts,strict=True)
        items.append((min(x),min(y),max(x),max(y)))
    return items


def read_figure(svg):
    candidates=[]
    for p in ET.fromstring(svg).iter():
        if p.attrib.get('stroke-dasharray') and p.attrib.get('d','').count('M ')==9:
            group=boxes(p)
            if group and max(q[2] for q in group)<250.:
                candidates.append(group)
    need(len(candidates)==1,'Identify the JST GH top-entry p2 dashed outline')
    a=candidates[0]
    center=lambda r:(r[0]+r[2])*.5
    signal=sorted(a[:5])
    anchors=sorted([a[5],a[8]])
    outline=[a[6],a[7]]
    # The break in the illustrated row removes an arbitrary number of pins.
    # Calibrate on a single 1.25 mm pitch. Do not measure span B across it.
    pitch=center(signal[-1])-center(signal[-2])
    scale=pitch/1.25
    floor=min(r[1] for r in outline)
    span=(max(r[3] for r in outline)-floor)/scale
    widths=lambda rows:[(r[2]-r[0])/scale for r in rows]
    depth=lambda rows:[(r[3]-r[1])/scale for r in rows]
    delta=[abs(center(anchors[j])-center(signal[j]))/scale for j in (0,-1)]
    # Use the 0.30 mm reference and half 5.60 mm height to place the body.
    def end(r,axis):
        return (r[axis]-floor)/scale-2.50
    values=[span,*widths(signal+anchors),*depth(signal),*depth(anchors),*delta,
            *[end(r,1) for r in signal],*[end(r,3) for r in anchors]]
    targets=[4.25]+[.20]*7+[.75]*5+[2.20]*2+[1.85]*2+[1.75]*5+[-.30]*2
    error=max(abs(real-goal) for real,goal in zip(values,targets,strict=True))
    need(error<.003,'Unexpected distortion, reassess the drawing by eye')
    return dict(pitch_in_drawing_units=pitch,units_per_mm=scale,body_depth_mm=span,
                signal_width_mm=widths(signal),anchor_width_mm=widths(anchors),
                signal_depth_mm=depth(signal),anchor_depth_mm=depth(anchors),
                outer_signal_to_anchor_mm=delta,max_difference_to_rounded_mm=error)


def nominal(n):
    span,width=WIDTHS[n]
    need(abs(span-1.25*(n-1))<1.e-10 and width==span+4.5,'JST GH p3')
    for i in range(1,n+1):
        yield str(i),(-span/2+1.25*(i-1),1.95,.60,1.70)
    for sign,key in [(-1,'M1'),(1,'M2')]:
        yield key,(sign*(span/2+1.85),-1.40,1.,2.80)


def contact(pin,x,mode):
    # Use the smaller of 0.75 mm drawn and 0.70 mm projection at p3.
    # Bracket an electrically effective patch restricted to half width
    # and half depth. Both are assumptions, neither a maker guarantee.
    need(mode in ('illustrative','half'),'Unknown width comparison')
    w=.20 if mode=='illustrative' else .10
    anchor=pin.startswith('M')
    y=-1.40 if anchor else 2.10
    d=(2.20 if anchor else .70)*w/.20
    return Strip('anchor' if anchor else 'signal',(x+w/2,),(y+d/2,),w,d,lead_axis='xy')


def inspect(p,body):
    n=SIZES[p['mpn']]
    need(body['mpn']==p['mpn'] and p['deg'] in (0.,180.) and p['side']=='top' and not p['dnp'],
         'Check header orientation')
    sign=1. if p['deg']==0 else -1.
    expect=(p['x'],p['y']-.025*sign,WIDTHS[n][1],4.95,7.30)
    need(math.dist(expect,[float(body[k]) for k in ('x','y','w','h','dz')])<1.e-6,
         'JST header envelope or mated height changed')
    contacts={r['pin']:r for r in p['pads']}
    need(len(contacts)==len(p['pads'])==n+2,'Lost JST terminal')
    for pin,t in nominal(n):
        pad=contacts[pin]
        x,y=t[:2]
        u=p['x']+x*sign
        v=p['y']+y*sign
        need(math.dist(pad['xywh'],t)<1.e-6 and
             math.dist([u,v],[pad['x'],pad['y']])<1.e-6,'JST mounting view or pin order')
        for typ in ('illustrative','half'):
            q=contact(pin,x,typ)
            for key,process in TRIALS.items():
                exposed=assess(p,pad,q,process)
                printed=assess(p,pad,q,process,paste=True)
                a,b,dx,dy=extents(p,pad,process,True)
                lateral=max(0.,2.*(process.radius+dx+process.lead-a))
                yield dict(ref=p['ref'],mpn=p['mpn'],pin=pin,net=pad['net'],kind=q.label,
                    case=typ,trial=key,x_mm=u,y_mm=v,terminal_x_mm=u,
                    terminal_y_mm=p['y']+sign*(q.ends_y[0]-q.h*.5),width_mm=q.w,depth_mm=q.h,
                    exposed_mm2=exposed['area_mm2'],printed_mm2=printed['area_mm2'],
                    printed_width_mm=printed['x_mm'],printed_depth_mm=printed['y_mm'],
                    require_width_above_mm=lateral,margin_mm=printed['remaining_shift_mm'])


def run(folder):
    verify_sha(DOC,HASH)
    poppler=Path(shutil.which('pdftocairo')).resolve()
    files=[BOARD,DOC,Path(__file__).resolve(),Path(__file__).with_name('alignment.py').resolve(),
           Path(__file__).with_name('terminal_shapes.py').resolve(),folder/'board.json',
           folder/'reconciliation.json',folder/'body-clearance.csv']
    hashes={str(p.relative_to(ROOT)):digest(p) for p in files}
    svg=subprocess.check_output([str(poppler),'-svg','-f','2','-l','2',str(DOC),'-'])
    estimate=read_figure(svg)
    board=read(folder/'board.json')
    bodies={r['id']:r for r in rows(folder/'body-clearance.csv')}
    need(read(folder/'reconciliation.json')['board_sha256']==digest(BOARD),'Board changed')
    actual={k:v for k,v in board.items() if v['mpn'] in SIZES}
    need(Counter(SIZES[v['mpn']] for v in actual.values())=={4:2,6:1,8:5,12:2},'JST population changed')
    data=[v for k,t in sorted(actual.items()) for v in inspect(t,bodies[k])]
    need(len(data)==98*8,'Incomplete header comparison')
    for typ in ['illustrative','half']:
        for tag in TRIALS:
            section=[v for v in data if v['case']==typ and v['trial']==tag]
            narrow=min(section,key=lambda q:q['printed_width_mm'])
            print(typ,tag,'least width mm',narrow['printed_width_mm'],narrow['ref'],narrow['pin'],
                  'zero bounds',sum(q['printed_mm2']==0. for q in section),
                  'required width mm',max(q['require_width_above_mm'] for q in section))
    need(hashes=={str(p.relative_to(ROOT)):digest(p) for p in files},'Inputs changed')
    table(folder/'headers.csv',data)
    write(folder/'headers.json',dict(board_sha256=digest(BOARD),inputs=hashes,files={'headers.csv':digest(folder/'headers.csv')},
        tools={'pdftocairo':digest(poppler)},source_page='JST GH p2 mounting view and p3 top-entry dimensions',
        assumptions='Dashed outlines are illustrations only. True terminal width, tolerance and soldered height unverified.',
        count=len(actual),mated_reference_mm=7.30,header_height_mm=4.05,measurements=estimate))


if __name__=='__main__':
    run(OUT/'live')
