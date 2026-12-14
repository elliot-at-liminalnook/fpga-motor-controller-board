"""Companion opposing-net screen for non-TI parts not covered in adjacent.py.

No stamped-lead precision inferred from pad pitch or solder-pattern dimensions.
Explicitly label drawing projections, half-body tests and hole constraints.
"""
from collections import Counter
from pathlib import Path
import math

from adjacent import Box,band,rectangle,TRIAL,SOCKET
from inventory import BOARD,ROOT,write,digest,table
from part_evidence import LIVE,need,sets,read,verify_sha
from jack_fit import holes
from header_fit import nominal,SIZES

TOLL='IPT067N20NM6ATMA1'
SHUNT='CSS2H-2512R-L500F'
JACK='7499010121A'
TOP='Case dimensions incl. maximum metal. Contact angles, wetting and true positions unverified.'
HALF='Each end could occupy its entire half of the manufacturer envelope. Confirm no over-center projection.'
SPLIT='Sense pickup joins the adjacent power pad. The two are one contact in this test. '+HALF
THRU='Conditional upon insertion. Compare a pin filling the entire finished bore. Ignore bottom solder.'
JST='Assume up to twice the signal or anchor width drawn by JST. No guaranteed maximum width.'
TWINS={'25LC256-I/SN':(6.,6.,.51,1.27),'2EDN8534FXTMA1':(5.81,6.20,.49,1.09)}
TWO={'SRP1265A-330M','SRR1208-680YL','SRP7028A-6R8M','SRP4020TA-R47M','B57330V2103F260',
     'D1WEL1206MR330F-T5','BAT54H,115','BAV21WS-E3-08','B40910A0107M100','BLM21PG221SN1D',SHUNT,
     *['ERJ-P08'+q+'V' for q in ('F1200','F1211','F39R0','J2R0')]}


def boxes(code,spec):
    if code==JACK:
        # Move the printed top-view coordinates to the board library origin,
        # mapping the two clips separately despite common electrical pin SH.
        for pin,x,y,d,kind in holes():
            if pin:
                label=pin if pin!='SH' else ('SH1' if x>0 else 'SH2')
                u,v=y+8.89,4.445-x
                yield label,Box(u-d/2,v-d/2,u+d/2,v+d/2),'',THRU
    elif code in SIZES:
        for pin,(x,y,w,h) in nominal(SIZES[code]):
            r=.20
            lo,hi=(-2.50,-.30) if pin.startswith('M') else (1.70,2.50)
            yield pin,Box(x-r,lo,x+r,hi),'xy',JST
    elif code in TWO:
        a,b,_=spec['envelope_mm']
        need(spec['center_offset_mm']==[0.,0.],'Two terminal datum '+code)
        for pin,sign in enumerate([-1,1],1):
            yield str(pin),band('x',sign,0.,b,0.,a*.5),'',SPLIT if code==SHUNT else HALF
    elif code in TWINS:
        minimum,maximum,width,length=TWINS[code]
        for i in range(1,9):
            y=(min(i,9-i)-2.5)*1.27
            yield str(i),band('x',-1 if i<5 else 1,y,width,.5*minimum-length,.5*maximum),'y',TOP
    elif code=='BZX84C12LT1G':
        # e/2 varies from .89 to 1.02 in the centered interpretation.
        for i,y in enumerate([-.955,.955,0.],1):
            yield str(i),band('x',-1 if i<3 else 1,y,.63 if i<3 else .50,.50,1.32),'y',TOP
    elif code=='SIT1602BI-22-33E-25.000000D':
        # SiT1602B p11, rotated top view. Assume reference L1 = .10.
        # Enlarge each 1.0 x .9 footprint by .05 on every edge.
        for i,(x,y) in enumerate(((-1,1),(1,1),(1,-1),(-1,-1)),1):
            yield str(i),band('y',y,1.05*x,1.10,.2,1.20),'xy','SiTime p11 reference L1, ±.05 allowance.'
    elif code==TOLL:
        # Infineon p10. Include entire tab to H2 (7.15 nominal with
        # an extra .10), all toe metal through 2.10, and all eight
        # leads individually. Source and drain are contiguous groups.
        for i in range(1,9):
            yield str(i),band('x',-1,(i-4.5)*1.2,.90,5.74-2.10,5.94),'y',TOP
        yield '9',Box(5.74-7.25,-5.05,5.94,5.05),'xy','Infineon p10. H2 enlarged .10, full width.'
    elif code=='V10P10-M3/86A':
        for i,y in enumerate((-1.065,1.065),1):
            yield str(i),band('y',-1,y,1.35,3.175-1.24,3.325),'x',TOP
        yield '3',Box(-2.375,3.175-4.80,2.375,3.325),'xy','Vishay p4 tab. Include both side reliefs.'
    else:
        raise ValueError('Physical projection missing '+code)


def lands(p):
    copper={}
    code=p['mpn']
    for t in p['pads']:
        if not t['pin'] or 'F.Cu' not in t['layers']:
            continue
        key=t['pin']
        if key=='SH' and code==JACK:
            key='SH1' if t['xywh'][1]<0. else 'SH2'
        need(key not in copper,'Duplicate copper')
        copper[key]=t
    for t in p['pads']:
        if 'F.Cu' in t['layers'] and not t['pin']:
            need(code==JACK and t['drill']==[3.25,3.25],'Unassigned conductor')
    targets=[(pin,'copper',rectangle(t)) for pin,t in copper.items()]
    coverage=Counter()
    for cell in p['pads']:
        if 'F.Paste' not in cell['layers']:
            continue
        x,y=cell['xywh'][:2]
        need(cell['paste_margin_mm']==[0.,0.],'Unexpected aperture margin')
        owner,=[k for k,layer,r in targets if layer=='copper' and r.left<x<r.right and r.top<y<r.bottom]
        need(not cell['pin'] or cell['pin']==owner,'Aperture owner mismatch')
        targets.append((owner,'paste',rectangle(cell)))
        coverage[owner]+=1
    count=Counter({key:1 for key in copper})
    if code==TOLL:
        count['9']=42
    if code=='V10P10-M3/86A':
        count['3']=9
    if code==SHUNT:
        del count['3'],count['4']
    if code==JACK or p['dnp']:
        count.clear()
    need(count==coverage,'Missing opening '+p['ref'])
    return copper,targets


def distances(part,spec):
    code=part['mpn']
    need(part['dnp']==(part['ref']=='R2304') and part['side']=='top','Variant '+part['ref'])
    copper,targets=lands(part)
    projected=list(boxes(code,spec))
    group={k:k for k in copper}
    if code==SHUNT:
        group.update({'3':'1','4':'2'})
        for key in ('3','4'):
            need(rectangle(copper[key]).distance(rectangle(copper[group[key]]))==0.,
                 'Sense copper detached')
    sets(set(group.values()),[k[0] for k in projected],'Terminal projection')
    for pin,rect,axes,note in projected:
        own=rectangle(copper[pin])
        need(rect.distance(own)==0.,'Lead placement '+part['ref']+' '+pin)
        if code==JACK:
            x,y=copper[pin]['xywh'][:2]
            need(math.dist((x,y),((rect.left+rect.right)/2,(rect.top+rect.bottom)/2))<1.e-6 and
                 abs(copper[pin]['drill'][0]-rect.right+rect.left)<1.e-6,'Hole map')
        net=copper[pin]['net']
        candidates=[(k,l,r) for k,l,r in targets if group[k]!=pin and copper[k]['net']!=net]
        need(candidates,'No opponent '+part['ref'])
        for trial,c in TRIAL.items():
            if code==JACK:
                # Once seated the lead is in the hole. Its center follows
                # drill registration, not a placement corner.
                a=rect.grow(c.edge,c.edge)
            else:
                a=rect.grow(c.lead if 'x' in axes else 0.,c.lead if 'y' in axes else 0.).spin(c.yaw)
            gap,k,g=min((a.distance(b.grow(c.edge,c.edge))-c.radius if layer=='copper'
                         else a.distance(b)-c.radius-c.paste,key,layer) for key,layer,b in candidates)
            yield dict(ref=part['ref'],mpn=code,pin=pin,net=net,package=spec['package'],trial=trial,
                       gap_mm=gap,layer=g,other_pin=k,other_net=copper[k]['net'],flag=gap<=1.e-9,
                       targets=len(candidates),basis=('DNP, copper only. ' if part['dnp'] else '')+note,
                       includes=' '.join(q for q,j in group.items() if j==pin))


def all_rows(board,other):
    for ref,p in sorted(board.items()):
        if p['mpn'] in other and p['mpn']!=SOCKET:
            yield from distances(p,other[p['mpn']])


def run():
    doc=read(LIVE/'devices.json')
    rev=digest(BOARD)
    need(doc['board_sha256']==rev,'Board changed')
    board=read(LIVE/'board.json')
    other=doc['devices']
    files=[Path(__file__).resolve(),BOARD,LIVE/'board.json',LIVE/'devices.json',
           *[Path(__file__).with_name(x+'.py') for x in ('adjacent','jack_fit','header_fit','devices')]]
    for code,item in other.items():
        if code!=SOCKET:
            data=doc['files'][item['sources'][0]]
            f=ROOT/data['path']
            verify_sha(f,data['sha256'])
            files.append(f)
    result=list(all_rows(board,other))
    sets(set(other)-{SOCKET},{r['mpn'] for r in result},'Physical terminal uses')
    coverage=Counter(v['trial'] for v in result)
    flagged=Counter(v['trial'] for v in result if v['flag'])
    for trial in coverage:
        group=[r for r in result if r['trial']==trial]
        print(trial,len(group),sum(len(q['includes'].split()) for q in group),
             min(q['gap_mm'] for q in group),flagged[trial],Counter(q['mpn'] for q in group if q['flag']))
    path=LIVE/'adjacent-other.csv'
    table(path,result)
    write(LIVE/'adjacent-other.json',dict(board_sha256=rev,inputs={str(f.relative_to(ROOT)):digest(f)
               for f in sorted(set(files))},files={path.name:digest(path)},pins=coverage,flags=flagged,
               scope='Other 26 order codes. Within-footprint projections. Explicit conditional envelopes.'))


if __name__=='__main__':
    run()
