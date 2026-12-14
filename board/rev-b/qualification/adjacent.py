"""Can a terminal reach a DIFFERENT net within one component footprint?

Worst external projection from the manufacturer figures, independently of
which lands were drawn. Check all other registered pads and paste openings.
This is a geometric sensitivity test, not a prediction of solder bridging.
All lengths and offsets are in mm. Use a top assembly view with local Y down.
"""
from collections import Counter,defaultdict
from dataclasses import dataclass,replace
import math
from pathlib import Path

from inventory import BOARD,ROOT,digest,table,write
from part_evidence import LIVE,need,sets,verify_sha,read
from alignment import TRIALS,SOCKET
from socket_seating import TRACES
from ti import OUTLINES,THERMAL

# Hirose maximum leaf width 0.12 + 0.02, end span 3.38 ± 0.20,
# projection 0.30 ± 0.08, B = 11.6, pin pitch 0.40. Lead errors in the
# process trials are assumptions, not promises from the pitch callout.
TRIAL={**TRIALS,'adjusted':TRACES['adjusted'],'local20':replace(TRACES['adjusted'],radius=.020)}
SOCKET_PROCESS={**TRIAL,**TRACES}


@dataclass(frozen=True)
class Box:
    left:float
    top:float
    right:float
    bottom:float

    def __post_init__(self):
        need(self.left<self.right and self.top<self.bottom,'Invalid terminal or target box')

    def grow(self,x,y):
        return Box(self.left-x,self.top-y,self.right+x,self.bottom+y)

    def spin(self,angle):
        # Bound both signs of rotation including intermediate angles.
        need(0.<=angle<45.,'Pose error, degrees')
        s=math.sin(math.radians(angle))
        k=1.-math.cos(math.radians(angle))
        u=max(abs(self.left),abs(self.right))
        v=max(abs(self.top),abs(self.bottom))
        return self.grow(u*k+v*s,v*k+u*s)

    def distance(self,b):
        return math.hypot(max(0.,self.left-b.right,b.left-self.right),
                          max(0.,self.top-b.bottom,b.top-self.bottom))


def rectangle(p):
    x,y,w,h=p['xywh']
    return Box(x-w/2.,y-h/2.,x+w/2.,y+h/2.)


def band(axis,sign,y,w,stub,reach):
    need(axis in 'xy' and sign in (-1,1) and reach>stub and w>0.,'Terminal range')
    a,b=sorted((sign*stub,sign*reach))
    c,d=y-w*.5,y+w*.5
    return Box(a,c,b,d) if axis=='x' else Box(c,a,d,b)


def lead(package,pin,count,chip):
    if package=='chip':
        # Maximum band at minimum body length, even if not supplied in
        # combination. Passive shifts occur with the body.
        dim=chip['dims_mm']
        d=dim.get('B2',dim.get('B'))[1]
        return band('x',-1 if pin==1 else 1,0.,dim['W'][1],.5*dim['L'][0]-d,.5*dim['L'][1]),''
    if package==SOCKET:
        return band('y',-1 if pin%2 else 1,((pin-1)//2-14.5)*.4,.14,1.59-.38,1.79),'x'
    span,_,_,_,pitch,b,l=OUTLINES[package]
    if package in THERMAL:
        if pin==count:
            w,h=[d[1]*.5 for d in THERMAL[package]]
            return Box(-w,-h,w,h),'xy'
        count-=1
    x=span[0]*.5-l[1]
    high=span[1]*.5
    width=b[1]
    axis='x'
    if package in ('RMQ0024A','RTE0016C'):
        side,j=divmod(pin-1,count//4)
        axis,sign=(('x',-1),('y',1),('x',1),('y',-1))[side]
        if package=='RMQ0024A':
            if j==5:
                # The 0.05 recess in 4221088/B is typical. Include
                # depths through .30 inward of both the outer and inset edge.
                sx,sy=((-1,1),(1,1),(1,-1),(-1,-1))[side]
                a,b=sorted((sx*(x-.05),sx*high))
                c,d=sorted((sy*(x-.05),sy*high))
                return Box(a,c,b,d),'xy'
            tangent=(-.9,-.5,0.,.5,.9)[j]
            if j==2:
                width=.45
        else:
            tangent=(j-1.5)*pitch
        if side>=2:
            tangent=-tangent
    elif count==3:
        sign=-1 if pin<3 else 1
        tangent=(-.5*pitch,.5*pitch,0.)[pin-1]
    else:
        sign=-1 if pin<=count//2 else 1
        tangent=(min(pin,count+1-pin)-(count//2+1)/2.)*pitch
        if package=='DQA0010A' and pin in (3,8):
            width=.45
            # 4220328/A p28 depicts optional extension on center
            # ground. Cover the entire space between the two grounds.
            x=-span[1]*.5
    return band(axis,sign,tangent,width,x,high),'y' if axis=='x' else 'x'


def pads(part):
    metal={int(p['pin']):p for p in part['pads'] if 'F.Cu' in p['layers']}
    need(sum('F.Cu' in p['layers'] for p in part['pads'])==len(metal) and
         set(metal)==set(range(1,len(metal)+1)),'One copper pad per terminal')
    stencil={}
    for t in part['pads']:
        if 'F.Paste' not in t['layers']:
            continue
        need(t['paste_margin_mm']==[0.,0.] and t['shape'] in ('RECT','ROUNDRECT'),'Unmodeled aperture')
        x,y=t['xywh'][:2]
        n,=[i for i,k in metal.items() if math.dist((x,y),k['xywh'][:2])<1.e-7]
        need(n not in stencil,'Split aperture')
        stencil[n]=t
    sets(stencil,[] if part['dnp'] else metal,'Expected paste count')
    return metal,stencil


def distances(ref,part,package,chip):
    copper,stencil=pads(part)
    trials=SOCKET_PROCESS if package==SOCKET else TRIAL
    targets=[(i,'copper',rectangle(p)) for i,p in copper.items()]+[
             (i,'paste',rectangle(p)) for i,p in stencil.items()]
    for k,pad in copper.items():
        area,axes=lead(package,k,len(copper),chip)
        own=rectangle(pad)
        need(area.distance(own)<1.e-8,'Lead not projected onto intended pad '+ref+'.'+str(k))
        net=pad['net']
        others=[(i,layer,q) for i,layer,q in targets if i!=k and copper[i]['net']!=net]
        if not others:
            for trial in trials:
                yield dict(ref=ref,mpn=part['mpn'],pin=k,net=net,package=package,trial=trial,
                         gap_mm=None,layer='',other_pin=None,other_net='',flag=False,targets=0)
            continue
        for trial,c in trials.items():
            shape=area.grow(c.lead if 'x' in axes else 0.,c.lead if 'y' in axes else 0.).spin(c.yaw)
            # Independent lead placement radius, stencil displacement radius
            # or isotropic growth on both copper axes. Ignore mask clipping.
            margin,i,layer=min((shape.distance(q)-c.radius-c.paste if layer=='paste' else
                                 shape.distance(q.grow(c.edge,c.edge))-c.radius,i,layer)
                                 for i,layer,q in others)
            yield dict(ref=ref,mpn=part['mpn'],pin=k,net=net,package=package,trial=trial,
                         gap_mm=margin,layer=layer,other_pin=i,other_net=copper[i]['net'],
                         flag=margin<=1.e-9,targets=len(others))


def summarize(data):
    bins=defaultdict(list)
    for r in data:
        bins[r['ref'],r['trial']].append(r)
    for (ref,trial),group in sorted(bins.items()):
        considered=[q for q in group if q['targets']]
        first=min(considered,key=lambda q:q['gap_mm']) if considered else group[0]
        yield dict(ref=ref,mpn=first['mpn'],trial=trial,package=first['package'],pins=len(group),
                   evaluated=len(considered),flags=sum(q['flag'] for q in considered),
                   minimum_mm=first['gap_mm'],pin=first['pin'],net=first['net'],layer=first['layer'],
                   other_pin=first['other_pin'],other_net=first['other_net'])


def all_rows(board,ti,chips):
    for ref,part in sorted(board.items()):
        code=part['mpn']
        if code==SOCKET or code in ti or code in chips:
            kind=SOCKET if code==SOCKET else ti[code]['package'] if code in ti else 'chip'
            yield from distances(ref,part,kind,chips.get(code))


def run():
    pcb=digest(BOARD)
    board=read(LIVE/'board.json')
    ti=read(LIVE/'ti.json')
    chips=read(LIVE/'chip-sources.json')
    need(ti['board_sha256']==pcb and digest(BOARD)==read(LIVE/'reconciliation.json')['board_sha256'],'Mixed sources')
    ti=ti['devices']
    files=[Path(__file__).resolve(),BOARD,*[LIVE/q for q in
         ('chip-sources.json','ti.json','board.json','ti-outline.csv','reconciliation.json')],
         *[Path(__file__).with_name(x+'.py') for x in ('alignment','ti','socket_seating')]]
    for entry in [*[v['source'] for v in ti.values()],*chips.values(),
                  read(Path(__file__).with_name('step-sources.json'))['hirose']]:
        src=ROOT/entry['path']
        verify_sha(src,entry['sha256'])
        files.append(src)
    subjects=list(all_rows(board,ti,chips))
    cases=list(summarize(subjects))
    sets({k['mpn'] for k in cases},{*chips,*ti,SOCKET},'Order coverage')
    need(len(subjects)==len({(v['ref'],v['trial'],v['pin']) for v in subjects}),'Duplicate observations')
    evidence={}
    for key,m in [('adjacent-pins',subjects),('adjacent',cases)]:
        f=LIVE/(key+'.csv')
        table(f,m)
        evidence[f.name]=digest(f)
    counts=Counter(v['trial'] for v in subjects)
    flagged=Counter(v['trial'] for v in subjects if v['flag'])
    for key in counts:
        print(key,flagged[key],counts[key],Counter(q['package'] for q in subjects
                                              if q['trial']==key and q['flag']))
    write(LIVE/'adjacent.json',dict(board_sha256=pcb,inputs={str(f.relative_to(ROOT)):digest(f)
               for f in sorted(set(files))},files=evidence,pins=counts,flags=flagged,
               scope='Other-net within footprint. Rectangle envelopes only. No claim of bridging.'))


if __name__=='__main__':
    run()
