"""Layout of the branch entry, brake loads, supplies and supervisory circuits."""
from layout import Cell,H,BAY


def sink(c):
    p=c.part
    p('RP',45,10)
    p('RN',29,10)
    p('Q',30,24.5,90)
    p('CLAMP',42,24.5,-90)
    p('GS',26.55,33.2)
    p('RG',21.6,29.75)
    p('DRV',14.6,30.4)
    p('CDRV',19.55,32.85,-90)
    p('CR',15.85,34.6)
    p('CBUS',36,33.7,180)
    p('CHF',36,36.6,180)
    p('CL',36,44.75,180)
    p('REF',5.5,46.9,180)
    p('ZB',5.5,50)
    p('CZ',5.5,43.8)
    p('CMP',13.25,45.5)
    p('CCMP',16.4,41.55,180)
    p('A',5.25,37.5)
    p('B',5.25,39.5,180)
    p('C',5.25,41.5)
    p('HY',9,50,-90)
    p('PU',10,40,180)
    p('FILTER',11,50,-90)
    p('TEST',9.5,36.4)
    p('OPEN1',22.5,36.8)
    p('OPEN2',22.5,39)
    p('OPEN3',19.1,47.3,-90)
    p('OPEN',21.05,47.3,-90)
    p('PULL',19.9,43,180)


def entry(c):
    # Local y=0 is the middle line of the board.
    p=c.part
    for i,a in enumerate((-1,1),1):
        p('PL'+str(i),17.5,a*6)
        p('RT'+str(i),6,a*6)
        p('CL'+str(i),38,a*20,180)
    p('SH',27.5,0)
    p('CUR',27.5,-8.25,90)
    p('CI',27.5,-13.35,180)
    p('ZH',28.35,-15.6,180)
    p('ZL',25.05,-15.6,180)
    p('V1',42,-8.5)
    p('V2',45.85,-8.5)
    p('V3',49.7,-8.5)
    p('VFLT',49.7,-6.5)
    p('TV',46,-3.7)
    p('TI',32,-9.8)
    for i in range(4):
        p('BLEED'+str(i),9+i*6,20.75)


def primary(c):
    # Origin on power IC, switch at upper right, feedback below.
    p=c.part
    main=c.name=='DRV'
    p('REG',0,0)
    p('RON',-2.45,4,-180)
    p('BST',5.15,-1.4,90)
    p('TOP',3.4,6,180)
    p('BOT',3.4,4)
    p('INJ',7.45,1.35,-90)
    p('RIP',9.05,4)
    p('CP',6.9,6,180)
    p('L',16.6,-5.15)
    p('HF',-5.3,-1.05,90)
    for i in range(4 if main else 3):
        p('IN'+str(i),-8.55-i*3.8,-1.05,90)
    for i in range(2):
        p('OUT'+str(i),26.5+3.7*i,-5.15,-90)
    if main:
        p('D',1.55,-5.95,90)
        p('ENH',3.4,8,180)
        p('ENL',3.4,10)
    else:
        p('PG',-2,6.5)
    p('TP',24.2,3.3)


def secondary(c):
    p=c.part
    p('U5',0,0)
    p('HF',-2.45,.6,-90)
    p('CIN',-5.25,.6,-90)
    p('BST',2.65,.15,-90)
    p('SS',.15,-2.75)
    p('TOP',4.2,-4.65,180)
    p('BOT',4.2,-2.7)
    p('L',8.7,2.75)
    p('OUT0',15.6,2.75,-90)
    p('OUT1',19.25,2.75,-90)
    p('TP5',13,-3)
    p('U3',23.5,1.3)
    p('CIN3',22.4,-1.85)
    p('HF3',21.6,1.325,-90)
    p('FT',25.7,4.75,180)
    p('FB',22.59,4.75,180)
    p('L3',29.8,.2)
    p('COUT3',34.75,.96,-90)
    p('PG',22.25,-4.45)
    p('TP3',33.55,4.8)
    p('TG',29.6,-4.8)
    p('SEQ',14,-9.1,180)
    p('UT',9.65,-9.1)
    p('UB',9.65,-11.1,180)
    p('PU',18.85,-10.15,180)
    p('ENH',18.85,-8.15)
    p('ENL',22.35,-8.15)
    p('CSEQ',12.35,-6.18,180)
    p('WAIT',12.8,-12.15)


def window(c):
    p=c.part
    p('REF',16,26.5)
    p('ZB',11.75,26.5)
    p('CZ',20.3,26.5)
    for i,(tag,divs,ok) in enumerate([('LINK','LL LH VH VL','VOK LOK'),
                                      ('AMPS','SH SL','IOK BOK'),('DC','DL DH FH FL','DCOK')]):
        y=4+i*15.6
        p(tag,16,y)
        p('C'+tag,10.85,y-1,-90)
        for j,z in enumerate(divs.split()):
            # Comparator input pairs flank each IC, split HV dividers farthest away.
            side=1 if j>=2 or i==1 else -1
            x=16+side*8
            y0=y-3.3+6.7*(j%2)
            p(z+'0',x+side*(3.7 if z.startswith('L') else 0),y0,180 if side==1 else 0)
            if z.startswith('L'):
                p(z+'1',x,y0,180 if side==1 else 0)
            p(z+'R',x,y0+2,0 if side==1 else 180)
            p(z+'F',x,y0+4,0 if side==1 else 180)
        for j,z in enumerate(ok.split()):
            p(z,14.25+3.5*j,y-4)
    # Keep the reference between the windows and away from the entry divider.
    for j,k in enumerate(['UP','MID','LOW','IS','IF']):
        p(k,7.1,15.7+2*j,180 if k in ('LOW','IF') else 0)
    # Balance clearance to the LM2901 and the LM4050 including TI's mold limits.
    p('FAIL',15.7,23.55)


def thermal(c):
    p=c.part
    for i in range(3):
        k='PAIR'+str(i)
        y=6+i*15
        p(k,9,y)
        p('C'+k,4,y-1,-90)
        for j,z in enumerate(('AU','AV','AW','BU','BV','BW')[2*i:2*i+2]):
            p('P'+z,6.75+4.5*j,y+4)
            p('F'+z,6.75+4.5*j,y+6,180)
    for j,z in enumerate('HOTUP HOTDN HI BADUP BADDN LO PU'.split()):
        p(z,16.2,8+2*j,180 if z in ('HOTUP','BADUP') else 0)


def power_cells(b):
    return [Cell(b,'D1'),Cell(b,'D2',BAY,H,180),Cell(b,'IN',0,H/2),
            Cell(b,'DRV',23,163),Cell(b,'SAFE',23,76),Cell(b,'DC',62,154),
            Cell(b,'LIMIT',50,96),Cell(b,'T',81,96)]


def position(b):
    stages={'D1':sink,'D2':sink,'IN':entry,'SAFE':primary,'DRV':primary,
            'DC':secondary,'LIMIT':window,'T':thermal}
    for c in power_cells(b):
        stages[c.name](c)
        missing={k for k in b.c.parts if k.startswith(c.name+'.')}-b.placed.keys()
        assert not missing,missing
