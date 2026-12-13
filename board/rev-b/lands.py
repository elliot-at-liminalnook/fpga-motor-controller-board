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


def mark(x,y):
    return f'  (fp_circle (center {x:g} {y:g}) (end {x+.21:g} {y:g}) (stroke (width 0.12) (type solid)) (fill solid) (layer "F.SilkS"))'


def so(name,n,pitch,row,w,h,bx,by,note):
    cx,cy = round(row/2+w/2+.30,2),round(by/2+.33,2)
    out = start(name,note,cx,cy,bx/2,by/2)
    out.append(mark(-row/2,-cy+.06))
    for i in range(n//2):
        y = (i-(n/2-1)/2)*pitch
        out.extend([smt(i+1,-row/2,y,w,h),smt(n-i,row/2,y,w,h)])
    return out


def hsof():
    """Eight separate leads, equivalent outside envelope to KiCad PG-HSOF-8-1. Tab faces +X."""
    out = start('PG_HSOF8','IPT067N20NM6 p10, source lands separate for return routing. Validate stencil',7,5.5,5.2,4.95)
    out.append(mark(-5.25,-5.12))
    for i in range(8):
        out.append(smt(i+1,-5.25,-4.2+1.2*i,2.8,.8))
    out.append(smt(9,2.65,0,8.0,10.10,'"F.Cu" "F.Mask"'))
    for x in [-.35,1.65,3.65,5.65]:
        for y in [-3.75,-1.25,1.25,3.75]:
            out.append(smt('',x,y,1.65,2.10,'"F.Paste"'))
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


def custom_lands():
    wel=start('TFT_WEL1206','TFT-DMS-530-1 WEL short side p6 recommended pads',2.65,1.2,1.65,.85)
    wel+=[smt(1,-1.50,0,1.8,1.84),smt(2,1.50,0,1.8,1.84)]
    hole=start('Primer_1.7','Sipeed Primer 25K SOM baseboard clearance hole',1.45,1.45,1.1,1.1,'through_hole')
    hole+=['  (pad "" np_thru_hole circle (at 0 0) (size 1.7 1.7) (drill 1.7) (layers "*.Cu" "*.Mask"))']
    l = start('SRP1265A','Bourns SRP1265A p1 recommended layout, 14.2 outside 8.0 gap 5.0 high',7.45,6.85,6.75,6.25)
    l += [smt(1,-5.55,0,3.10,5),smt(2,5.55,0,3.10,5)]
    d = start('TI_DCK0003A','TI TPD2E007 DCK0003A example board layout',1.85,1.30,.625,1)
    d += [smt(1,-1.10,-.65,.95,.40),smt(2,-1.10,.65,.95,.40),smt(3,1.10,0,.95,.40),
          mark(-1.58,-1.22)]
    tv = start('TI_DQA0010A','TI SLVSBO7O DQA0010A USON p29 layout',1.0,1.5,.50,1.25)
    tv.append(mark(-.66,-1.47))
    for i in range(5):
        for num,x in [(i+1,-.4175),(10-i,.4175)]:
            tv.append(smt(num,x,(i-2)*.50,.565,.40 if i==2 else .20))
    return [gh(n) for n in (4,6,8,12)]+[hsof(), wel, l, d, tv, hole,
            so('TI_PW0020A',20,.65,5.8,1.5,.45,4.4,6.5,'TI SN74LVC244A PW0020A example board layout'),
            so('TI_DWN0036A',36,.65,9.95,1.85,.45,7.50,12.83,'TI SLUSF10B DWN0036A example board layout p54, mm'),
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
