"""Read package notes for extra plastic beyond the dimensioned body.

The drawing uses X across the lead rows and Y along the lead rows here.
Do not add interlead flash to the outside of a projecting metal foot.
"""
from pathlib import Path
import re
import subprocess

from inventory import ROOT,BOARD,digest,rows,table,write
from part_evidence import LIVE,HERE,need,read,sets,verify_sha,index

TWO={'PW0008A','PW0014A','PW0016A','PW0020A','DCT0008A','DW0016B','DDA0008B','DWV0008A'}
ALL={'DBV0006A','DCK0003A','DBZ0003A'}
NONE={'RTE0016C','RMQ0024A','RZE0008A','DQA0010A','DDC0006A'}


def extra(package):
    """Return mm per side in X, Y, then the scope in the TI package drawing."""
    if package in TWO or package=='DWN0036A':
        return .25,.15,'Notes 3 and 4. Include molding at the ends and between the leads.'
    if package in ALL:
        return .25,.25,('Note 5.' if package=='DBZ0003A' else 'Note 3.')+' Include extra plastic on all four sides.'
    if package=='D0008A':
        return 0.,.1524,'Notes 1 and 3. Include 0.006 inch (0.1524 mm) at each end. Note 4 excludes interlead flash without giving its limit.'
    if package=='DRL0008A':
        return .15,.15,'Note 3. Allow 0.15 per side. Lead tips still set the overall width.'
    if package in NONE:
        return 0.,0.,'No separate flash limit found on this page. Confirm the full package envelope.'
    raise ValueError('Review the package notes for '+package)


def extent(part):
    spec=part['dimensions']
    a,b,note=extra(part['package'])
    w=max(spec['lead_span_x_mm'][1],spec['body_x_mm'][1]+2*a)
    length=round(spec['body_y_mm'][1]+2*b,6)
    return (round(w,6),length,spec['max_height_mm']),part['package']+' '+note


def limits(package,text):
    a,b,_=extra(package)
    compact=re.sub(r'\s+','',text.lower())
    found=[float(x) for x in re.findall(r'shallnotexceed(0\.[0-9]+)',compact)]
    if package=='DWN0036A':
        need(not compact,'Review the changed DWN page before using the manually read notes')
        return 'Manual, drawing 4225960/A notes 3 and 4'
    if package=='D0008A':
        need('controllingdimensionsareininches.' in compact and 'shallnotexceed.006[0.15]perside' in compact and 'notincludeinterleadflash' in compact,
             'Review inch and metric callouts')
    else:
        required=[b,a] if package in TWO else ([b] if b else [])
        need(found==required and ('flash' in compact)==bool(required),
             f'Review mold notes for {package} {found} vs {required}')
    return 'PDF notes' if b else 'No numeric flash callout'


def maker_page(info,n):
    p=ROOT/info['path']
    verify_sha(p,info['sha256'])
    return subprocess.check_output(['pdftotext','-layout','-f',str(n),'-l',str(n),p,'-'],
                                   text=True,stderr=subprocess.PIPE)


def support(pair,step=.02):
    """Bound the minimum separation of two oriented rectangles.

    Cover the allowed yaw on each part, then subtract the two independent
    radial translation budgets. Each missed angle can change its boundary
    by at most the displacement of the farthest corner. Millimeters.
    """
    import math
    import numpy as np
    import shapely as sh
    from shapely.affinity import rotate
    from envelope import FILLER,YAW
    need(0.<step<=2*YAW,'Angle step')
    n=math.ceil(2*YAW/step)
    angles=np.linspace(-YAW,YAW,n+1)
    err=0.
    arrays=[]
    for body in pair:
        need(body.kind=='component' and not body.cylinder,'Requires flat rectangular bounds')
        w,h=body.w/2,body.h/2
        shape=sh.box(body.x-w,body.y-h,body.x+w,body.y+h)
        err+=2*math.hypot(w,h)*math.sin(math.radians(YAW/n)/2)
        arrays.append(np.array([rotate(shape,t,origin=(body.x,body.y)) for t in angles]))
    dist=sh.distance(arrays[0][:,None],arrays[1][None,:])
    i,j=np.unravel_index(int(dist.argmin()),dist.shape)
    high=float(dist[i,j])-2*FILLER
    return dict(angular_step_deg=float(angles[1]-angles[0]),lower_mm=high-err,upper_mm=high,
                left_yaw_deg=float(angles[i]),right_yaw_deg=float(angles[j]))


def reference(folder):
    """Keep the original narrow fit as a regression. Recompute on the live placement."""
    from dataclasses import replace
    from envelope import Body,gap
    model=read(folder/'model-input.json')
    need(model['board_sha256']==digest(BOARD),'Mechanical model out of date')
    parts={p['id']:Body(**p) for p in model['models']}
    r,u,c=parts['R1333'],parts['U1301'],parts['U1304']
    need((r.mpn,u.mpn,c.mpn)==('RT0603BRD0751K1L','LM4050AEM3-2.5/NOPB','LM2901BIPWR')
         and (u.w,u.h)==(2.64,3.54),'Review changed reference parts and orientation')
    cases=[]
    for label,p in [('741df113',replace(r,x=65.7,y=120.05)),('current',r)]:
        for q in (u,c):
            # At the ends, bound the overhanging plastic as a single prism.
            # Leads are shorter along Y. The full screen uses the larger
            # width measured between lead tips even at the mold corners.
            width={'U1301':1.40+.50,'U1304':4.50+.50}[q.id]
            other=replace(q,w=width)
            row=dict(placement=label,resistor=p.id,other=q.id,x_mm=p.x,y_mm=p.y,
                     centered_mm=gap(p,q),shifted_mm=gap(p,q)-p.tol-q.tol,
                     **support((p,other)))
            cases.append(row)
    return cases


def run(folder):
    rev=digest(BOARD)
    ti=read(folder/'ti.json')
    need(ti['board_sha256']==rev,'Changed TI audit')
    codes=ti['devices']
    sources=index([v for v in rows(folder/'ti-outline.csv') if v['field']=='body_y_mm'],'mpn')
    sets(sources,codes,'TI drawing coverage')
    inputs=[HERE/'mold.py',folder/'ti-outline.csv',folder/'ti.json',folder/'devices.json',
            HERE/'devices.py',HERE/'maker-online.json']
    out=[]
    for code,p in sorted(codes.items()):
        r=sources[code]
        # The TPS3700 sheet declares DDC. Its dimensions use the separately
        # pinned DDC0006A page, identified by the exact outline readback.
        matching=[v for v in [p['source'],*p['extra']] if
                  v['sha256']==r['sha256'] and v['path']==r['source']]
        need(len(matching)==1 and r['package']==p['package'],'Wrong drawing for '+code)
        info=matching[0]
        if info!=p['source']:
            need(p['package'] in info['pages'],'Wrong auxiliary outline '+code)
        text=maker_page(info,r['pdf_page'])
        method=limits(p['package'],text)
        inputs.append(ROOT/info['path'])
        (w,h,z),note=extent(p)
        a,b,_=extra(p['package'])
        out.append(dict(mpn=code,package=p['package'],drawing=r['drawing'],page=r['pdf_page'],
                        sha256=r['sha256'],method=method,x_each_mm=a,y_each_mm=b,width_mm=w,
                        length_mm=h,height_mm=z,note=note))
    other=read(folder/'devices.json')
    need(other['board_sha256']==rev,'Changed diode audit')
    # Independent of the previous 3.8 mm body estimate. Confirm both
    # dimension pairs from Figure 4 in the legacy manufacturer drawing.
    foot=other['files']['nex-bat54h']
    latest=other['online']['bat-current']
    package=other['online']['bat-package']
    reel=other['online']['bat-carrier']
    inputs.extend(ROOT/p['path'] for p in (latest,package,reel))
    a=' '.join(maker_page(latest,4).split())
    b=' '.join(maker_page(package,2).split())
    c=' '.join(maker_page(reel,1).split())
    need('3.6 2.7 3.4 2.5' in a and '1.7 1.2 1.5 1.0' in a and
         '1.2 0.70 0.25 2.7 1.7 3.6 0.55' in b and '1.0 0.55 0.10 2.5 1.5 3.4 0.35' in b and
         'SOD123F 115 115 or X 180 x 8 3000' in c,'Nexperia package or reel mismatch')
    marking=' '.join(maker_page(latest,2).split())
    need('BAT54H AG' in marking and 'BAT54H v.4 20241008' in ' '.join(maker_page(latest,6).split()),
         'Wrong diode marking or revision')
    text=' '.join(maker_page(foot,4).split())
    need('3.6 2.7 3.4 2.5' in text and '1.7 1.2 1.5 1.0' in text,'Check SOD123F span')
    inputs.append(ROOT/foot['path'])
    t=other['files']['2edn8534f-en']
    need(t['sha256']==read(HERE/'maker-sources.json')['2edn8534f-en']['sha256'],'Check Infineon outline')
    inputs.extend([HERE/'maker-sources.json',ROOT/t['path']])
    # Dimension 4.93 +0.05 on p. 28 excludes 0.25 each end under note 1.
    for code,info,page,draw,method,xyz,add,note in [
        ('2EDN8534FXTMA1',t,28,'PG-DSO-8 Fig 24','Manual',
         (6.20,round(4.93+.05+2*.25,6),1.73),(.25,.25),'Note 1. Leads extend beyond the 3.99 mm maximum molded width.'),
        ('BAT54H,115',latest,4,'SOD123F Fig 4','PDF dimensions',
         (3.60,1.70,1.20),(0.,0.),'The legacy drawing, current data sheet and separate package sheet agree on the 3.4–3.6 mm span.')]:
        part=other['devices'][code]
        need(tuple(part['envelope_mm'])==xyz,'Wrong package size '+code)
        out.append(dict(mpn=code,package=part['package'],drawing=draw,page=page,
             sha256=info['sha256'],method=method,x_each_mm=add[0],y_each_mm=add[1],
             width_mm=xyz[0],length_mm=xyz[1],height_mm=xyz[2],note=note))
    need(digest(BOARD)==rev,'Layout changed during checks')
    cases=reference(folder)
    inputs.extend([HERE/'envelope.py',folder/'model-input.json'])
    table(folder/'mold-gaps.csv',cases)
    table(folder/'mold.csv',out)
    write(folder/'mold.json',dict(board_sha256=rev,inputs={str(k.relative_to(ROOT)):digest(k) for k in inputs},
          files={name:digest(folder/name) for name in ('mold.csv','mold-gaps.csv')}))
    for case in cases:
        print(case['placement'],case['other'],'broad and detailed gaps mm',case['shifted_mm'],case['lower_mm'],case['upper_mm'])
    need(min(r['shifted_mm'] for r in cases if r['placement']=='current')>0.,'Review resistor clearance')
    print(len(out),'package note checks,',sum(bool(v['y_each_mm']) for v in out),'with extra length')


if __name__=='__main__':
    run(LIVE)
