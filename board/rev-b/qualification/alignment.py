"""Conditional geometric fit with placement error, board error and package spread.

Each terminal contains an assumed rectangular strip in the part coordinates.
Intersect it with an inner rectangle of the copper and opening. Treat paste
registration separately. Zero lower bound is inconclusive. It is not a forecast
of a missing joint. No process capability or minimum wetted area assumed.
"""
from collections import Counter
from dataclasses import dataclass
import json
import math
from inventory import BOARD,OUT,table,write,digest
from contact_checks import special
from terminal_shapes import Strip,longitudinal,additional,regions
from ti import OUTLINES,THERMAL,TI,checked_file


@dataclass(frozen=True)
class Process:
    radius:float
    yaw:float
    edge:float
    mask:float
    paste:float
    lead:float


# mm except for rotation in degrees. Offset of the lead relative to nominal
# package is a sensitivity setting. No inference of true position tolerance
# from three-view drawing dimensions or a surface mount machine specification.
TRIALS={'center':Process(0.,0.,0.,0.,0.,0.),
        'tight':Process(.025,.25,.010,.025,.020,.025),
        'study':Process(.050,.50,.020,.040,.030,.050),
        'loose':Process(.100,1.,.025,.050,.050,.050)}
SOCKET='DF40C-60DS-0.4V(51)'


def chip_strip(sheet,pin):
    dim=sheet['dims_mm']
    width=dim['W'][0]
    depth=dim['B2' if 'B2' in dim else 'B'][0]
    return Strip('end band',tuple(x/2. for x in dim['L']),(width/2.,),depth,width,
                 -1 if pin==1 else 1,1,'','Assume a full-width underside band at minimum B or B2.')


def ti_strip(package,pin,count):
    span,_,_,_,pitch,width,depth=OUTLINES[package]
    if package in THERMAL:
        if pin==count:
            w,h=(d[0] for d in THERMAL[package])
            # Check the inner half on chamfered or clipped centers.
            return Strip('exposed center',(w/4.,),(h/4.,),w/2.,h/2.,1,1,'xy',
                         'Central half in each direction. Fillets and voids excluded.')
        count-=1
    directions=(('x',-1),('y',1),('x',1),('y',-1))
    axis='x'
    leg=depth[0]
    size=width[0]
    note=''
    kind='formed lead'
    if package in ('RMQ0024A','RTE0016C'):
        side,j=divmod(pin-1,count//4)
        axis,sign=directions[side]
        if package=='RMQ0024A':
            # TI 4221088/B. The 0.05 corner inset is typical only.
            if j==5:
                ends=tuple(s/2.-.10 for s in span)
                return Strip('recessed corner',ends,ends,.05,.05,(-1,1,1,-1)[side],(1,1,-1,-1)[side],
                             'xy','Inner 50 µm square at nominal 50 µm recess. Rounded tip uncertain.')
            tangent=(-.9,-.5,0.,.5,.9)[j]
            if j==2:
                size=.35
            kind='flat contact'
        else:
            tangent=(j-1.5)*pitch
            leg-=width[1]/2.
            kind='round tip'
        if side>=2:
            tangent=-tangent
    elif count==3:
        sign=-1 if pin!=3 else 1
        tangent={1:-pitch/2.,2:pitch/2.,3:0.}[pin]
    else:
        sign=-1 if pin<=count//2 else 1
        tangent=(min(pin,count+1-pin)-(count//2+1)/2.)*pitch
        if package in ('DQA0010A','RZE0008A'):
            kind='round tip'
            if package=='DQA0010A' and pin in (3,8):
                size=.35
            leg-=width[1]/2.
    if kind=='round tip':
        note='Omit half the maximum narrow terminal width at the curved inner end.'
    return longitudinal(sign,tangent,tuple(i/2. for i in span),
                        leg,size,axis,kind,note)


def socket_strip(pin):
    # Hirose DF40 p8. Width 0.12 ±0.02. Span B=11.6 ±0.08 and
    # pitch 0.4 ±0.05. Tip reaches 3.38 ±0.2, inner body 2.88 ±0.2.
    # If both rows share the body datum, every span includes 1.54–1.59
    # on its own side. Use only this fixed strip, not the entire heel.
    x=((pin-1)//2-14.5)*.4
    return Strip('socket toe',(x+.05,), (1.59,),.10,.05,1,-1 if pin%2 else 1,
                 'x','Assume centered rows, 0.05 mm toe and the stated lead offset. Verify internal pitch, span and full heel.')


def extents(part,pad,process,also_paste):
    x,y,w,h=pad['xywh']
    def region(p,loss):
        if p['shape'] not in ('RECT','ROUNDRECT'):
            raise ValueError('Not a rectangular feature')
        # Inscribe a rectangle by moving both edges equally on a quarter circle.
        trim=loss+p['corner_mm']*(1.-math.sqrt(.5))
        return p['xywh'][2]/2.-trim,p['xywh'][3]/2.-trim
    def layer(name):
        q,=[p for p in part['pads'] if name in p['layers'] and
             math.dist(p['xywh'][:2],(x,y))<1.e-6]
        return q
    mask=layer('F.Mask')
    dims=[region(pad,process.edge),region(mask,process.mask-mask['mask_margin_mm'])]
    if also_paste:
        aperture=layer('F.Paste')
        if aperture['paste_margin_mm']!=[0.,0.]:
            raise ValueError('Review changed stencil reductions')
        dims.append(region(aperture,process.paste))
    a,b=(min(m) for m in zip(*dims,strict=True))
    if min(a,b)<=0. or min(w,h)<=0.:
        raise ValueError('Empty pad center')
    # An axis-aligned rectangle with these half dimensions stays inside
    # every rotated copy for the specified yaw. Cover the center motion
    # about the package datum separately, with independent projections.
    turn=math.radians(process.yaw)
    s,c=math.sin(turn),1.-math.cos(turn)
    r=a-b*s
    t=b-a*s
    if min(r,t)<=0.:
        raise ValueError('Rotation beyond this calculation')
    return r,t,abs(x)*c+abs(y)*s,abs(y)*c+abs(x)*s


def intersects(center,r,delta,ends,depth):
    # For each endpoint the 1-D interval overlap before clipping at zero is
    # concave in displacement. Evaluate both extremes of each variable.
    if min(r,depth)<=0. or delta<0.:
        raise ValueError('Nonpositive span or negative motion')
    need=min(min(hi-(center-r),center+r-(hi-depth)) for hi in ends)
    return max(0.,min(2*r,depth,need-delta)),need-delta


def assess(part,pad,strip,process,paste=False):
    x,y=pad['xywh'][:2]
    a,b,dx,dy=extents(part,pad,process,paste)
    sx=process.radius+dx+process.lead*('x' in strip.lead_axis)
    sy=process.radius+dy+process.lead*('y' in strip.lead_axis)
    u,e=intersects(strip.sign_x*x,a,sx,strip.ends_x,strip.w)
    v,f=intersects(strip.sign_y*y,b,sy,strip.ends_y,strip.h)
    return dict(x_mm=u,y_mm=v,area_mm2=u*v,
                remaining_shift_mm=min(e,f),placement_limit_mm=min(e,f)+process.radius)


def complex_fit(part,pad,strip,process,paste=False):
    """A lower bound for one mask or paste window, never their summed area."""
    fits=[]
    for x0,y0,x1,y1 in regions(part,pad,process,paste):
        x,y,a,b=(x0+x1)/2,(y0+y1)/2,(x1-x0)/2,(y1-y0)/2
        turn=math.radians(process.yaw)
        s,c=math.sin(turn),1.-math.cos(turn)
        if min(a-b*s,b-a*s)<=0.:
            continue
        sx=process.radius+abs(x)*c+abs(y)*s+process.lead*('x' in strip.lead_axis)
        sy=process.radius+abs(y)*c+abs(x)*s+process.lead*('y' in strip.lead_axis)
        u,e=intersects(strip.sign_x*x,a-b*s,sx,strip.ends_x,strip.w)
        v,f=intersects(strip.sign_y*y,b-a*s,sy,strip.ends_y,strip.h)
        fits.append(dict(x_mm=u,y_mm=v,area_mm2=u*v,
                         remaining_shift_mm=min(e,f),placement_limit_mm=min(e,f)+process.radius))
    if not fits:
        raise ValueError('No opening at '+part['ref']+' pin '+pad['pin'])
    return max(fits,key=lambda r:(r['area_mm2'],r['remaining_shift_mm']))


def run(folder):
    def read(name):
        return json.loads((folder/(name+'.json')).read_text())
    board=read('board')
    inv=read('reconciliation')
    primary=read('ti')
    components=read('devices')
    chips=read('chip-sources')
    sha=digest(BOARD)
    if any(d['board_sha256']!=sha for d in (inv,primary,components)) or inv['mismatches']:
        raise ValueError('Different board or incomplete inventory')
    for q in [*chips.values(),*[v['source'] for v in primary['devices'].values()],
              *components['files'].values()]:
        checked_file(q)
    by_code=Counter()
    details=[]
    unmatched=[]
    for ref,part in sorted(board.items()):
        code=part['mpn']
        if part['board_only'] or part['maker']=='PCB':
            continue
        pinset=[p for p in part['pads'] if p['pin']]
        for pad in pinset:
            n=pad['pin']
            evaluate=assess
            if code in chips:
                shape=chip_strip(chips[code],int(n))
            elif part['maker']==TI:
                shape=ti_strip(primary['devices'][code]['package'],int(n),len(pinset))
            elif code==SOCKET:
                shape=socket_strip(int(n))
            else:
                shape=additional(code,n)
                if isinstance(shape,str):
                    kind,check,action=special(part,pad,TRIALS)
                    unmatched.append(dict(ref=ref,mpn=code,pin=n,why=shape,kind=kind,
                           x_mm=pad['x'],y_mm=pad['y'],finding=check,action=action))
                    continue
                evaluate=complex_fit
            by_code[code]+=1
            for tag,model in TRIALS.items():
                result=evaluate(part,pad,shape,model)
                # No stencil for the optional resistor. Retain the copper.
                paste=evaluate(part,pad,shape,model,True) if not part['dnp'] else None
                details.append(dict(ref=ref,mpn=code,pin=n,use=part['function'],fit=not part['dnp'],
                       trial=tag,shape=shape.label,**{k:round(v,8) for k,v in result.items()},
                       stencil_mm2=None if paste is None else round(paste['area_mm2'],8),
                       stencil_shift_mm=None if paste is None else round(paste['remaining_shift_mm'],8),
                       note=shape.note))
    if sum(by_code.values())+len(unmatched)+len(inv['features'])!=inv['counts']['connected_or_named_pads']:
        raise ValueError('Lost a contact')
    if any(r['trial']=='center' and (r['area_mm2']<=0. or r['stencil_mm2']==0.) for r in details):
        raise ValueError('No centered rectangular overlap')
    table(folder/'terminal-fit.csv',details)
    table(folder/'terminal-skips.csv',unmatched)
    write(folder/'terminal-fit.json',dict(sha256=sha,trials={k:vars(v) for k,v in TRIALS.items()},
          by_code=by_code,unmodeled=len(unmatched),files={k:digest(folder/k) for k in
          ('terminal-fit.csv','terminal-skips.csv')},inputs={k:digest(folder/(k+'.json')) for k in
          ['board','reconciliation','chip-sources','ti','devices']}))
    print(len(by_code),'codes',sum(by_code.values()),'contacts',len(unmatched),'drawing only')
    for tag in TRIALS:
        group=[r for r in details if r['trial']==tag]
        for key in ('area_mm2','stencil_mm2'):
            d=Counter(r['mpn'] for r in group if r[key]==0.)
            print(tag,key,'inconclusive',sum(d.values()),d)
    return details


if __name__=='__main__':
    run(OUT/'live')
