"""Underside contact intervals read from the drawings in maker-sources.json.

All dimensions in mm. Keep board observations outside this file. These
rectangles model contact under the indicated assumptions. They do not
predict joint strength, coplanarity, solder volume or process capability.
"""
from dataclasses import dataclass
import math


@dataclass(frozen=True)
class Strip:
    label:str
    ends_x:tuple
    ends_y:tuple
    w:float
    h:float
    sign_x:int=1
    sign_y:int=1
    lead_axis:str=''
    note:str=''


def longitudinal(sign,tangent,edge,reach,width,axis,kind,note=''):
    if axis=='x':
        return Strip(kind,tuple(edge),(tangent+width/2.,),reach,width,sign,1,'y',note)
    if axis!='y':
        raise ValueError('Unexpected side')
    return Strip(kind,(tangent+width/2.,),tuple(edge),width,reach,1,sign,'x',note)


# Minimum and maximum outside span, minimum end depth, minimum
# transverse contact width. Distinguish winding terminals from chip bands.
BANDS={
 'B57330V2103F260':(1.45,1.75,.20,.65,'TDK NTC p2. Assume flat terminal across minimum width.'),
 'D1WEL1206MR330F-T5':(3.1,3.5,.38,1.5,'Thin Film Technology p2, 4–700 mΩ row. Assume full width.'),
 'BLM21PG221SN1D':(1.8,2.2,.30,1.05,'Murata p3, standard E. Assume full width.'),
 'CSS2H-2512R-L500F':(6.2,6.5,.45,2.85,'Bourns p2. Flat copper tip only. Check sense finger independently.'),
 'SRP1265A-330M':(13.,14.,2.,4.4,'Bourns p1, lead frame. Use the smaller of the two stated depths.'),
 'SRP7028A-6R8M':(7.,7.6,1.5,2.7,'Bourns p2. Assume flat lead frame.'),
 'SRP4020TA-R47M':(4.20,4.70,.46,1.80,'Bourns p1. Minimum underside contact depth 0.76 minus 0.30.'),
 'BAV21WS-E3-08':(2.50,2.85,.25,.20,'Vishay p4. Assume symmetric lead span. Ignore foot tilt up to 8 degrees.'),
 'BAT54H,115':(3.4,3.6,.35,.55,'Nexperia p4 Fig 4. Assume the minimum exposed lead is flat.')}
for suffix in ('F1200V','F1211V','F39R0V','J2R0V'):
    BANDS['ERJ-P08'+suffix]=(3.,3.25,.30,1.45,'Panasonic p4, ERJP08 underside b. Assume full width.')


def additional(code,n):
    if code=='7499010121A':
        return 'Through hole. Use finished-hole and panel study.'
    if code.startswith('BM') and 'GHS' in code:
        return 'JST gives mounting lands and centers. Obtain terminal widths, heel and anchor tolerances.'
    if code=='CSS2H-2512R-L500F' and n in ('3','4'):
        return 'Copper pickup only. See sense attachment study.'
    if code=='SRR1208-680YL':
        return 'Split terminal. Bourns p1 gives overall width but no minimum width of each contact.'
    pin=int(n)
    side=-1 if pin==1 else 1
    if code in BANDS:
        if pin not in (1,2):
            raise ValueError('Unexpected two-terminal pin')
        lo,hi,reach,width,note=BANDS[code]
        return longitudinal(side,0.,(lo/2.,hi/2.),reach,width,'x','end contact',note)
    if code=='B40910A0107M100':
        # Referenced 3.2 mm between supports and 6.4 mm on center are
        # not toleranced solderable dimensions. Only test a strip near
        # each outer edge, conditional on a 1 mm long flat lead.
        return longitudinal(side,0.,(5.4,5.6),1.,1.,'x','conditional tab',
               'TDK p5. Assume 1 mm of central flat tab from each tip. Exclude both supports and check vent access separately.')
    if code=='BZX84C12LT1G':
        # p9 CASE 318 e=1.78..2.04. Reverse pin 1 and 2 in the reflected
        # bottom view. Coordinates here are the top assembly view.
        lead=-1 if pin<3 else 1
        return Strip('formed lead',(1.05,1.32),((.89+.185,1.02+.185) if pin<3 else (.185,)),
               .30,.37,lead,-1 if pin==1 else 1,'y',
               'onsemi p9. Symmetric pitch extremes and minimum foot projection. Check standoff and tilt.')
    if code in ('25LC256-I/SN','2EDN8534FXTMA1'):
        sign=-1 if pin<=4 else 1
        y=((pin if pin<=4 else 9-pin)-2.5)*1.27
        if code=='25LC256-I/SN':
            return longitudinal(sign,y,(3.,),.40,.31,'x','formed lead',
                'Microchip pp21–22. Basic span. Process lead offset does not bound full true position.')
        return longitudinal(sign,y,(2.905,3.1),.41,.35,'x','formed lead',
                'Infineon p28. Symmetric span. Verify true position, standoff and foot angle.')
    if code=='SIT1602BI-22-33E-25.000000D':
        # Retain an area inside the outer flat half of the rounded foot,
        # avoiding the half-round nose, assumed reference L1 and corner.
        return Strip('conditional oscillator',(1.40,1.50),(1.00,),.18,.60,
               -1 if pin in (1,4) else 1,1 if pin in (1,2) else -1,'xy',
               'SiTime p11. Assumed inner strip near the outer edge with reference setback 0.1 mm. Check actual rounding.')
    if code=='IPT067N20NM6ATMA1':
        if pin==9:
            return Strip('power tab',(5.,),(3.5,),5.,7.,1,1,'xy',
                'Infineon p10. Conditional 5 × 7 mm inner rectangle of 6.55 × 7.50 mm main tab. Verify datum and mold flash.')
        # PG-HSOF-8-1 reference outline and STEP show a recess in the
        # middle of the toe. b2 describes that recess. Move the usable
        # rectangle past .23 plus the drawing's .10 general tolerance.
        # Retain the original .42 width inside the .70 minimum lead.
        return longitudinal(-1,(pin-4.5)*1.20,(5.74-.33,5.94-.33),1.-.33,.42,'x','power lead',
               'Infineon p10 and PG-HSOF-8-1 bottom view. Center on H. Skip the first 0.33 mm of L4 for the toe recess. Confirm flash, recess and pickup datum.')
    if code=='V10P10-M3/86A':
        if pin==3:
            return Strip('rectifier tab',(3.,),(1.5,),3.,3.,1,1,'xy',
                 'Vishay p4. Assume a centered inner 3 mm square on the cathode, outside both reliefs.')
        return longitudinal(-1,side*1.065,(3.175,3.325),.94,.50,'y','conditional rectifier lead',
                 'Vishay p4. Use nominal pitch, symmetric lead tips and a 0.50 mm wide assumed contact. Check width.')
    raise ValueError('No terminal scope for '+code)


def inscribed(pad,loss):
    x,y,w,h=pad['xywh']
    if pad['shape']=='CIRCLE' and w==h:
        r=(w/2.-loss)/math.sqrt(2.)
        u,v=r,r
    elif pad['shape'] in ('RECT','ROUNDRECT'):
        trim=loss+pad['corner_mm']*(1.-math.sqrt(.5))
        u,v=w/2.-trim,h/2.-trim
    else:
        raise ValueError('No inner rectangle for '+pad['shape'])
    return x-u,y-v,x+u,y+v


def common(a,b):
    return max(a[0],b[0]),max(a[1],b[1]),min(a[2],b[2]),min(a[3],b[3])


def regions(part,pad,process,paste):
    """Do not count paste centered elsewhere or bridge separate windows."""
    copper=inscribed(pad,process.edge)
    for m in part['pads']:
        if 'F.Mask' not in m['layers']:
            continue
        exposed=common(copper,inscribed(m,process.mask-m['mask_margin_mm']))
        if exposed[2]<=exposed[0] or exposed[3]<=exposed[1]:
            continue
        if not paste:
            yield exposed
            continue
        for screen in part['pads']:
            if 'F.Paste' not in screen['layers']:
                continue
            if screen['paste_margin_mm']!=[0.,0.]:
                raise ValueError('Changed area reduction')
            joint=common(exposed,inscribed(screen,process.paste))
            if joint[2]>joint[0] and joint[3]>joint[1]:
                yield joint
