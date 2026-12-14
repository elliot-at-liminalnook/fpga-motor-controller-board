"""Top assembly markings. All dimensions and anchor offsets are in mm."""
import pcbnew as k

# Text remains upright from the component side on both halves.
PORTS={
    'PERMITA.PORT':('A PERMIT',-1),
    'PERMITB.PORT':('B PERMIT',1),
    'HOLD.PORT':('HOLD',-1),
    'SENSA.ROTOR':('A MOTOR',-1),
    'SENSB.ROTOR':('B MOTOR',1),
    'SENSA.OUTPUT':('A JOINT',-1),
    'SENSB.OUTPUT':('B JOINT',1),
    'CAN.JA':('CAN 1',1),
    'CAN.JB':('CAN 2',1),
    'JTAG.J':('JTAG',-1),
}
PROBES={
    'BR_I':('BR I',0.,-1.9),
    'BR_V':('BR V',0.,1.9),
    'D1_CALL':('CALL1',0.,-1.9),
    'D2_CALL':('CALL2',0.,1.9),
    'A_RUN':('A RUN',.55,-1.9),
    'B_RUN':('B RUN',-.55,1.9),
    'LINK_LED':('LED',0.,1.9),
    'DRV15':('15V',0.,1.9),
    'SAFE12':('12V',0.,1.9),
    '5V':('5V',1.25,1.85),
    '3V3':('3V3',0.,1.9),
    'GND':('0V',0.,1.75),
}


def marks(b):
    """Place text relative to component centers and physical pad locations."""
    from layout import xy
    for key,fp in sorted(b.placed.items()):
        p=b.c.parts[key]
        x,y=xy(fp.GetPosition())
        if p.mpn=='B40910A0107M100':
            for n,net,label in [(1,'LINK','+'),(2,'GND','-')]:
                pad=b.pad(key,n)
                if pad.GetNetname()!=net:
                    raise ValueError('Unexpected capacitor orientation '+key)
                xp,yp=xy(pad.GetPosition())
                yield key,label,xp,yp+(6.70 if y<121 else -6.70),1.20
        elif p.mpn=='WIRE_6MM2':
            value=b.pad(key,1).GetNetname()
            if key.startswith('IN.'):
                label={'FEED':'IN +','GND':'IN -'}[value]
                yield key,label,x,y+(-5.55 if y<121 else 5.55),1.30
            elif key.startswith(('D1.','D2.')):
                name=key[:2]
                label={'LINK':' +',name+'_SW':' SW'}[value]
                yield key,'BR'+name[-1]+label,x,y+(-5.55 if y<121 else 5.55),1.15
            else:
                motor=key[:2]
                if value!=motor+'_MOTOR':
                    raise ValueError('Review winding label '+key)
                yield key,motor[0]+'-'+motor[1],x+(-6.62 if y<121 else 6.62),y,1.30
        elif key in PORTS:
            label,dy=PORTS[key]
            yield key,label,x,y+dy*4.35,1.
        elif p.mpn=='TEST_PAD':
            label,dx,dy=PROBES[b.pad(key,1).GetNetname()]
            yield key,label,x+dx,y+dy,.85
    yield 'board','REV B-H   HOLD',25.,88.,1.40


def apply(b):
    from layout import mm,pt
    items=list(marks(b))
    if len(items)!=69 or len({(x,y) for _,_,x,y,_ in items})!=len(items):
        raise ValueError('Check all terminal, capacitor, probe and connector markings')
    for name,label,x,y,size in items:
        text=k.PCB_TEXT(b.pcb)
        text.SetLayer(k.F_SilkS)
        text.SetText(label)
        text.SetTextSize(pt(size,size))
        text.SetTextThickness(mm(round(.16*size,3)))
        text.SetPosition(pt(x,y))
        b.pcb.Add(text)
