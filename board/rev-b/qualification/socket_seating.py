"""Hirose EDC3-311352-00. Model the socket foot, feeder and rigid pair separately.

No assumed tolerance below is an assembly or mating specification.
All lengths in mm. Coordinates follow the assembled PCB, with Y down.
"""
from dataclasses import asdict,replace
import math
import subprocess

import shapely as sh
from shapely.affinity import rotate,translate
from alignment import TRIALS,Process
from inventory import BOARD,HERE,ROOT,table,write,digest
from part_evidence import read,need,verify_sha,LIVE
from socket_pattern import strips

# Compare the original study, with one local pitch offset per lead, to a
# tighter process that retains the same pitch uncertainty. A pitch tolerance
# on its own does NOT limit the location of each inner lead to this range.
TRACES={k:replace(v,lead=.05) for k,v in TRIALS.items() if k!='center'}
TRACES['adjusted']=Process(.030,.25,.010,.025,.015,.050)
INDEX=HERE/'step-sources.json'
FAMILY=HERE/'maker-sources.json'
BAND=.22  # 0.30 +/-0.08, Fig A-A, to the projected end. Includes a bevel.
BEVEL=.05 # estimated loss of flat length for the bound
MINW=.10


def observations(board):
    """Nominal geometry must match independent dimensions, including paste."""
    for ref,n,net,_ in strips(board):
        s=board[ref]
        p,=[v for v in s['pads'] if v['pin']==str(n)]
        a,=[v for v in s['pads'] if 'F.Paste' in v['layers'] and
            math.dist(v['xywh'][:2],p['xywh'][:2])<1.e-6]
        need(a['shape']=='RECT' and a['paste_margin_mm']==[0.,0.] and
             a['xywh'][2:]==[.18,.62] and math.dist((a['x'],a['y']),(p['x'],p['y']))<1e-6,
             'Socket opening '+ref)
        x,y=p['xywh'][:2]
        need(math.dist((x+s['x'],y+s['y']),(p['x'],p['y']))<1e-6,'Moving land datum')
        yield dict(ref=ref,pin=n,net=net,x=x,y=y,land=p['xywh'][2:],mask=p['mask_margin_mm'],
                   stencil=a['xywh'][2:])


def across(a,b,d):
    """Width shared by two intervals of half-widths a,b separated by <= d."""
    return max(0.,min(2*a,2*b,a+b-d))


def limits(p,c,bevel=BEVEL):
    """A sufficient patch for every pose, assuming the local error ceiling.

    The contact includes a rotated .10 x (.22 - bevel) inner rectangle.
    At the minimum and maximum span the midpoints of that strip differ
    by .20. Bound the excursion of the center, then inscribe a smaller
    axis-aligned patch inside the rotating strip. Erode land, stencil and
    mask separately by their respective process uncertainties.
    """
    need(0<=bevel<BAND and min(asdict(c).values())>=0. and c.yaw<=1.,'Invalid process range')
    a,b=MINW/2,(BAND-bevel)/2
    t=math.radians(c.yaw)
    s,v=math.sin(t),1.-math.cos(t)
    u,w=a-b*s,b-a*s
    y=[z-bevel-b for z in (3.18/2,3.58/2)]
    dx=abs(p['x'])*v+max(y)*s+c.lead
    dy=max(abs(h-abs(p['y'])) for h in y)+max(y)*v+(abs(p['x'])+c.lead)*s
    rect=[min(q/2-c.edge,q/2+p['mask']-c.mask) for q in p['land']]
    print_rect=[min(j,k/2-c.paste) for j,k in zip(rect,p['stencil'],strict=True)]
    need(min(*rect,*print_rect,u,w)>0.,'Empty geometric interval')
    def area(x,y):
        return across(x,u,dx+c.radius)*across(y,w,dy+c.radius)
    max_shift=min(print_rect[0]+u-dx,print_rect[1]+w-dy)
    return dict(copper_min_mm2=area(*rect),paste_min_mm2=area(*print_rect),
                positive_print_below_mm=max_shift,reserve_mm=max_shift-c.radius)


def place(p,tx,ty,degrees,span,lead,print_x,print_y,edge,bevel=BEVEL):
    """Direct polygon calculation, independent of the interval arithmetic."""
    x,y=p['x'],p['y']
    far=math.copysign(span/2-bevel,y)
    near=math.copysign(span/2-BAND,y)
    rect=sh.box(x+lead-MINW/2,min(near,far),x+lead+MINW/2,max(near,far))
    foot=translate(rotate(rect,degrees,origin=(0.,0.)),tx,ty)
    a,b=[q/2-edge for q in p['land']]
    land=sh.box(x-a,y-b,x+a,y+b)
    patch=foot.intersection(land)
    a,b=[q/2 for q in p['stencil']]
    m=sh.box(x+print_x-a,y+print_y-b,x+print_x+a,y+print_y+b)
    return dict(copper_mm2=patch.area,paste_mm2=patch.intersection(m).area,gap_mm=foot.distance(m))


def witness(positions,c,pin=52):
    """One pitch increases and the next decreases. Row span remains nominal."""
    item,=[p for p in positions if p['ref']=='J2501' and p['pin']==50]
    after,=[p for p in positions if p['ref']=='J2501' and p['pin']==52]
    need(item['net']=='MOD_3V3' and after['net']=='5V','Check both power inputs')
    need(pin in (50,52),'Only the power contacts')
    if pin==52:
        item=after
    out=[]
    for bevel in (0.,BEVEL):
        for span in (3.18,3.38,3.58):
            tx,angle,shift,st=c.radius,-c.yaw,c.lead,-c.paste
            result=place(item,tx,0.,angle,span,shift,st,0.,c.edge,bevel)
            out.append(dict(ref=item['ref'],pin=item['pin'],net=item['net'],span_mm=span,
                            placement_mm=tx,rotation_deg=angle,local_offset_mm=shift,
                            print_offset_mm=st,bevel_mm=bevel,**result))
    return out


def pairs(centering,yaw,sep_delta):
    """Relative center error after centering between sockets.

    With each socket and plug placed within radius r, the two placement
    difference vectors can differ by 4r. Mean centering splits this error
    between the sockets. A pure spacing mismatch still costs half at each.
    The two opposing connector rotations displace the edge by 2R sin(yaw).
    """
    need(min(centering,yaw,sep_delta)>=0. and yaw<=1.,'Unsupported alignment')
    rad=math.hypot((11.6+.08)/2,(3.38+.20)/2)
    mid=2*centering+sep_delta/2
    lateral=2*rad*math.sin(math.radians(yaw))
    return dict(center_each_mm=centering,yaw_each_deg=yaw,spacing_difference_mm=sep_delta,
                residual_center_mm=mid,rotation_bound_mm=lateral,total_bound_mm=mid+lateral,
                allowed_mm=None,release='unverified')


def generate(board):
    positions=list(observations(board))
    rows=[]
    for name,work in TRACES.items():
        for r in positions:
            rows.append(dict(trial=name,ref=r['ref'],pin=r['pin'],net=r['net'],**limits(r,work)))
    cases=[dict(trial=n,**row) for n in TRACES for pin in (50,52) for row in witness(positions,TRACES[n],pin)]
    pair=[pairs(r,y,delta) for r in (0.,.025,.05,.10) for y in (0.,.25,.50) for delta in (0.,.03,.10)]
    return {'foot-window':rows,'foot-witness':cases,'rigid-pair':pair}


def run(folder):
    datasheets=read(FAMILY)
    docs=[datasheets[k] for k in ('hirose_df40','som_52300_schematic','som_dxf')]+[read(INDEX)['hirose']]
    paths=[]
    for t in docs:
        src=ROOT/t['path']
        verify_sha(src,t['sha256'])
        paths.append(src)
    text=subprocess.check_output(['pdftotext','-f','5','-l','5','-layout',str(paths[1]),'-'],text=True)
    need(text.count('DF40C-60DP-04V51')==2,'Revisit Sipeed module connector choice')
    link=read(folder/'module-check.json')
    rev=digest(BOARD)
    need(link['dimensions_mm']==[19.05,13.97,1.7] and link['board_sha256']==rev and not link['errors'],
         'Module spacing evidence')
    parts=read(folder/'board.json')
    checks=generate(parts)
    files={}
    for k,matrix in checks.items():
        path=folder/(k+'.csv')
        table(path,matrix)
        files[path.name]=digest(path)
    need(len(checks['foot-window'])==len(TRACES)*120,'Socket population')
    for key in TRACES:
        rows=[r for r in checks['foot-window'] if r['trial']==key]
        print(key,'zero lower bounds',sum(not r['paste_min_mm2'] for r in rows),
              'min patch mm2',min(r['paste_min_mm2'] for r in rows),
              'min placement budget mm',min(r['positive_print_below_mm'] for r in rows))
    print('J2501.52 gap, nominal span, projected toe',
          [(r['trial'],r['gap_mm']) for r in checks['foot-witness'] if r['pin']==52 and r['bevel_mm']==0 and r['span_mm']==3.38])
    inputs=paths+[INDEX,FAMILY,folder/'module-check.json',folder/'board.json',HERE/'socket_pattern.py',
                  HERE/'alignment.py',HERE/'socket_seating.py']
    write(folder/'socket-seating.json',dict(board_sha256=rev,files=files,
          inputs={str(p.relative_to(ROOT)):digest(p) for p in inputs},
          profile={k:asdict(v) for k,v in TRACES.items()},projected_depth_mm=BAND,flat_loss_mm=BEVEL,
          partial='Transverse position assumed within 50 µm of center. No measured wetting or mating allowance.'))


if __name__=='__main__':
    run(LIVE)
