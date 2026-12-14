"""Read the flashed dimensions and openings in the extracted manufacturing ZIP.

Strict subset for KiCad's metric RS-274X output. Reject new drawing
constructs. Copper tracks/fills/vias remain the independent fab check's
responsibility. Parse all mask polygons, paste flashes and component holes.
"""
from collections import Counter,defaultdict
from dataclasses import dataclass
import math
import re

from part_evidence import need

PAD_ROLES=('SMDPad','ComponentPad')
FORMATS={
    'F_Cu':'Copper,L1,Top','B_Cu':'Copper,L6,Bot',
    'F_Mask':'Soldermask,Top','B_Mask':'Soldermask,Bot',
    'F_Paste':'Paste,Top','B_Paste':'Paste,Bot'}
X=re.compile(r'X(-?[0-9]+)Y(-?[0-9]+)D0([123])\*')
D=re.compile(r'D([0-9]+)\*')
DEFINE=re.compile(r'%ADD(\d+)(C|R|RoundRect),([0-9.X-]+)\*%')
# Accept one known macro form only. Check every drawing primitive.
ROUND_BODY=['4,1,4,$2,$3,$4,$5,$6,$7,$8,$9,$2,$3,0*',
            *[f'1,1,$1+$1,$'+'%d,$%d*'%(i,i+1) for i in range(2,10,2)],
            *['20,1,$1+$1,$%d,$%d,$%d,$%d,0*'%(i,i+1,i%8+2,i%8+3) for i in range(2,10,2)]]


@dataclass(frozen=True)
class Size:
    w: float
    h: float
    corner: float
    shape: str
    kind: str


@dataclass(frozen=True)
class Flash:
    x: float
    y: float
    ref: str
    pin: str
    net: str
    geometry: Size


def dimensions(form,args,kind):
    a=[float(v) for v in args.split('X')]
    need(all(map(math.isfinite,a)),'Aperture parse')
    if form=='C':
        need(len(a)==1 and a[0]>0.,'Circle with a hole or an invalid diameter')
        return Size(a[0],a[0],a[0]/2,'CIRCLE',kind)
    if form=='R':
        need(len(a)==2 and min(a)>0.,'Bad rectangle')
        return Size(a[0],a[1],0.,'RECT',kind)
    need(form=='RoundRect' and len(a)==10 and a[-1]==0 and a[0]>0.,'Rounded macro parameters')
    pts=list(zip(a[1:9:2],a[2:9:2]))
    u,v=map(abs,pts[0])
    need(u*v>0. and set(pts)=={(x,y) for x in (-u,u) for y in (-v,v)}
         and all(x0==x1 or y0==y1 for (x0,y0),(x1,y1) in zip(pts,pts[1:]+pts[:1])),
         'Macro corners do not form a centered rectangle')
    return Size(2*(u+a[0]),2*(v+a[0]),a[0],'ROUNDRECT',kind)


def plot(lines,layer,*,record=None):
    cursor=None
    mask=layer.endswith('Mask')
    paste=layer.endswith('Paste')
    polarity='Negative' if mask else 'Positive'
    headers=['%TF.FileFunction,'+FORMATS[layer]+'*%','%TF.FilePolarity,'+polarity+'*%',
             '%FSLAX46Y46*%','%MOMM*%','%LPD*%','M02*']
    counts=Counter(lines)
    need(all(counts[k]==1 for k in headers) and lines[-1]=='M02*','Units, polarity, layer or framing '+layer)
    role=ref=pin=net=''
    macro=False
    active=None
    region=None
    apertures={}
    flashes=[]
    contours=[]
    stream=iter(lines)
    for s in stream:
        if s in headers or s.startswith(('G04 ','%TF.GenerationSoftware,','%TF.CreationDate,',
                                          '%TF.ProjectId,','%TF.SameCoordinates,')) or s=='G01*':
            continue
        if s=='%AMRoundRect*':
            need(not mask and not macro,'Unexpected macro')
            body=[]
            for line in stream:
                if not line.startswith('0 '):
                    body.append(line.removesuffix('%'))
                if line.endswith('*%'):
                    break
            need(body==ROUND_BODY,'Aperture macro changed')
            macro=True
        elif s.startswith('%TA.AperFunction,'):
            need(layer.endswith('Cu'),'Role outside copper')
            role=s.split(',')[1].removesuffix('*%')
            need(role in (*PAD_ROLES,'Conductor','ViaPad'),'Unexpected aperture role')
        elif m:=DEFINE.fullmatch(s):
            key,form,args=m.groups()
            need(key not in apertures and not mask and (macro or form!='RoundRect'),'Bad definition')
            apertures[key]=dimensions(form,args,role)
        elif m:=D.fullmatch(s):
            active=apertures[m[1]]
        elif s.startswith('%TO.P,') and layer.endswith('Cu'):
            a=s.removesuffix('*%').split(',')
            ref,pin=a[1:3]
            need(ref and pin,'Empty pad name')
        elif s.startswith('%TO.C,') and paste:
            ref=s[6:].removesuffix('*%')
        elif s.startswith('%TO.N,') and layer.endswith('Cu'):
            net=s[6:].removesuffix('*%')
        elif s=='%TD.AperFunction*%':
            role=''
        elif s=='%TD*%':
            ref=pin=net=role=''
        elif s=='G36*':
            need(region is None and not paste,'Unexpected area')
            region=[]
        elif s=='G37*':
            need(region and len(region)>3 and region[0]==region[-1],'Unclosed region')
            if mask:
                contours.append(region)
            elif record is not None:
                record(net,'region',None,region)
            region=None
        elif m:=X.fullmatch(s):
            x,y,op=int(m[1])*1.e-6,-int(m[2])*1.e-6,m[3]
            if region is not None:
                need(op==('1' if region else '2'),'Multiple contours or flashes in a region')
                region.append((x,y))
            elif op=='3':
                need(active and not mask,'Unexpected flash')
                if record is not None:
                    record(net,'flash',active,[(x,y)])
                if paste or active.kind in PAD_ROLES:
                    need(ref and (paste or pin),'Missing component or pin')
                    flashes.append(Flash(x,y,ref,pin,net,active))
                else:
                    need(active.kind=='ViaPad' and not pin,'Unclassified copper flash')
            else:
                need(layer.endswith('Cu') and op in ('1','2'),'Unexpected draw')
                if record is not None and op=='1':
                    need(cursor is not None and active and active.shape=='CIRCLE','Unexpected track')
                    record(net,'draw',active,[cursor,(x,y)])
            cursor=(x,y)
        else:
            raise ValueError('Unsupported plot instruction '+s[:85])
    need(region is None,'Open area')
    return flashes,contours


def drills(lines,plated,*,record=None):
    kind='Plated,1,6,PTH' if plated else 'NonPlated,1,6,NPTH'
    need([s for s in lines if s.startswith('; #@! TF.FileFunction,')]==['; #@! TF.FileFunction,'+kind]
         and [s for s in lines if s not in ('',) and not s.startswith(('T',';','X'))]
         ==['M48','FMAT,2','METRIC','%','G90','G05','M30'] and lines[-1]=='M30','Drill framing')
    tools={}
    role=None
    hits=[]
    active=None
    for s in lines:
        if s.startswith('; #@! TA.AperFunction,'):
            role=s.split(',')[-1]
            need(role=='ComponentDrill' or (plated and role=='ViaDrill'),'Drill function')
        elif d:=re.fullmatch(r'T(\d+)C(\d+\.\d+)',s):
            need(d[1] not in tools and role and float(d[2])>0.,'Drill size')
            tools[d[1]]=role,float(d[2])
            role=None
        elif t:=re.fullmatch(r'T(\d+)',s):
            active=tools[t[1]]
        elif point:=re.fullmatch(r'X(-?[\d.]+)Y(-?[\d.]+)',s):
            need(active is not None,'Unassigned drill tool')
            if record is not None:
                record(float(point[1]),-float(point[2]),active[1],plated,active[0])
            if active[0]=='ComponentDrill':
                hits.append((float(point[1]),-float(point[2]),active[1],plated))
        elif s.startswith(('T','X')):
            raise ValueError('Unknown drill command')
    return hits

def center(x,y):
    return round(x,6),round(y,6)


def placed(p,g):
    need(p['side']=='top' and p['deg']%90==0.,'Extend placement transform for '+p['ref'])
    u,v,w,h=g['xywh']
    c,s=math.cos(math.radians(p['deg'])),math.sin(math.radians(p['deg']))
    need(math.dist((p['x']+c*u+s*v,p['y']+c*v-s*u),(g['x'],g['y']))<1.e-6,
         'Footprint transform '+p['ref'])
    if p['deg']%180:
        w,h=h,w
    return w,h


def check_flash(f,p,g,layer):
    w,h=placed(p,g)
    copper=layer.endswith('Cu')
    if copper:
        need((f.ref,f.pin,f.net)==(p['ref'],g['pin'],g['net']),'Copper pad, signal or reference mismatch')
        need(f.geometry.kind==('ComponentPad' if g['drill'][0] else 'SMDPad'),'Plated land class mismatch')
    else:
        need(g['paste_margin_mm']==[0.,0.] and not p['dnp'],'Recheck stencil adjustment or DNP')
    a=f.geometry
    r=w*.5 if g['shape']=='CIRCLE' else g['corner_mm']
    error=max(abs(w-a.w),abs(h-a.h),abs(r-a.corner),abs(f.x-g['x']),abs(f.y-g['y']))
    need(f.ref==p['ref'] and a.shape==g['shape'] and error<=1.e-6,
         f'Flash mismatch {layer} {p["ref"]} pin {g["pin"]} at {center(f.x,f.y)}')
    return error


def component_flashes(board,layer,actual):
    lookup={(f.ref,*center(f.x,f.y)):f for f in actual}
    need(len(lookup)==len(actual),'Duplicate flash')
    results=[]
    for r,p in board.items():
        for i,g in enumerate(p['pads'],1):
            if layer.replace('_','.') not in g['layers'] or (layer.endswith('Cu') and not g['pin']):
                continue
            f=lookup.pop((r,g['x'],g['y']),None)
            need(f is not None,f'Missing flash {r} {i} on {layer}')
            error=check_flash(f,p,g,layer)
            results.append(dict(ref=r,ordinal=i,layer=layer,pin=f.pin,net=f.net,x_mm=round(f.x,6),
                     y_mm=round(f.y,6),shape=f.geometry.shape,w_mm=round(f.geometry.w,6),h_mm=round(f.geometry.h,6),
                     radius_mm=round(f.geometry.corner,7),difference_um=round(error*1000,6)))
    need(not lookup,'Unexpected flashes '+str(list(lookup)[:5]))
    return results


def component_holes(board,actual):
    lookup={center(x,y):(d,plated) for x,y,d,plated in actual}
    need(len(lookup)==len(actual),'Duplicate holes')
    results=[]
    for r,p in board.items():
        for i,g in enumerate(p['pads'],1):
            w,h=g['drill']
            if not w and not h:
                continue
            xy=g['x'],g['y']
            need(xy in lookup and w==h,'Slot or missing hole '+r)
            d,plated=lookup.pop(xy)
            need(plated==bool(g['pin']) and abs(w-d)<=1.e-6,'Drill or plating mismatch '+r)
            results.append(dict(ref=r,ordinal=i,pin=g['pin'],x_mm=xy[0],y_mm=xy[1],
                                hole_mm=d,plated=plated))
    need(not lookup,'Additional component drill')
    return results
