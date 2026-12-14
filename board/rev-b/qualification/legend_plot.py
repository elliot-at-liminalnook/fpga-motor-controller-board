"""Check legend meaning separately from the footprint and label generators.

KiCad places its plot coordinates in nanometers, with Y upwards. The
checker reads every plotted stroke of each board text, including signs,
and the orientation of the footprint markers at pin 1. It does not infer
whether an assembler can read the legend after soldering.
"""
from collections import Counter,defaultdict
import math
import re

from part_evidence import need,sets

PORTS={
 'J1601':'A PERMIT','J1701':'B PERMIT','J1801':'HOLD',
 'J1901':'A MOTOR','J1902':'A JOINT','J2001':'B MOTOR','J2002':'B JOINT',
 'J2301':'CAN 1','J2302':'CAN 2','J2701':'JTAG'}
WIRE={'J1001':'IN +','J1002':'IN -','J1003':'IN +','J1004':'IN -',
      'J1101':'BR1 +','J1102':'BR1 SW','J1201':'BR2 +','J1202':'BR2 SW',
      'J101':'A-U','J201':'A-V','J301':'A-W','J401':'B-U','J501':'B-V','J601':'B-W'}
PROBES={'BR_I':'BR I','BR_V':'BR V','A_RUN':'A RUN','B_RUN':'B RUN',
        'D1_CALL':'CALL1','D2_CALL':'CALL2','DRV15':'15V','SAFE12':'12V',
        'LINK_LED':'LED','GND':'0V','5V':'5V','3V3':'3V3'}


def terminals(board):
    """Match text to its physical target, with bounds to reject a swapped label."""
    out=[]
    def add(ref,key,text,x,y,radius):
        out.append((ref,key,text,x,y,radius))
    for ref,p in board.items():
        n={a['pin']:a for a in p['pads'] if a['pin']}
        if p['mpn']=='B40910A0107M100':
            for pin,net,label in [('1','LINK','+'),('2','GND','-')]:
                a=n[pin]
                need(a['net']==net,'Reversed capacitor '+ref)
                add(ref,pin,label,a['x'],a['y'],8.)
        elif p['mpn']=='WIRE_6MM2':
            label=WIRE[ref]
            if ref.startswith('J10') and len(ref)==5:
                net='FEED' if label.endswith('+') else 'GND'
            elif label.startswith('BR'):
                net='LINK' if label.endswith('+') else 'D'+label[2]+'_SW'
            else:
                net=label.replace('-','')+'_MOTOR'
            need(n['1']['net']==net,'Wrong lead at '+ref)
            add(ref,'1',label,p['x'],p['y'],7.5)
        elif p['mpn']=='TEST_PAD':
            add(ref,'1',PROBES[n['1']['net']],p['x'],p['y'],2.5)
        elif ref in PORTS:
            add(ref,'',PORTS[ref],p['x'],p['y'],5.)
    add('PCB','','REV B-H   HOLD',25.,88.,.01)
    return out


def sources(path):
    """Native text strokes, independent of the Gerber plotter."""
    import pcbnew as k
    b=k.LoadBoard(str(path))
    out=[]
    for item in b.GetDrawings():
        if item.GetLayer()!=k.F_SilkS:
            continue
        need(isinstance(item,k.PCB_TEXT) and not item.IsMirrored() and item.IsVisible()
             and item.GetTextAngle().AsDegrees()==0.,'Unexpected text or orientation')
        shape=item.GetEffectiveTextShape()
        parts=shape.GetSubshapes()
        segments=Counter()
        for i in range(len(parts)):
            need(parts[i].TypeName()=='SH_SEGMENT','Check non-stroke font')
            seg=k.Cast_to_SHAPE_SEGMENT(parts[i])
            a,z=seg.GetStart(),seg.GetEnd()
            segments[(a.x,a.y,z.x,z.y,seg.GetWidth())]+=1
        x,y=k.ToMM(item.GetPosition())
        need(segments and item.GetTextHeight()>=800000,'Missing strokes or small label')
        out.append((item.GetText(),x,y,segments))
    return out


def strokes(lines):
    """Read KiCad 10's two-aperture arc and line conventions. Reject unknown objects."""
    need(all(v in lines for v in ['%TF.FileFunction,Legend,Top*%','%FSLAX46Y46*%',
         '%TF.FilePolarity,Positive*%','%MOMM*%','M02*']),'Wrong legend layer or format')
    width={}
    tool=old=ref=None
    arc=region=False
    marks=defaultdict(list)
    text=Counter()
    for s in lines:
        if s.startswith(('%TF.','G04 ','%FS','%MO')) or s in ('M02*','G75*','%LPD*%'):
            continue
        if s=='G36*' or s=='G37*':
            region=s=='G36*'
        elif s in ('G01*','G02*'):
            arc=s=='G02*'
        elif s=='%TD*%':
            ref=None
        elif m:=re.fullmatch(r'%TO\.C,([A-Za-z0-9]+)\*%',s):
            ref=m[1]
        elif m:=re.fullmatch(r'%ADD(\d+)C,([0-9.]+)\*%',s):
            width[m[1]]=round(float(m[2])*1.e6)
        elif m:=re.fullmatch(r'D(\d+)\*',s):
            tool=width[m[1]]
        elif m:=re.fullmatch(r'X(-?\d+)Y(-?\d+)(?:I(-?\d+)J(-?\d+))?D0([12])\*',s):
            pt=int(m[1]),-int(m[2])
            if m[5]=='1':
                need(old and tool and arc==(m[3] is not None),'Missing stroke or arc definition')
                if ref:
                    center=(old[0]+int(m[3]),old[1]-int(m[4])) if arc else None
                    marks[ref].append((old,pt,center,region,tool))
                else:
                    need(not arc and not region,'Unexpected shape in board lettering')
                    text[(*old,*pt,tool)]+=1
            old=pt
        else:
            raise ValueError('Unrecognized legend command '+s[:90])
    need(not region and not arc,'Open region or arc')
    return text,marks

def target_rows(board,items,actual):
    """Use a one-to-one assignment, including separate + and - at every can."""
    nets=terminals(board)
    need(len(items)==len(nets) and items,'Wrong number of legend labels')
    need(len(actual)>0,'Missing legend')
    strokes_left=actual.copy()
    seen=set()
    rows=[]
    for ref,pin,required,x,y,reach in nets:
        candidates=[]
        for i,(word,xx,yy,obj) in enumerate(items):
            distance=math.dist((x,y),(xx,yy))
            if word!=required or distance>reach:
                continue
            if word in ('+','-') and (abs(xx-x)>.05 or not 5.8<abs(yy-y)<7.8):
                continue
            candidates.append(i)
        need(len(candidates)==1 and candidates[0] not in seen,'Missing, reused or ambiguous legend '+ref+' '+required)
        i=candidates[0]
        seen.add(i)
        word,xx,yy,obj=items[i]
        strokes_left.subtract(obj)
        rows.append(dict(ref=ref,pin=pin,kind='label',mark=word,x_mm=xx,y_mm=yy,
                         target_mm=round(math.dist((x,y),(xx,yy)),6),strokes=obj.total()))
    need(all(v==0 for v in strokes_left.values()),'Extra, modified or missing lettering stroke')
    return rows


def pin_marker(p,shapes):
    """Select the dot, triangle or line indicating the corner of pin 1.

    On a four-sided part, a first pin at one edge and the last pin on the
    adjacent edge share the same corner. Use that corner, not pad proximity.
    """
    ref=p['ref']
    pin=next(a for a in p['pads'] if a['pin']=='1')
    special=p['mpn'] in ('ADS7038IRTER','DP83825IRMQR')
    dots=[s for s in shapes if s[2]]
    fills=[s for s in shapes if s[3]]
    if dots:
        need(len(dots)==2 and dots[0][2]==dots[1][2] and dots[0][0]==dots[1][1] and
             dots[0][1]==dots[1][0] and all(t[4]==270000 for t in dots),'Broken indicator '+ref)
        mark='dot'
        raw=[dots[0][2]]
        used=dots
    elif fills:
        need(p['mpn']=='V10P10-M3/86A' and len(fills)==3 and
             all(s[1]==fills[(i+1)%3][0] for i,s in enumerate(fills)),'Wrong triangle '+ref)
        mark='triangle'
        raw=[s[0] for s in fills]
        used=fills
    else:
        is_socket=p['mpn'] in ('DF40C-60DS-0.4V(51)','SIT1602BI-22-33E-25.000000D')
        need(len(shapes)==(2 if is_socket else 1),'Check line mark '+ref)
        mark='corner' if is_socket else 'bar'
        used=shapes
        raw=[a for s in used for a in s[:2]]
        if p['mpn']=='SIT1602BI-22-33E-25.000000D':
            raw=[a for a in raw if raw.count(a)==2]
            need(len(raw)==2,'Missing oscillator corner')
    x,y=[sum(c)*1.e-6/len(raw) for c in zip(*raw,strict=True)]
    dx,dy=x-p['x'],y-p['y']
    vx,vy=pin['x']-p['x'],pin['y']-p['y']
    dist=math.hypot(x-pin['x'],y-pin['y'])
    if p['mpn']=='7499010121A':
        # This footprint is anchored on pin 1. The dot lies 1.30 mm to its left.
        need(abs(vx)+abs(vy)<.00001 and math.hypot(dx+1.30,dy)<.001,'Jack pin mark')
    else:
        need(dx*vx+dy*vy>0. and dist<2.15,'Wrong end or distance '+ref)
    if special:
        need(dx*vx>0. and dy*vy>0.,'Wrong QFN corner '+ref)
    else:
        others=[math.hypot(x-t['x'],y-t['y']) for t in p['pads']
                if t['pin'] not in ('1','') and t['pin'].isnumeric()]
        need(others and min(others)>dist,'Mark nearer a different terminal '+ref)
    return dict(ref=ref,pin='1',kind='orientation',mark=mark,x_mm=round(x,6),y_mm=round(y,6),
                target_mm=round(dist,6),strokes=len(used))


def check(board,pcb,legend):
    actual,graphics=strokes(legend.read_text().splitlines())
    need(all(r in board for r in graphics),'Extra symbol on component legend')
    records=target_rows(board,sources(pcb),actual)
    for r,p in sorted(board.items()):
        if r[0] in 'UDYQJ' and p['mpn']!='WIRE_6MM2':
            need(r in graphics,'Absent orientation mark '+r)
            records.append(pin_marker(p,graphics[r]))
    return records


def trial():
    """Run a quick source check before rebuilding the complete archive."""
    from inventory import BASE,BOARD,OUT
    from pathlib import Path
    import json
    import shutil
    import subprocess
    import tempfile
    with tempfile.TemporaryDirectory(dir=OUT) as tmp:
        folder=Path(tmp)
        path=folder/BOARD.name
        for f in [BOARD,BOARD.with_suffix('.kicad_pro')]:
            shutil.copy2(f,folder/f.name)
        subprocess.run(['kicad-cli','pcb','export','gerbers','-o',str(folder)+'/',
                '--layers','F.Silkscreen','--use-drill-file-origin','--no-protel-ext',str(path)],check=True)
        board=json.loads((OUT/'live'/'board.json').read_text())
        records=check(board,path,folder/(BASE+'-F_Silkscreen.gbr'))
        print('Preliminary only',Counter(v['kind'] for v in records),
              sum(v['strokes'] for v in records if v['kind']=='label'),'text strokes')


if __name__=='__main__':
    trial()
