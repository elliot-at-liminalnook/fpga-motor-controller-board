"""Local KiCad pads. Standard footprints refer to the official KiCad 10 library."""
from pathlib import Path
from design import HERE, CAD, LIB

SYS = Path('/usr/share/kicad/footprints')


def start(name,note,cx,cy,bx,by,kind='smd'):
    return [f'(footprint "{name}" (version 20241229) (generator "revbh") (layer "F.Cu")',
            f'  (descr "{note}") (attr {kind})',
            f'  (property "Reference" "REF**" (at 0 {-cy-1.0:g}) (layer "F.SilkS") (effects (font (size 0.85 0.85) (thickness 0.15))))',
            f'  (property "Value" "{name}" (at 0 {cy+1.0:g}) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))',
            f'  (fp_rect (start {-cx:g} {-cy:g}) (end {cx:g} {cy:g}) (stroke (width 0.05) (type solid)) (fill no) (layer "F.CrtYd"))',
            f'  (fp_rect (start {-bx:g} {-by:g}) (end {bx:g} {by:g}) (stroke (width 0.1) (type solid)) (fill no) (layer "F.Fab"))']


def smt(n,x,y,w,h,lay='"F.Cu" "F.Mask" "F.Paste"'):
    return f'  (pad "{n}" smd rect (at {x:.5f} {y:.5f}) (size {w:g} {h:g}) (layers {lay}))'


def rounded(n,x,y,w,h,lay='"F.Cu" "F.Mask" "F.Paste"'):
    """TI 0.05 mm typical corner radius, independent of pad aspect ratio."""
    rect=smt(n,x,y,w,h,lay)
    return rect[:-1].replace('smd rect','smd roundrect')+f' (roundrect_rratio {.05/min(w,h):.9g}))'


def mark(x,y):
    return f'  (fp_circle (center {x:g} {y:g}) (end {x+.21:g} {y:g}) (stroke (width 0.12) (type solid)) (fill solid) (layer "F.SilkS"))'


def so(name,n,pitch,row,w,h,bx,by,note):
    cx,cy = round(row/2+w/2+.30,2),round(by/2+.33,2)
    out = start(name,note,cx,cy,bx/2,by/2)
    out.append(mark(-row/2,-cy+.06))
    land=smt if name in ('TI_DWV0008A','Infineon_PG-DSO-8') else rounded
    for i in range(n//2):
        y = (i-(n/2-1)/2)*pitch
        out.extend([land(i+1,-row/2,y,w,h),land(n-i,row/2,y,w,h)])
    return out


def hsof():
    """Eight separate leads, equivalent outside envelope to KiCad PG-HSOF-8-1. Tab faces +X."""
    out = start('PG_HSOF8','IPT067N20NM6 p10, numbered contacts. PG-HSOF-8-1 mask and stencil. Check process tolerances',7,5.5,5.2,4.95)
    out.append(mark(-5.25,-5.12))
    for i in range(8):
        out.append(smt(i+1,-5.25,-4.2+1.2*i,2.8,.8,'"F.Cu"'))
        out.append(smt('',-5.25,-4.2+1.2*i,2.8,.8,'"F.Mask"'))
        out.append(smt('',-5.30,-4.2+1.2*i,2.7,.8,'"F.Paste"'))
    # Open the common inner edge of the seven source leads. This excludes
    # pin 1, the gate. The copper connection is checked in the filled board.
    out.append(smt('',-4.25,.60,.80,7.60,'"F.Mask"'))
    out.append(smt(9,2.65,0,8.0,10.10,'"F.Cu"'))
    # The filled copper tab encloses the maker's three widths. Use exact
    # mask-only pads instead of applying the board's 25 µm mask expansion.
    for x,w,h in [(.50,3.70,9.70),(3.75,2.80,8.70),(5.90,1.50,10.10)]:
        out.append(smt('',x,0,w,h,'"F.Mask"'))
    # Infineon PG-HSOF-8-1, 42 circular apertures. The lead center
    # is our coordinate datum. Do not print outside the notched tab.
    for j in range(6):
        for k in range(8):
            if j in (1,2,3) and k in (0,7):
                continue
            x,y=5.83-1.2*j,-4.2+1.2*k
            out.append(f'  (pad "" smd circle (at {x:g} {y:g}) (size 1 1) (layers "F.Paste"))')
    return out


def gh(n):
    """JST eGH pp 2–3. Mounting view rotated so pin 1 is at lower left."""
    span=(n-1)*1.25/2
    body=span+2.25
    out=start(f'JST_GH_{n:02d}','JST GH top entry, drawing p2. Separate floating tab lands',
              span+2.90,3.345,body,2.125)
    out[-1]=f'  (fp_rect (start {-body} -2.5) (end {body} 1.75) (stroke (width 0.1) (type solid)) (fill no) (layer "F.Fab"))'
    out.append(mark(-span-.84,2.48))
    # Rounded corners, same layout envelope as the standard library. Do not
    # assign an internal electrical connection to the two mechanical tabs.
    def land(k,x,y,w,h):
        return (f'  (pad "{k}" smd roundrect (at {x:g} {y:g}) (size {w:g} {h:g}) '
                '(layers "F.Cu" "F.Mask" "F.Paste") (roundrect_rratio 0.25))')
    out.extend(land(i+1,i*1.25-span,1.95,.6,1.7) for i in range(n))
    out.extend(land(tag,s*(span+1.85),-1.40,1,2.8) for tag,s in [('M1',-1),('M2',1)])
    # Mark the top and two ends of the body above the row of terminals.
    for a,b in [((-span-1.,-2.56),(span+1.,-2.56)),
                ((-body,0.40),(-body,1.84)),((body,.40),(body,1.84))]:
        out.append(f'  (fp_line (start {a[0]:g} {a[1]:g}) (end {b[0]:g} {b[1]:g}) (stroke (width 0.12) (type solid)) (layer "F.SilkS"))')
    return out


def dda():
    """TI DDA0008B. The regulator EP is mask defined. See LM5013 pp36–37."""
    out=so('TI_DDA0008B',8,1.27,5.40,1.55,.60,3.9,4.9,
           'DDA0008B 4214849/B. 0.125 mm stencil example. Confirm solder window')
    out.append(smt(9,0,0,2.95,4.9,'"F.Cu"'))
    for layer in ('F.Mask','F.Paste'):
        out.append(rounded('',0,0,2.71,3.40,'"'+layer+'"'))
    return out


def rmq():
    """DP83825I pp97–98. TI 4221088/B. No open holes in the pad."""
    out=start('TI_RMQ0024A','TI RMQ0024A 0.10 mm stencil example',2.10,2.10,1.5,1.5)
    out.append(mark(-1.85,-1.69))
    for side in range(4):
        for n in range(6):
            if n==5:
                x,y,w,h=-1.325,1.325,.25,.25
            else:
                x,y,w,h=-1.475,[-.9,-.5,0,.5,.9][n],.45,(.4 if n==2 else .2)
            for _ in range(side):
                x,y,w,h=y,-x,h,w
            out.append(rounded(1+6*side+n,x,y,w,h))
    out.extend([rounded(25,0,0,1.90,1.90,'"F.Cu" "F.Mask"'),rounded('',0,0,1.71,1.71,'"F.Paste"')])
    return out


def jack():
    """Würth 7499010121A rev 003.001 p1. Port faces +X. Anchor pin 1."""
    out=start('RJ45_Wuerth_7499010121A','Wurth rev 003.001 16.00 shield hole span',
              13.3,8.6,12.7,8.05,'through_hole')[:-2]
    def line(layer,a,b,width):
        x,y=a
        u,v=b
        out.append(f'  (fp_line (start {x:g} {y:g}) (end {u:g} {v:g}) '
                   f'(stroke (width {width:g}) (type solid)) (layer "{layer}"))')
    def perimeter(layer,polygon,width):
        for a,b in zip(polygon,polygon[1:]+polygon[:1]):
            line(layer,a,b,width)
    # Length 25.4. Mouth lip projects 10.8 beyond the locating holes.
    perimeter('F.Fab',[(-5.71,-3.605),(19.69,-3.605),(19.69,12.495),(-5.71,12.495)],.1)
    perimeter('F.CrtYd',[(-6.21,-4.11),(4.24,-4.11),(4.24,-5.16),(7.44,-5.16),(7.44,-4.11),
                         (20.19,-4.11),(20.19,13.00),(7.44,13.00),(7.44,14.05),(4.24,14.05),
                         (4.24,13.00),(-6.21,13.00)],.05)
    out.append(mark(-1.3,0))
    for y in (-3.74,12.63):
        line('F.SilkS',(-5.85,y),(4.3,y),.12)
        # End before the board edge. The jack projects through the panel.
        line('F.SilkS',(7.4,y),(15.4,y),.12)
    line('F.SilkS',(-5.85,-3.74),(-5.85,12.63),.12)
    def hole(number,x,y,dia,land):
        kind='np_thru_hole' if number=='' else 'thru_hole'
        shape='rect' if number==1 else 'circle'
        out.append(f'  (pad "{number}" {kind} {shape} (at {x:g} {y:g}) (size {land:g} {land:g}) '
                   f'(drill {dia:g}) (layers "*.Cu" "*.Mask"))')
    for n in range(8):
        hole(n+1,0 if n%2==0 else 2.54,n*1.27,.9,1.6)
    for n,y in enumerate([-1.02,1.52,7.37,9.91]):
        hole(n+9,-4.83,y,1.02,1.72)
    for y in (-1.27,10.16):
        hole('',8.89,y,3.25,3.25)
    for y in (-3.555,12.445):
        hole('SH',5.84,y,1.60,2.20)
    return out


def kemet_fo(case):
    """KEMET C1012 (10/25) p13 Table 3B. Flexible termination, density B."""
    center,length,width,v1,v2,bx,by={
        # The maker's 0.54 gap violates the 0.60 DC rule. Preserve pad size and
        # courtyard clearance. Increase pitch 0.12 to give 0.66 mm separation.
        '0805':(.95,1.24,1.56,3.69,2.11,2.,1.25),
        '1210':(1.49,1.42,2.91,4.95,3.41,3.30,2.60)
    }[case]
    note='KEMET C1012 FO-CAP flexible termination, Table 3B density B'
    a=start(f'KEMET_C_{case}_FO',note+(' with 1.90 pitch for DC clearance' if case=='0805' else ''),
            v1/2,v2/2,bx/2,by/2)
    return a+[smt(1,-center,0.,length,width),smt(2,center,0.,length,width)]


def kemet_1206():
    """KEMET C1003 p12 and C1010 p9 Table 3, density B."""
    a=start('KEMET_C_1206_B','KEMET C1003/C1010 standard termination, Table 3 density B',
            2.35,1.15,1.60,.80)
    return a+[smt(1,-1.50,0.,1.15,1.80),smt(2,1.50,0.,1.15,1.80)]


def panasonic(manual):
    """ERJ-P08. Fixed resistors catalog p82. The base stencil omits R2304."""
    name='Panasonic_ERJP08'+('_manual' if manual else '')
    lay='"F.Cu" "F.Mask"' if manual else '"F.Cu" "F.Mask" "F.Paste"'
    note='ERJP 1206, 2.00 gap, 4.40 outside, 1.60 wide'+('. Optional, no paste' if manual else '')
    body=start(name,note,2.45,1.07,1.6,.8)
    return body+[rounded(n,x,0,1.2,1.60,lay) for n,x in ((1,-1.60),(2,1.60))]


def custom_lands():
    # Nexperia SOD123F reflow drawing, p5. Copper extends beyond
    # the paste. Maintain the original centers. No via in these pads.
    neg=start('Nexperia_BAT54H','BAT54H p5 fig 5. 1.20 mm copper, 1.10 mm paste. Pin 1 band',
              2.25,1.10,1.3,.80)
    for n,x in [(1,-1.4),(2,1.4)]:
        neg.extend([smt(n,x,0,1.2,1.2,'"F.Cu" "F.Mask"'),smt('',x,0,1.1,1.1,'"F.Paste"')])
    neg+=['  (fp_line (start -0.84 -0.80) (end -0.84 0.80) (stroke (width 0.19) (type solid)) (layer "F.Fab"))',
          '  (fp_line (start -1.95 -0.90) (end -0.83 -0.90) (stroke (width 0.16) (type solid)) (layer "F.SilkS"))']
    z=start('onsemi_CASE318','BZX84C12LT1G rev 24 CASE 318 AV p9. Pin 1 anode, pin 3 cathode',
            1.71,1.79,.65,1.45)
    z.extend([smt(1,-.975,-.95,.95,.56),smt(2,-.975,.95,.95,.56),smt(3,.975,0,.95,.56),
              mark(-1.35,-1.61)])
    bead=start('Murata_BLM21PG','JENF243A-0005Y-01 p7. 1.20 mm gap, 3.20 mm outside. 35 um copper',
               1.85,1.,1.,.625)
    bead.extend([smt(1,-1.1,0,1.,1.),smt(2,1.1,0,1.,1.)])
    fast=start('D_SOD-323_Vishay','Vishay 86453 p4. Cathode bar at pin 1',1.85,.93,.975,.675)
    fast+=[smt(1,-1.20,0,.8,.6),smt(2,1.20,0,.8,.6),
           '  (fp_line (start -0.72 -0.65) (end -0.72 0.65) (stroke (width 0.19) (type solid)) (layer "F.Fab"))',
           '  (fp_line (start -1.56 -0.69) (end -0.73 -0.69) (stroke (width 0.18) (type solid)) (layer "F.SilkS"))']
    wel=start('TFT_WEL1206','TFT-DMS-614-2 D1WEL short side p6 recommended pads',2.65,1.2,1.65,.85)
    wel+=[smt(1,-1.50,0,1.8,1.84),smt(2,1.50,0,1.8,1.84)]
    hole=start('Primer_1.7','Sipeed Primer 25K SOM baseboard clearance hole',1.45,1.45,1.1,1.1,'through_hole')
    hole+=['  (pad "" np_thru_hole circle (at 0 0) (size 1.7 1.7) (drill 1.7) (layers "*.Cu" "*.Mask"))']
    l = start('SRP1265A','Bourns SRP1265A p1 recommended layout, 14.2 outside 8.0 gap 5.0 high',7.45,6.85,6.75,6.25)
    l += [smt(1,-5.55,0,3.10,5),smt(2,5.55,0,3.10,5)]
    d = start('TI_DCK0003A','TI TPD2E007 DCK0003A example board layout',1.85,1.30,.625,1)
    d += [rounded(1,-1.10,-.65,.95,.40),rounded(2,-1.10,.65,.95,.40),rounded(3,1.10,0,.95,.40),
          mark(-1.58,-1.22)]
    tv = start('TI_DQA0010A','TI SLVSBO7O DQA0010A USON pp29-30, ground stencil reduced to 0.36 mm',1.0,1.5,.50,1.25)
    tv.append(mark(-.66,-1.47))
    for i in range(5):
        for num,x in [(i+1,-.4175),(10-i,.4175)]:
            if i==2:
                tv.append(rounded(num,x,0,.565,.40,'"F.Cu" "F.Mask"'))
                tv.append(rounded('',x,0,.565,.36,'"F.Paste"'))
            else:
                tv.append(rounded(num,x,(i-2)*.50,.565,.20))
    return [gh(n) for n in (4,6,8,12)]+[hsof(), dda(), rmq(), jack(), fast, neg, z, bead, wel, l, d, tv, hole,
            panasonic(False),panasonic(True),kemet_fo('0805'),kemet_fo('1210'),kemet_1206(),
            so('Infineon_PG-DSO-8',8,1.27,5.53,1.47,.65,3.94,4.93,'2EDN8534F revision 1.0 p29 figure 25'),
            so('TI_PW0020A',20,.65,5.8,1.5,.45,4.4,6.5,'TI SN74LVC244A PW0020A example board layout'),
            so('TI_DWN0036A',36,.65,9.95,1.85,.45,7.50,12.83,'TI SLUSF10B DWN0036A example board layout p54, mm'),
            so('TI_RZE0008A',8,.50,.825,.575,.25,1.00,2.00,
               'TI SLVSG98B RZE0008A 4228328/A pp38-40, 0.10 mm stencil example'),
            so('TI_DWV0008A',8,1.27,10.9,1.80,.60,7.50,5.85,'TI AMC1306M05 and AMC23C12 DWV0008A example board layout')]


def write(c,where=CAD):
    directory = where/(LIB+'.pretty')
    directory.mkdir(parents=True, exist_ok=True)
    for src in custom_lands():
        name=src[0].split('"')[1]
        (directory/(name+'.kicad_mod')).write_text('\n'.join(src+[')'])+'\n')
    libs={LIB:'$'+'{KIPRJMOD}/'+directory.name}
    libs['MountingHole']='$'+'{KICAD10_FOOTPRINT_DIR}/MountingHole.pretty'
    for land in sorted(set(p.land for p in c.parts.values())):
        lib,name = land.split(':')
        file=name+'.kicad_mod'
        if lib in ('channel','dual'):
            # First-party generators in /board/channel and /board/dual, never modify their files.
            (directory/file).write_bytes((HERE.parent/lib/(lib+'.pretty')/file).read_bytes())
        elif lib=='bh':
            assert (directory/file).is_file(),land
        else:
            assert (SYS/(lib+'.pretty')/file).is_file(),land
            libs[lib]='$'+'{KICAD10_FOOTPRINT_DIR}/'+lib+'.pretty'
    lines=['(fp_lib_table','  (version 7)']
    lines += [f'  (lib (name "{k}")(type "KiCad")(uri "{v}")(options "")(descr "RevB H"))' for k,v in sorted(libs.items())]
    (where/'fp-lib-table').write_text('\n'.join(lines+[')'])+'\n')
