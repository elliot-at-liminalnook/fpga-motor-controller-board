"""Sensor terminations, local ADC filters, PHY and cable entry."""
from layout import Cell,H,W


def sensor(c):
    p=c.part
    p('ROTOR',244.5,81.5)
    p('OUTPUT',262.5,81.5)
    for j,(z,x) in enumerate(zip('ABZMDJ',[238.7,242.3,245.9,249.5,264,260.2])):
        p('ES'+z,x,87.75,90)
    p('TVS',254.2,87.6)
    p('TA',236,92.4)
    p('TB',236,100)
    p('TZ',249.45,100,180)
    p('TD',249.45,92.4,180)
    p('RX',242.9,96.3)
    p('CRX',245.05,92.2,180)
    p('LPA',236.3,95,180)
    p('LPB',236.3,97.3,180)
    p('LPZ',249.3,97.3)
    p('LPD',249.3,95)
    p('PWR',225,82.5)
    p('LIM',228.7,83.75)
    p('CPWR',221.5,82.5,-90)
    p('SPLY',229,81.4)
    for j,tag in enumerate(['NTC','NTC_C','LOAD1','LOAD2','LOAD_C']):
        p(tag,255.4,92.7+2*j)
    for j,tag in enumerate(['SENS1','SENS2','SENS_C']):
        p(tag,228.7,87+2*j,180 if j==0 else 0)
    p('ADC',220.85,96.75)
    p('CA',220.55,100.6,-90)
    p('CD',224.1,96.75,-90)
    p('CDP',222.45,100.6,-90)
    p('RDO',224,94.05)
    p('CS',227.5,94.05)
    p('LIM3',252.86,94.7,180)
    p('LIM7',225.96,91.,180)
    for j in range(3):
        y=96.31+2*j
        x=212.29
        p('DRV'+str(j+4),x,98.64 if j==1 and c.name=='SENSA' else y)
        p('LP'+str(j+4),x+3.10,y)
        p('LIM'+str(j+4),x+5.60,y+.81)
        # Slow temperature taps above the converters. The two sides
        # leave different gaps for the encoder and CAN lines.
        y=(86.81 if c.name=='SENSA' else 90.64)+1.68*j
        if c.name=='SENSB' and j<2:
            x+=2.15
        p('RT'+str(j),x,y)
        p('CT'+str(j),x+3.10,y)
        p('LIM'+str(j),x+5.60,y+.81)


def shared(c):
    p=c.part
    p('AMP',215.75,110.3,-90)
    p('CAMP',215.75,105.1)
    p('CB2',219.25,105.1)
    p('TX',228.8,106.75,-90)
    p('CTX',233.95,111.18)
    p('CB',223.5,108.6,180)
    for j,z in enumerate('AB'):
        for i,pin in enumerate(['MP','MN','JP','JN']):
            x=[[226.6,228.4,232.10,230.30],[231.15,229.3,225.6,227.45]][j][i]
            p('R'+z+pin,x,100.55+j*14.15,90 if j==0 else -90)
        p('IDLE'+z,237.4,105.25+2.15*j)
    p('EE',210.15,140.75)
    p('CEE',213.1,136.75,180)
    p('EESEL',210.15,144.85,180)
    p('EEDATA',206,144.85,180)
    for j,tag in enumerate(['CK','PDCK','DO','PDDO','MISOA','MISOB']):
        p(tag,205.8+j%2*3.9,129.75+(j//2)*2.05)


def ethernet(c):
    p=c.part
    p('PHY',250,121,90)
    # Würth 7499010121A p1. Mouth x=297.59, panel inside face 295.56.
    p('ES',268.7,120.5)
    p('J',277.9,116.7)
    p('CT',280.35,110.65)
    p('CR',277.15,132,-90)
    p('SH',283.5,132.5,180)
    p('BIAS',251,116.85,180)
    p('MGT',249.4,112.3)
    p('PD',250.05,128.8)
    for i,y in enumerate((114.55,117.3,121.15,123.75,130.75)):
        sign=1 if i<2 else -1
        p('STR'+str(i),[237.65,239.3,239.3,241.2,241.2][i],y-.825*sign,90*sign)
    p('STR5',251.1,125.6)
    for i,tag in enumerate(['TX_EN','TX_D0','TX_D1','MDC']):
        p(tag,207.3,[126.10,122.40,124.25,117.50][i])
    p('IDLE',239.3,128.875,-90)
    p('MC',241.2,110.975,90)
    p('LED',252.65,129.0)
    p('XO',256.75,111.8,180)
    p('XEN',261,110.4)
    p('XT',254.8,115.2,180)
    p('CXT',260.7,112.65)
    p('BEAD',259.35,128.65)
    for j in range(4):
        if j<3:
            p('ANA'+str(j),253.65+j*1.85,125.7,-90)
            p('IO'+str(j),246.65-j*1.80,119.10,90)
        else:
            p('ANA3',259.65,125.7,-90)
            p('IO3',241.05,119.12,90)


def can(c):
    p=c.part
    p('CAN',277.6,152)
    p('CP',272.95,145.3)
    p('CT1',282.25,145.3,180)
    p('CT2',282.25,158.8,180)
    p('C2',282.05,143.00,180)
    p('PULL',269.75,149.9)
    p('TX',269.75,152)
    p('RX',269.75,154.1,180)
    p('ESD',286.75,150.65)
    p('END',286.75,155,-90)
    p('JA',287.3,138.2)
    p('JB',287.3,163,180)


def position(b):
    sensor(Cell(b,'SENSA'))
    sensor(Cell(b,'SENSB',480,H,180))
    rb=Cell(b,'SENSB')
    rb.part('REF',260.65,136.70,-90)
    rb.part('CREFI',257.8,136.70,90)
    rb.part('CREFO',263.5,136.70,90)
    shared(Cell(b,'SENS'))
    ethernet(Cell(b,'ETH'))
    can(Cell(b,'CAN'))
