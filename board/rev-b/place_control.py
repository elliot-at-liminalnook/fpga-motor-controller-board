"""Central low-voltage band. Component coordinates before any track generation."""
from layout import Cell,H,W
from module import commands,sense,safe

X,Y=192,121
SOCKET_HALF=6.985
HALF_SPAN=9.525


def chain(c):
    p=c.part
    p('PORT',8.9,4.65)
    p('ES1',6.25,10.65)
    p('ES2',11.55,10.65)
    for j,tag in enumerate(['STOP','EXTERNAL','HELD','KEY']):
        x=2.9+4*j
        for i,stem in enumerate(['OUT','IN','DOWN','F']):
            p(stem+tag,x,14+2.05*i,180 if i==0 else 0)
    p('FILTER',8.9,27.5)
    p('CFILTER',11.8,23.45,180)
    for j,row in enumerate([['PEER','MON1','MON2','MON3'],
                            ['MON4','MON5','TEST','CHECK'],
                            ['OUT','SEQ','CLOCK','RUN']]):
        for i,tag in enumerate(row):
            x,y=22.25+10*i,7+10*j
            p(tag,x,y)
            p('C'+tag,x+2.4,y-4.05,180)
    p('RTEST',47.25,15.1,-90)
    p('DELAY_TEST',47.25,18.6,-90)
    p('RARM',47.25,25.1,-90)
    p('CARM',47.25,28.6,-90)
    if c.name=='PERMITA':
        p('FAN',18,31.3,180)
    else:
        p('FAN',39.15,31.3)
    p('PROBE',58.2,27)


def proof(c):
    p=c.part
    p('RST',123.25,113)
    p('CRST',126.55,112.5,90)
    p('PU',124,116.3)
    p('CROSS',125.5,125.8)
    p('CCROSS',128.95,125.8,-90)
    for j in range(2):
        x=123.45+4.1*j
        p('T'+str(j),x,130)
        p('B'+str(j),x,132)
    p('AUX',124,122.8)
    for j,x in enumerate('AB'):
        s=1-2*j
        y=115+j*12
        p('WD'+x,135.45,y)
        p('CWD'+x,137.35,y-3,180)
        p('WT'+x,142.05,y-2.1)
        p('CWT'+x,139.35,y,-90)
        p('RWD'+x,131.5,y,-90)
        yy=94+54*j
        p('Z'+x,175,yy)
        p('CZ'+x,177.9,yy-4.05,180)
        for i,net in enumerate(['PH_OK','DRV_OK','READY','AUX_PWR_OK']):
            p(x+net,182.45,79+78*j+2*i)
    for i,tag in enumerate(['PRE','WAKE']):
        p(tag,151,115+11*i)
        p('C'+tag,153.9,110.95+11*i,180)
    p('EN',151,130.35)
    p('GO',145,126,90)


def support(c):
    p=c.part
    p('PORT',110,112.35)
    p('ES',110,118)
    for i in range(4):
        x=104+4*i
        p('R'+str(i),x,121.15,180)
        p('PD'+str(i),x,123.2)
    p('RUN',109.95,129.25)
    p('CRUN',112.85,125.3,180)
    p('SAFEB',116.5,128)
    p('SAFEA',116.5,130.2)


def module(c):
    p=c.part
    p('J2',0,-SOCKET_HALF)
    p('J1',0,SOCKET_HALF)
    p('B23',-6.35,-10.5)
    p('B5',5.55,-10.5,180)
    p('B5B',6.5,-13.3,180)
    p('B3',1.8,-10.5,180)
    p('B01',-4.05,11.65)
    p('B67',-7.6,11.65,180)
    p('BB',-5.95,14.2,180)
    c.l.holes([c.coord(i*HALF_SPAN,j*SOCKET_HALF) for i in [-1,1] for j in [-1,1]],small=True)


def interface(c):
    p=c.part
    p('BUF',172.25,120.75,180)
    p('CU',169.35,125.6)
    for j,tag in enumerate(safe):
        p('DN'+tag,178.5,113+2.05*j)
    for j,tag in enumerate(['UPREADY','DNREADY','UPDONE','DNDONE']):
        p(tag,165.7,116+2*j)
    for j,tag in enumerate(sense):
        p(tag,190+j*1.65,137.25,90)
    for j,tag in enumerate(['SC','SL','SLP','SER']):
        p(tag,170+3.8*j,131,180 if tag=='SLP' else 0)
    for j,tag in enumerate(commands):
        p(tag,173.5+(j%3)*4,102.75+2.15*((j%6)//3)+35.85*(j//6),180)


def jtag(c):
    p=c.part
    p('J',197.25,81.6)
    p('ES',197.8,87.4)
    p('REF',189.2,85.6)
    p('CREF',189.2,87.65)
    p('MODE',191.5,98.3)
    p('CLK',191.5,96.1)
    for j,tag in enumerate(['TCK','TDO','TDI','TMS']):
        p(tag,193.8+2.25*j,91.35,-90)


def chain_readout(c):
    p=c.part
    for j,(x,y) in enumerate([(172.5,84.25),(172.5,159),(159.8,120.75),(92,85.25),(91,144)]):
        p('SR'+str(j),x,y)
        p('C'+str(j),x+2.9,y-4.1,180)


def clock(c):
    p=c.part
    p('CLK',202.8,99.75,180)
    p('CCLK',199.9,104.75)
    p('HF',203.4,104.75)
    p('ZERO',206.3,94.75,180)
    for i in range(6):
        lane=2-i if i<3 else i-3
        p('LINE'+str(i),196.5+12.65*(i//3),97.55+2.2*lane,180 if i<3 else 0)


def position(b):
    chain(Cell(b,'PERMITA',103,76))
    chain(Cell(b,'PERMITB',164,H-76,180))
    proof(Cell(b,'PROOF'))
    support(Cell(b,'HOLD'))
    module(Cell(b,'SOM',X,Y))
    interface(Cell(b,'IO'))
    clock(Cell(b,'CLK'))
    jtag(Cell(b,'JTAG'))
    chain_readout(Cell(b,'SCAN'))
