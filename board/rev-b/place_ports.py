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
    p('TB',236,100,180)
    p('TZ',249.45,100)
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
        p(tag,228.7,87+2*j)
    p('ADC',220.85,96.75)
    p('CA',220.55,100.6,-90)
    p('CD',224.1,96.75,-90)
    p('CDP',222.45,100.6,-90)
    p('RDO',224,94.05)
    p('CS',227.5,94.05)
    for j in range(3):
        p('DRV'+str(j+4),213,96.65+2*j)
        p('LP'+str(j+4),216.6,96.65+2*j)


def shared(c):
    p=c.part
    p('AMP',215.75,121,-90)
    p('CAMP',215.75,115.8)
    p('CB2',219.25,115.8)
    p('TX',228.8,121,-90)
    p('CTX',231.5,126.05,180)
    p('CB',227.9,126.05,180)
    for j,z in enumerate('AB'):
        for i,pin in enumerate(['MP','MN','JP','JN']):
            x=232.4-2.25*i
            p('R'+z+pin,x,114.8+j*14.15,90 if j==0 else -90)
        p('IDLE'+z,235.25,118+6*j)
    p('EE',210.15,140.75)
    p('CEE',213.1,136.75,180)
    p('EESEL',210.15,144.85,180)
    p('EEDATA',206,144.85,180)
    for j,tag in enumerate(['CK','PDCK','DO','PDDO','MISOA','MISOB']):
        p(tag,205.8+j%2*3.9,129.75+(j//2)*2.05)


def ethernet(c):
    p=c.part
    p('PHY',250,121,90)
    p('ES',264.7,120.5)
    p('J',273.9,116.7)
    p('CT',276.35,110.65)
    p('CR',273.15,132,-90)
    p('SH',279.5,132.5,180)
    p('BIAS',251,116.85,180)
    p('MGT',246.7,113.8)
    p('PD',246.75,127.65)
    for i,x in enumerate([242.9,246.8,242.9,242.9,246.8,250.7]):
        p('STR'+str(i),x,[114,116.05,116.05,125.6,125.6,125.6][i])
    for i,tag in enumerate(['TX_EN','TX_D0','TX_D1','MDC']):
        p(tag,207.3,113.85+i*2.05)
    p('IDLE',242.9,127.65)
    p('MC',242.9,111.8)
    p('LED',250.7,128)
    p('XO',256.75,111.8,180)
    p('XEN',261,110.4)
    p('XT',254.8,115.2,180)
    p('CXT',260.7,112.65)
    p('BEAD',259.35,128.35)
    for j in range(4):
        if j<3:
            p('ANA'+str(j),253.65+j*1.85,125.7,-90)
            p('IO'+str(j),246.55-j*1.85,121.05,90)
        else:
            p('ANA3',259.65,125.7,-90)
            p('IO3',240.6,121,90)


def can(c):
    p=c.part
    p('CAN',277.6,152)
    p('CP',272.95,145.3)
    p('CT1',282.25,145.3,180)
    p('CT2',282.25,158.8,180)
    p('C2',286.45,145.5)
    p('PULL',269.75,149.9,180)
    p('TX',269.75,152)
    p('RX',269.75,154.1,180)
    p('ESD',286.75,150.65)
    p('END',286.75,155,-90)
    p('JA',287.3,139)
    p('JB',287.3,163,180)


def position(b):
    sensor(Cell(b,'SENSA'))
    sensor(Cell(b,'SENSB',480,H,180))
    shared(Cell(b,'SENS'))
    ethernet(Cell(b,'ETH'))
    can(Cell(b,'CAN'))
