"""Compare flexible KEMET parts to all three solder land options.

An axial bound includes unequal terminal lengths with the separation from
C1012 p4 enforced simultaneously. Keep the copper rule, component spacing,
and metal-to-opposite-paste trial separate. No solder volume prediction.
"""
import math
from inventory import BOARD,ROOT,digest,rows,write,table
from part_evidence import HERE,LIVE,read,need,sets,verify_sha

# C1012 October 2025, page 4 Flexible Termination and p13 Table 3B.
# L, W, B intervals in mm, minimum S, then rows C Y X V1 V2.
SMALL='C0805J104K1RACAUTO'
LARGE='C1210J155K1RACAUTO'
BOOK='521381b50477119b676c65d886e01e3571c68ca39420a50a435d1ee5818cb48e'
CASES={SMALL:((1.7,2.3),(.95,1.55),(.25,.75),.60,
              [(.99,1.44,1.66,4.47,2.71),(.89,1.24,1.56,3.57,2.11),(.79,1.04,1.46,2.42,1.81)]),
       LARGE:((2.9,3.7),(2.3,2.9),(.35,.85),1.50,
              [(1.59,1.62,3.01,5.90,4.01),(1.49,1.42,2.91,4.95,3.41),(1.39,1.22,2.81,4.25,3.11)])}


def inner(L,B,S):
    # At a given length the longest usable band is min(Bmax,L-S-Bmin).
    # The inner edge is the greater of two affine functions of length.
    lo=max(L[0],S+2*B[0])
    need(lo<=L[1] and 0.<B[0]<=B[1] and S>0.,'Incompatible chip end dimensions')
    m=max(lo,min(L[1],S+sum(B)))
    return max(m/2-B[1],S+B[0]-m/2)


def corners(code,pattern,dx=.10,yaw=1.,etch=.025,print_error=.05):
    L,W,B,S,book=CASES[code]
    c,y,x,v1,v2=pattern
    center=inner(L,B,S)
    need(0.<=yaw<=3. and center>=0. and min(dx,etch,print_error)>=0.,'Review chip tolerances')
    a=math.radians(yaw)
    # Maximize a*cos(t)+b*sin(t) over the whole allowed rotation.
    def projection(m,n):
        q=min(a,math.atan2(n,m))
        return m*math.cos(q)+n*math.sin(q)
    near=center*math.cos(a)-W[1]*.5*math.sin(a)-dx
    return dict(pitch_mm=2*c,land_l_mm=y,land_w_mm=x,gap_mm=2*c-y,body_S_mm=S,
        court_end_mm=.5*v1-c-.5*y,court_side_mm=.5*(v2-x),inner_limit_mm=center,
        opposite_print_mm=near+c-.5*y-print_error,opposite_pad_mm=near+c-.5*y-etch,
        side_margin_mm=x*.5-etch-dx-projection(.5*W[1],.5*L[1]),
        toe_mm=c+y*.5-etch-dx-projection(.5*L[1],.5*W[1]),gap_after_growth_mm=2*c-y-2*etch)


def site(p,dimensions):
    code=p['mpn']
    L,W,B,S,book=CASES[code]
    for k,a in zip(('L','W','B'),(L,W,B),strict=True):
        need(tuple(dimensions[k])==a,'Different exact order drawing '+code)
    c,y,x,v1,v2=book[1]
    if code==SMALL:
        c+=.06
        v1+=.12
    need(len(p['pads'])==2 and not p['dnp'] and p['deg']%90==0.,'Check capacitor body and assembly')
    bypin={q['pin']:q for q in p['pads']}
    sets(bypin,{'1','2'},'Flexible capacitor pin set')
    for pin,f in bypin.items():
        wanted=[c*(-1 if pin=='1' else 1),0.,y,x]
        need(f['shape']=='RECT' and max(abs(a-b) for a,b in zip(f['xywh'],wanted,strict=True))<1.e-6
             and f['mask_margin_mm']==.025 and f['paste_margin_mm']==[0.,0.] and
             set(f['layers'])=={'F.Mask','F.Cu','F.Paste'},'Incorrect flexible capacitor geometry '+p['ref'])
    gap=math.dist(*[(f['x'],f['y']) for f in bypin.values()])-y
    need(abs(gap-(2*c-y))<1.e-6,'Wrong centers '+p['ref'])
    link={q['net'] for q in bypin.values()}=={'LINK','GND'}
    out=[]
    for key,values in zip(('A','B','C','board'),[*book,(c,y,x,v1,v2)],strict=True):
        metrics=corners(code,values)
        out.append(dict(ref=p['ref'],mpn=code,application=p['function'],option=key,link_to_ground=link,
              gap_below_point6=metrics['gap_mm']<.60-1.e-6,**metrics))
    return out


def run():
    rev=digest(BOARD)
    records=read(LIVE/'board.json')
    parts=read(LIVE/'chip-sources.json')
    need(read(LIVE/'reconciliation.json')['board_sha256']==rev,'Stale flexible landing inputs')
    inputs=[LIVE/'board.json',LIVE/'chip-sources.json',LIVE/'terminal-fit.csv',HERE/'flex_fit.py']
    fit={k:[] for k in records}
    for m in rows(LIVE/'terminal-fit.csv'):
        if m['trial']=='loose':
            fit[m['ref']].append(m)
    results=[]
    for code,count in ((SMALL,10),(LARGE,24)):
        spec=parts[code]
        for source,sha in [(spec,spec['sha256']),(spec['land_source'],BOOK)]:
            verify_sha(ROOT/source['path'],sha)
            inputs.append(ROOT/source['path'])
        sites=[p for p in records.values() if p['mpn']==code]
        need(len(sites)==count,'Wrong number of flexible terminations')
        for p in sorted(sites,key=lambda q:q['ref']):
            leads=fit[p['ref']]
            need(len(leads)==2 and {t['pin'] for t in leads}=={'1','2'} and all(t['mpn']==code for t in leads),
                 'Check placement study first')
            for case in site(p,spec['dims_mm']):
                if case['option']=='board':
                    case['patch_mm2']=min(float(t['stencil_mm2']) for t in leads)
                    need(case['patch_mm2']>0. and case['opposite_print_mm']>0. and not case['gap_below_point6'],
                         'Inspect contact or gap of '+p['ref'])
                else:
                    case['patch_mm2']=''
                results.append(case)
    need(digest(BOARD)==rev,'Changing capacitor geometry')
    dest=LIVE/'flex-sites.csv'
    table(dest,results)
    conflicts={r['ref'] for r in results if r['link_to_ground'] and r['gap_below_point6']}
    sets(conflicts,{'C708','C807','C1103','C1203'},'Check the four LINK exceptions')
    write(LIVE/'flex-fit.json',dict(board_sha256=rev,inputs={str(f.relative_to(ROOT)):digest(f) for f in inputs},
          files={dest.name:digest(dest)},conflicts=sorted(conflicts),max_rotation_deg=1.,displacement_mm=.1,
          edge_change_mm=.025,stencil_displacement_mm=.05,
          scope='Footprint pair only. Report terminal overhang and axial projections separately. No solder process or insulation qualification.'))
    for code in CASES:
        m=next(r for r in results if r['mpn']==code and r['option']=='board')
        print(code,'mm and mm²',{k:round(v,5) for k,v in m.items() if k.endswith(('_mm','_mm2'))})


if __name__=='__main__':
    run()
