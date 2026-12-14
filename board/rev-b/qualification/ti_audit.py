"""Compare TI source records with observed pins and local pad geometry."""
from collections import Counter
import json
import math
import sys
from inventory import BOARD,DESIGN,OUT,ROOT,digest,table,write
from ti import TI,OUTLINES,THERMAL,sources,checked_file
from ti_connections import requirements,verify,polarity_paths

sys.path.insert(0,str(DESIGN/'independent'))
from drawings import pattern

PRINT=dict(path='docs/datasheets/revb/slua271c.pdf',revision='SLUA271C December 2023',
    pages='11, aperture ratios',url='https://www.ti.com/lit/an/slua271c/slua271c.pdf',
    sha256='4693fd4df14f57f67088d881b9509a56db4a084a333caac53f81bc5c800b23ce')
TOL=.000501 # Allow a half-micron rounding of the drawing coordinates.
FINE={'RZE0008A','RMQ0024A','DQA0010A','DRL0008A'}


def mismatch(actual,expected):
    return len(actual)!=len(expected) or any(abs(a-b)>TOL for a,b in zip(actual,expected))


def compare_shapes(actual,expected):
    if len(actual)!=len(expected):
        return True
    pending=list(expected)
    for observed in actual:
        hit=next((i for i,item in enumerate(pending) if not mismatch(observed,item)),None)
        if hit is None:
            return True
        pending.pop(hit)
    return False


def area_ratio(w,h,r,t):
    """Area / stencil wall area. r is the radius at each rounded corner."""
    if min(w,h,t)<=0. or not 0.<=r<=min(w,h)/2+1.e-6:
        raise ValueError('Impossible aperture')
    area=w*h-(4-math.pi)*r*r
    wall=(2*(w+h)-(8-2*math.pi)*r)*t
    return area/wall


def contact(pads,code):
    """Minimum centered lead contact length over drawing span extremes.

    Gull-wing/flat leads only. For RMQ, RTE, DQA use the actual TI land
    comparison rather than extending contact to a possibly recessed edge.
    """
    if code in ('RMQ0024A','RTE0016C','DQA0010A','RZE0008A'):
        return None
    span,_,_,_,pitch,_,length=OUTLINES[code]
    values=[]
    for n,p in pads.items():
        if code=='DDA0008B' and n=='9':
            continue
        x,y,w,h=p['xywh']
        lo=abs(x)-w/2
        hi=lo+w
        for width in span:
            values.append(min(width*.5,hi)-max(width*.5-length[0],lo))
    return round(min(values),6)


def inspect(part,code):
    # Select the target by the ordered package, never the footprint label.
    expected=pattern('TI_'+code)
    if not expected:
        raise ValueError('No independent land record for '+code)
    geom=[]
    radius=code!='DWV0008A'
    if part['side']!='top' or part['deg']%90:
        geom.append('mounting side or angle')
    named={p['pin']:p for p in part['pads'] if p['pin']}
    if sorted(named)!=sorted(expected['pads']) or any(any(p['drill']) for p in part['pads']):
        raise ValueError('TI surface contacts do not match package '+part['ref'])
    for pin,xywh in expected['pads'].items():
        pad=named[pin]
        if mismatch(pad['xywh'],xywh) or 'F.Cu' not in pad['layers']:
            geom.append('land '+pin)
        # The independent placement read honors clockwise board Y.
        angle=math.radians(part['deg'])
        c,s=math.cos(angle),math.sin(angle)
        x,y=xywh[:2]
        if mismatch([part['x']+c*x+s*y,part['y']-s*x+c*y],[pad['x'],pad['y']]):
            geom.append('rotated center '+pin)
        if radius and (code,pin)!=('DDA0008B','9') and abs(pad['corner_mm']-.05)>TOL:
            geom.append('corner '+pin)
    mask=[]
    paste=[]
    nsmd_max=.05 if code.startswith('PW') or code in ('RMQ0024A','RZE0008A','DRL0008A','DWN0036A') else .07
    exp_paste=[]
    for pin,shape in expected['pads'].items():
        if code in THERMAL and pin==str(len(named)):
            continue
        if code=='DQA0010A' and pin in ('3','8'):
            # SLVSBO7O p30. Exposed pads print 90% height.
            shape=(*shape[:3],.36)
        exp_paste.append(shape)
    if code in THERMAL:
        exp_paste.extend(p[:4] for p in expected['paste'])
    openings=[]
    perimeters=[]
    for p in part['pads']:
        area=p['xywh']
        layers=set(p['layers'])
        if p['pin']:
            if code=='DDA0008B' and p['pin']=='9':
                if 'F.Mask' in layers:
                    mask.append('redundant center window')
            elif 'F.Mask' not in layers or not 0.<p['mask_margin_mm']<=nsmd_max+1.e-6:
                mask.append('mask clearance '+p['pin'])
        elif 'F.Cu' in layers or layers-{'F.Paste','F.Mask'}:
            geom.append('unexpected extra layer')
        if 'F.Paste' in layers:
            if p['paste_margin_mm']!=[0.,0.] or p['shape'] not in ('RECT','ROUNDRECT'):
                paste.append('unexpected margin or shape')
            openings.append(area)
            perimeters.append((*area[-2:],p['corner_mm']))
    if compare_shapes([p['xywh'] for p in part['pads'] if not p['pin'] and 'F.Mask' in p['layers']],
                      [p[:4] for p in expected['mask']]):
        mask.append('independent mask window')
    if compare_shapes(openings,exp_paste):
        paste.append('number, center or dimensions')
    if radius and any(abs(r-.05)>TOL for w,h,r in perimeters):
        paste.append('0.05 mm radius')
    overlap=contact(named,code)
    if overlap is not None and overlap<=0.:
        geom.append('no centered contact')
    p1=named['1']
    return dict(ref=part['ref'],mpn=part['mpn'],package=code,
           drawing=expected['reference'],deg=part['deg'],pin1_x_mm=p1['x'],pin1_y_mm=p1['y'],
           min_centered_overlap_mm=overlap,land_error=', '.join(geom),
           mask_error=', '.join(mask),paste_error=', '.join(paste),
           mask_max_mm=nsmd_max,example_stencil_um=100 if code in FINE else 125,
           apertures=len(openings),**{f'min_area_ratio_{t}um':round(min((area_ratio(w,h,r,t/1000.)
                 for w,h,r in perimeters),default=0.),6) for t in (90,100,125)},
           min_width_mm=min((min(w,h) for w,h,r in perimeters),default=0.))


def run(folder):
    checked_file(PRINT)
    doc=json.loads((folder/'reconciliation.json').read_text())
    if doc['mismatches'] or doc['board_sha256']!=digest(BOARD):
        raise ValueError('Require reconciled final board and matching assembly inputs')
    board=json.loads((folder/'board.json').read_text())
    records=sources()
    plan=requirements()
    items=sorted([v for v in board.values() if v['maker']==TI],key=lambda v:v['ref'])
    if set(records)!={v['mpn'] for v in items} or Counter(plan.keys())!=Counter(v['function'] for v in items):
        raise ValueError('Missing or duplicate TI use. Review all sources.')
    pins=[]
    measurements=[]
    checks=polarity_paths(board)
    for v in items:
        if v['value']!=v['mpn']:
            raise ValueError('Order string mismatch '+v['ref'])
        docrow=records[v['mpn']]
        pins+=verify(v,docrow,plan)
        measurements.append(inspect(v,docrow['package']))
    errors=[v['ref']+'.'+v['pin'] for v in pins if not (v['label_ok'] and v['connection_ok'])]
    failures=dict(pins=errors,polarity=[v['ref'] for v in checks if not v['accepted']],
        **{key:[v['ref'] for v in measurements if v[key]] for key in ['land_error','mask_error','paste_error']})
    result=dict(board_sha256=doc['board_sha256'],archive=doc['archive'],devices=records,
        print_source=PRINT,polarity=checks,compared=dict(codes=len(records),packages=len(OUTLINES),
        uses=len(items),pins=len(pins),opens=sum(v['expected_net']=='-' for v in pins)),
        failures=failures)
    table(folder/'ti-connections.csv',pins)
    table(folder/'ti-geometry.csv',measurements)
    write(folder/'ti.json',result)
    print('TI',result['compared'],failures)
    if any(failures.values()):
        raise ValueError('TI audit has discrepancies, see '+str(folder))
    return result


if __name__=='__main__':
    run(OUT/'live')
