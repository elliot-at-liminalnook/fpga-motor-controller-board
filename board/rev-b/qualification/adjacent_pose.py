"""Replay the other-net warnings with rigid shapes and whole-layer offsets."""
from collections import Counter
import math
from pathlib import Path

import shapely as sh
from shapely import affinity as move

from adjacent import TRIAL,OUTLINES,BOARD,ROOT,LIVE,pads,read,table,write,digest,verify_sha,need
from inventory import rows
from corner_fit import shape as corner

DWN='DWN0036A'
PHY='RMQ0024A'
ADC='RTE0016C'
DDA='DDA0008B'
TVS='DQA0010A'
BUCK='RZE0008A'


def land(p,d=0.,res=64):
    """Copper edge growth, or a single mask aperture at its printed expansion."""
    x,y,w,h=p['xywh']
    r=p['corner_mm']
    need(p['shape'] in ('RECT','ROUNDRECT') and 0.<=2*r<min(w,h),'Land outline')
    rect=sh.box(x-w/2+r,y-h/2+r,x+w/2-r,y+h/2-r)
    return rect.buffer(r+d,quad_segs=res) if r+d else rect


def metal(package,pin,reading,res):
    """Concrete dimensions at a selected allowed extreme, local component view."""
    span,_,_,_,pitch,width,length=OUTLINES[package]
    width=max(width)
    leg=max(length)
    reach=min(span)*.5
    if package==PHY or package==ADC:
        n=6 if package==PHY else 4
        side,j=divmod(pin-1,n)
        if package==PHY and j==5:
            sx,sy=((-1,1),(1,1),(1,-1),(-1,-1))[side]
            face=corner(2.9,.3,reading,.5,res)
            return move.scale(face,sx,sy,origin=(0.,0.)),'xy'
        sign=(-1,1,1,-1)[side]
        axis=side%2
        if package==PHY:
            tangent=(-.9,-.5,0.,.5,.9)[j]
            if j==2:
                width=.45
        else:
            tangent=(j-1.5)*pitch
        if side>=2:
            tangent=-tangent
    else:
        n={DWN:18,DDA:4,BUCK:4,TVS:5}[package]
        need(1<=pin<=n*2,'Unmodeled package terminal')
        sign=-1 if pin<=n else 1
        tangent=(min(pin,2*n+1-pin)-.5*(n+1))*pitch
        axis=0
        if package==DWN:
            reach=max(span)/2.
            leg=min(length)
        if package==TVS and pin in (3,8):
            width=.45
    a=reach-leg
    if package in (ADC,TVS,BUCK) and not (package==TVS and pin in (3,8)):
        if package==BUCK and pin==1:
            # One index corner is cut away in 4228328/A. Trim both
            # inner corners so only the common projection remains.
            w=width/2.
            t=min(w,.15)
            foot=sh.Polygon([(a,-w+t),(a+t,-w),(reach,-w),(reach,w),
                             (a+t,w),(a,w-t)]).buffer(0)
        else:
            foot=sh.Point(a+width*.5,0.).buffer(width*.5,quad_segs=res).union(
                sh.box(a+width*.5,-width*.5,reach,width*.5))
    else:
        foot=sh.box(a,-width*.5,reach,width*.5)
    if axis==0:
        return move.affine_transform(foot,[sign,0.,0.,1.,0.,tangent]),'y'
    return move.affine_transform(foot,[0.,1.,sign,0.,tangent,0.]),'x'


def pose(part,package,k,other,c,axis,reading,relative,res=64,*,geometry=False):
    """A whole component, one displaced contact and one rigid stencil."""
    copper,stencil=pads(part)
    p=copper[k]
    o=copper[other]
    need(p['net']!=o['net'],'Same-net trial')
    direct=math.copysign(1.,o['xywh'][axis]-p['xywh'][axis])
    dx,dy=(direct,0.) if axis==0 else (0.,direct)
    leaf,allowed=metal(package,k,reading,res)
    offset=c.lead if relative and 'xy'[axis] in allowed else 0.
    leaf=move.translate(leaf,dx*offset,dy*offset)
    def mask(g):
        if 'F.Mask' in g['layers']:
            aperture=g
        else:
            aperture,=[u for u in part['pads'] if 'F.Mask' in u['layers'] and u['xywh'][:2]==g['xywh'][:2]]
        return land(aperture,aperture['mask_margin_mm'],res)
    # Center mask in this pose. Copper increases on both targets. Stencil
    # moves as one sheet opposite the translation. Retain empty intersections.
    def surfaces(i):
        g=copper[i]
        exposed=land(g,c.edge,res).intersection(mask(g))
        aperture=move.translate(land(stencil[i],0.,res),-c.paste*dx,-c.paste*dy)
        return exposed,aperture,exposed.intersection(aperture)
    own=surfaces(k)
    adjacent=surfaces(other)
    for yaw in (-c.yaw,0.,c.yaw):
        strip=move.translate(move.rotate(leaf,yaw,origin=(0.,0.)),dx*c.radius,dy*c.radius)
        out=dict(pin=k,other_pin=other,net=p['net'],other_net=o['net'],reading=reading,
               direction='xy'[axis],sign=direct,yaw_deg=yaw,movement_mm=c.radius,extra_mm=offset,
               edge_mm=c.edge,paste_shift_mm=c.paste)
        for name,p1,p2 in zip(('land','paste','common'),own,adjacent,strict=True):
            out['own_'+name+'_mm2']=strip.intersection(p1).area
            out['other_'+name+'_mm2']=strip.intersection(p2).area
            out['gap_'+name+'_mm']=strip.distance(p2)
        if geometry:
            out['surfaces']=(strip,*own[:2],*adjacent[:2],strip.intersection(adjacent[2]))
        yield out


def selected(part,row,res):
    package=row['package']
    k,other=int(row['pin']),int(row['other_pin'])
    c=TRIAL[row['trial']]
    # Restrict the translation to the two layout axes. Choose unfavorable
    # positions for each pair. A separate direct pose is not simultaneous.
    readings=('edge','metal') if package==PHY and k%6==0 else ('edge',)
    for reading in readings:
        for offset in [False,True]:
            attempts=[out for axis in [0,1] for out in pose(part,package,k,other,c,axis,reading,offset,res)]
            for focus in ('common','land','paste'):
                event=max(attempts,key=lambda r:(r['other_'+focus+'_mm2'],-r['gap_'+focus+'_mm'],
                                                  r['own_'+focus+'_mm2']))
                yield dict(ref=row['ref'],mpn=row['mpn'],package=package,trial=row['trial'],
                           lead_shift=offset,objective=focus,**event)


def run():
    src=LIVE/'adjacent.json'
    base=read(src)
    rev=digest(BOARD)
    need(base['board_sha256']==rev,'Board changed')
    for name,h in base['inputs'].items():
        verify_sha(ROOT/name,h)
    for name,h in base['files'].items():
        verify_sha(LIVE/name,h)
    board=read(LIVE/'board.json')
    files=[src,LIVE/'adjacent-pins.csv',LIVE/'board.json',Path(__file__).resolve(),Path(__file__).with_name('corner_fit.py')]
    flags=[r for r in rows(LIVE/'adjacent-pins.csv') if r['flag']=='True']
    need(Counter(r['trial'] for r in flags)==base['flags'],'Missing warnings')
    results=[]
    again={}
    for r in flags:
        key=r['package'],r['pin'],r['other_pin'],r['trial']
        if key not in again:
            again[key]=list(selected(board[r['ref']],r,32))
        for event,control in zip(selected(board[r['ref']],r,96),again[key],strict=True):
            # Identical land patterns repeat at six isolated converters.
            need(all(event[k]==control[k] for k in ('trial','lead_shift','reading','objective','pin','other_pin')),
                 'Changing contact case')
            col='other_'+event['objective']+'_mm2'
            change=abs(event[col]-control[col])
            need(change<2.e-5,'Increase corner resolution')
            results.append(dict(**event,area_delta_mm2=change))
    f=LIVE/'adjacent-poses.csv'
    table(f,results)
    for focus in ('land','paste','common'):
        for shift in (False,True):
            found=[r for r in results if r['lead_shift']==shift and r['objective']==focus and
                        r['other_'+focus+'_mm2']>1.e-9 and r['own_'+focus+'_mm2']>1.e-9]
            print(focus,shift,len(found),Counter((r['package'],r['trial'],r['reading']) for r in found))
    write(LIVE/'adjacent-poses.json',dict(board_sha256=rev,inputs={str(f.relative_to(ROOT)):digest(f)
               for f in files},files={f.name:digest(f)},warnings=len(flags),observations=len(results),
               maximum_change_mm2=max(r['area_delta_mm2'] for r in results),
               scope='Sampled lead projections. Same component only. No reflow or actual short inferred.'))


if __name__=='__main__':
    run()
