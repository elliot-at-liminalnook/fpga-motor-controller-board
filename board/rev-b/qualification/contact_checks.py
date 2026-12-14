"""Audit nonrectangular interfaces separately from terminal contact patches."""
import math
from collections import Counter
from terminal_shapes import inscribed,common


def required(q,why):
    if not q:
        raise ValueError(why)


def pickup(part,pad):
    """Bourns CSS2H p2, both pickups extend from main lands in copper."""
    n=pad['pin']
    linked={'3':'1','4':'2'}[n]
    p,=[p for p in part['pads'] if p['pin']==linked]
    required(pad['layers']==['F.Cu'] and p['net']!=pad['net'],'Check sense pickup material and net tie')
    a,b=inscribed(pad,0.),inscribed(p,0.)
    x0,y0,x1,y1=common(a,b)
    required(x1>x0 and y1>y0,'Disconnected sense extension')
    required(abs(y1-y0-.30)<1.e-6 and x1-x0>=.049999,'Reduced sense overlap')
    # The footprint joins these two rectangles. Once joined the PCB
    # process etches the union, not two separately aligned copper pieces.
    return ('Copper pickup',f'Attaches to pin {linked} with {x1-x0:.3f} × {y1-y0:.3f} mm '
           'overlap in the same copper image. No separate part lead or paste.',
           'Check voltage error with current flowing and hot copper. The maker p2 shows the pickup principle.')


def bore(pad):
    code=pad['pin']
    diameter=3.25 if not code else 1.60 if code=='SH' else .90 if int(code)<9 else 1.02
    required(all(abs(v-diameter)<.000501 for v in pad['drill']),'Wrong finished hole target')
    if not code:
        return ('Locator',f'Nominal {diameter:g} mm. Maker drawing allows ±0.10 mm on the hole pattern.',
                'Confirm locating boss dimensions, insertion clearance and panel tolerances.')
    w,h=pad['xywh'][2:]
    ring=(min(w,h)-diameter)/2.
    required(ring>.299999,'Nominal annular ring below project target')
    # Independent ±0.1 drill diameter and +0.1 drill translation trials.
    # Copper shrink applies to the outer pad boundary alone.
    adverse=ring-.05-.10-.025
    return ('Plated hole',f'Nominal {diameter:g} mm. Ring {ring:.3f} mm. Residual {adverse:.3f} mm '
            'for diameter +0.10, center shift 0.10 and outer copper loss 0.025 mm.',
            f'Check lead diagonal and finished bore. The minimum drawing hole is {diameter-.10:.2f} mm. '
            'Obtain the actual drill and plating capability.')


def center_space(part,pad,trials):
    # Deliberately test the size available *on the board*, never invent
    # a header or ferrite terminal width. JST p2 top entry is rotated 180°.
    x,y,w,h=pad['xywh']
    n=pad['pin']
    code=part['mpn']
    if code=='SRR1208-680YL':
        kind='Split coil terminal'
        # Bourns p1. Span 12.7 ±0.3, depth 2.3 ±0.2 and overall width
        # 5.0 ±0.2. Use the bounding box, no assumption about the split.
        envelope=(-6.50,-2.6,-3.70,2.6) if n=='1' else (3.70,-2.6,6.50,2.6)
        metal=inscribed(pad,.025)
        exposed=common(metal,inscribed(pad,.05-pad['mask_margin_mm']))
        paste=common(exposed,inscribed(pad,.05))
        # Translate and rotate at most 1 degree around the inductor center.
        # Circumferential motion for a rigid rotation at r is 2 r sin(t/2).
        radius=math.hypot(6.5,2.6)
        motion=2.*radius*math.sin(math.radians(1.)/2.)+.10+.05
        margin=min(envelope[0]-paste[0],envelope[1]-paste[1],
                   paste[2]-envelope[2],paste[3]-envelope[3])-motion
        required(margin>0.,'Split terminal envelope escapes')
        return (kind,f'The full split envelope stays within copper, mask and paste by {margin:.3f} mm '
                'in the loose scenario. Assume the winding tabs are centered on each end.',
                'Verify the individual terminal areas and solder fillets. Bourns p1 gives only total width.')
    count=int(code[2:4])
    span=(count-1)*1.25
    if n in ('M1','M2'):
        u,v,ew,eh=((-1 if n=='M1' else 1)*(span/2.+1.85),-1.4,1.,2.8)
        kind='Header anchor'
    else:
        u,v,ew,eh=((int(n)-(count+1)/2.)*1.25,1.95,.6,1.7)
        kind='Header contact'
    required(all(abs(a-b)<.000501 for a,b in zip((x,y,w,h),(u,v,ew,eh))),'JST pitch, anchor or opening')
    required('F.Mask' in pad['layers'] and 'F.Paste' in pad['layers'] and
             pad['paste_margin_mm']==[0.,0.],'JST paste or mask changed')
    areas=[]
    for k,t in trials.items():
        copper=inscribed(pad,t.edge)
        open_=inscribed(pad,t.mask-pad['mask_margin_mm'])
        x0,y0,x1,y1=common(common(copper,open_),inscribed(pad,t.paste))
        shift=t.radius+t.lead+2.*math.hypot(x,y)*math.sin(math.radians(t.yaw)/2.)
        spare=min(u-x0,x1-u,v-y0,y1-v)-shift
        areas.append(f'{k} {spare:.3f}')
    return (kind,'Opening center margin in mm assuming the maker land center as datum. '+', '.join(areas)+'.',
            'JST GH pp2–3. Check actual contact center, width, heel and anchor against a detailed drawing.')


def special(part,pad,trials):
    if part['mpn']=='CSS2H-2512R-L500F':
        return pickup(part,pad)
    if part['mpn']=='7499010121A':
        return bore(pad)
    return center_space(part,pad,trials)
