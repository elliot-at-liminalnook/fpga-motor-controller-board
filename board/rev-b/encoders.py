"""Motor and joint encoder paths, using the same receiver layout at both ends."""
from design import F,V,G
from layout import Cell,H,TOP,BOT,MID,rect
from power_copper import exit_pin
from ethernet import wire

DX=.16


def cells(b):
    return [Cell(b,'SENSA'),Cell(b,'SENSB',480,H,180)]


def header(c):
    t=c.track
    for tag,connector,pin in [('A','ROTOR',3),('B','ROTOR',5),('Z','ROTOR',7),
                              ('M','ROTOR',9),('J','OUTPUT',3),('D','OUTPUT',5)]:
        es='ES'+tag
        x,y=c.pin(es,3)
        exit_pin(c,es+':3',x,y+1.06,.22,.48,.22)
        for j in (0,1):
            sx,sy=c.pin(connector,pin+j)
            ex,ey=c.pin(es,j+1)
            net=c.signal(connector,pin+j)
            y0=83.9 if tag=='A' else 84.56
            t(net,[connector+':'+str(pin+j),(sx,y0),(ex,y0+abs(sx-ex)),es+':'+str(j+1)],DX)


def receiver(c):
    t=c.track
    # Termination resistors on the receiver end. Two inputs use the back,
    # referenced to In4. Ground vias are between adjacent pair entries.
    n=c.name[-1]+'_RX_'
    t(n+'AP',['ESA',(238.05,89.45),(235.1,92.4),'TA'],DX)
    t(n+'AN',['ESA:2',(239.35,89.99),(237.4625,91.8775),'TA:2'],DX)
    t(n+'AP',['TA',(234.5375,93.39),(235.1975,94.05),(238.135,94.05),
              (238.76,94.675),'RX:2'],DX)
    t(n+'AN',['TA:2',(237.4625,92.59),(238.8975,94.025),'RX'],DX)
    t(n+'BP',['ESB',(241.65,97.275),'RX:6'],DX)
    t(n+'BN',['ESB:2',(242.95,89.42),(242.28,90.09),(242.28,97.925),'RX:7'],DX)
    t(n+'BP',['RX:6',(238.87,97.275),(238.04,98.105),(235.45,98.105),
              (234.5375,99.0175),'TB'],DX)
    t(n+'BN',['RX:7',(238.94,97.925),(237.4625,99.4025),'TB:2'],DX)
    for tag,xout,yout in [('Z',245.25,89.93),('D',263.35,89.93)]:
        for j in (0,1):
            exit_pin(c,'ES'+tag+':'+str(j+1),xout+1.3*j,yout,DX,.5,.22)
    t(n+'ZP',[(245.25,89.93),(245.25,90.47),(243.35,92.37),(243.35,97.925)],DX,BOT)
    t(n+'ZN',[(246.55,89.93),(246.55,90.32),(244.13,92.74),(244.13,98.575)],DX,BOT)
    exit_pin(c,'RX:10',243.35,97.925,DX,.5,.22)
    exit_pin(c,'RX:9',244.13,98.575,DX,.5,.22)
    t(n+'ZP',['RX:10',(246.92,97.925),(247.295,98.3),(250.0,98.3),
              (250.9125,99.2125),'TZ'],DX)
    t(n+'ZN',['RX:9',(247,98.575),(247.9875,99.5625),'TZ:2'],DX)
    t(n+'DP',[(263.35,89.93),(262.52,90.76),(251.1525,90.76),(250.9125,91)],.21,MID)
    t(n+'DN',[(264.65,89.93),(262.88,91.7),(248.6875,91.7),(247.9875,91)],.21,MID)
    exit_pin(c,'TD',250.9125,91,DX,.5,.22)
    exit_pin(c,'TD:2',247.9875,91,DX,.5,.22)
    t(n+'DP',['TD',(250.9125,93.39),(250.2825,94.02),(248.08,94.02),
              (246.775,95.325),'RX:14'],DX)
    t(n+'DN',['TD:2',(247.9875,93.2),(246.5125,94.675),'RX:15'],DX)
    for tag,pin in [('A',3),('B',5),('Z',11),('D',13)]:
        x,y=c.pin('LP'+tag)
        xp,yp=c.pin('RX',pin)
        shift=1 if x<xp else -1
        t('.IN_'+tag,['LP'+tag,(x+.67*shift,y),
                      (x+(.67+abs(y-yp))*shift,yp),'RX:'+str(pin)],.2)
    exit_pin(c,'RX:4',238.55,95.975,.24,.5,.22)
    exit_pin(c,'RX:8',240,99.68,.26)
    exit_pin(c,'RX:12',247.22,96.625,.24,.5,.22)
    exit_pin(c,'CRX',246.88,92.2)
    exit_pin(c,'CRX:2',244.175,90.55)
    t(V,['CRX','RX:16'],.32)


def apply(b,stage):
    for c in cells(b):
        header(c)
        receiver(c)
    if stage>=2:
        for c in cells(b):
            supply(c)
    if stage>=3:
        clocks(b)
    if stage>=4:
        for c in cells(b):
            adc(c)
    if stage>=5:
        shared(b)



def supply(c):
    t=c.track
    a=c.name[-1]+'_'
    v=a+'SENSOR5'
    t(F,['PWR','CPWR'],.43)
    t(F,['PWR',(224.68,81.55),(224.94,81.81),(224.94,83.19),
         (224.68,83.45),'PWR:3'],.28)
    t(G,['PWR:2',(222.62,82.5),(221.845,83.275),'CPWR:2'],.38)
    exit_pin(c,'CPWR',220.35,81.725,.44,.6,.3)
    exit_pin(c,'CPWR:2',220.35,83.275,.44,.6,.3)
    t(v,['PWR:6','SPLY'],.43)
    t('.ILIM',['PWR:5',(227.21,82.5),(227.875,83.165),'LIM'],.25)
    t(G,['LIM:2',(229.95,83.325),'SPLY:2'],.35)
    for k in ['SPLY','SPLY:2']:
        x,y=c.point(k)
        exit_pin(c,k,x,80.05,.42,.6,.3)
    c.zone(v,MID,rect(226.98,77.6,261.95,87.4),7,.22)
    t('.SENS5',['SENS1:2','SENS2','SENS_C'],.24)
    t(G,['SENS2:2','SENS_C:2'],.33)
    exit_pin(c,'SENS1',229.525,85.86)
    exit_pin(c,'SENS_C:2',230.56,91)
    for key in ['ROTOR','ROTOR:2','ROTOR:12','OUTPUT','OUTPUT:2','OUTPUT:8']:
        x,y=c.point(key)
        exit_pin(c,key,x,81.93,.4,.6,.3)
    exit_pin(c,'TVS',251.72,86.65,.33,.55,.25)
    exit_pin(c,'TVS:2',251.72,87.6,.33,.55,.25)
    temp=a+'MOTOR_TEMP'
    t(temp,['ROTOR:11',(250.125,84.63),(250.97,85.475),(254.81,85.475),
            (255.5,86.165),'TVS:6'],.22)
    t(temp,['TVS:6',(256.33,86.65),(256.8,87.12),(256.8,91.125),
            (256.225,91.7),'NTC:2',(256.225,93.1),'NTC_C'],.22)
    exit_pin(c,'NTC',253.51,92.7)
    exit_pin(c,'NTC_C:2',257.25,94.7)
    load=a+'LOAD_IN'
    exit_pin(c,'OUTPUT:7',265.625,85,.24)
    exit_pin(c,'TVS:3',254.15,88.55,.24)
    t(load,[(265.625,85),(264.975,85.65),(255.61,85.65),(254.15,87.11),
            (254.15,88.55)],.22,BOT)
    t(load,['TVS:3',(252.90,92.55),(251.53,93.92),(251.53,95.05),(251.79,95.31),
            (253.60,95.31),(254.575,96.285),'LOAD1'],.17)
    t(a+'LOAD_DIV',['LOAD1:2',(256.225,97.05),'LOAD2','LOAD_C'],.24)
    t(G,['LOAD2:2','LOAD_C:2'],.33)
    exit_pin(c,'LOAD_C:2',257.25,100.7)



def transmitter(c):
    t=c.track
    for n,k,dy in [(2,'AJP',-1),(3,'AJN',-1),(5,'AMN',-1),(6,'AMP',-1),
                   (10,'BJP',1),(11,'BJN',1),(13,'BMN',1),(14,'BMP',1)]:
        x,y=c.pin('TX',n)
        xx,yy=c.pin('R'+k)
        t(c.signal('TX',n),['TX:'+str(n),(x,y+dy*1.01),(xx,y+dy*(1.01+abs(x-xx))),'R'+k],DX)
    t('A_SSI',['TX:7',(227.175,105.31),(231.075,105.31),'TX'],.19)
    t('B_SSI',['TX:9',(226.525,108.19),(230.425,108.19),'TX:15'],.19)
    t('A_SSI',[(231.075,105.31),(233.6,105.31),(234.93,103.98),
               (237.75,103.98),(238.225,104.455),'IDLEA:2'],.21)
    t('B_SSI',[(230.425,108.19),(233.51,108.19),(233.89,108.57),(237.645,108.57),(238.225,107.99),'IDLEB:2'],.19)
    exit_pin(c,'IDLEA',235.43,105.25)
    exit_pin(c,'IDLEB',235.43,107.4)
    exit_pin(c,'TX:8',225.18,103.85)
    exit_pin(c,'TX:4',229.125,102.53,.23,.48,.22)
    exit_pin(c,'TX:12',228.475,111.10,.23,.48,.22)
    t(V,['TX:16',(232.38,109.65),(233.175,110.445),'CTX'],.31)
    exit_pin(c,'CTX',233.175,112.33)
    exit_pin(c,'CTX:2',234.725,112.33)
    exit_pin(c,'CB',224.275,109.75)
    exit_pin(c,'CB:2',222.725,109.75)



def clocks(b):
    c=Cell(b,'SENS')
    transmitter(c)
    for end in cells(b):
        for tag,x in [('M',248.85),('J',259.55)]:
            for j in range(2):
                exit_pin(end,'ES'+tag+':'+str(j+1),x+1.3*j,89.93,DX,.5,.22)
    # The two pairs leaving each side of the driver head for the motor
    # and joint connectors of the same axis. The MDIO line is on In3.
    paths={
        'AMP':[(226.6,98.68),(228.35,96.93),(239.23,96.93),(241.65,99.35),
               (247.7,99.35),(248.85,98.2),(248.85,89.93)],
        'AMN':[(228.4,98.68),(229.48,97.60),(238.89,97.60),(241.37,100.08),
               (248.05,100.08),(250.15,97.98),(250.15,89.93)],
        'AJP':[(232.10,98.68),(236.4,98.68),(238.47,100.75),(253.84,100.75),
               (259.55,95.04),(259.55,89.93)],
        'AJN':[(231.20,99.725),(236.09,99.725),(237.765,101.4),
               (254.49,101.4),(260.85,95.04),(260.85,89.93)],
        'BMP':[(231.15,116.58),(231.15,117.95),(230.80,118.30),
               (230.80,149.55),(231.15,149.90),(231.15,152.07)],
        'BMN':[(229.3,116.58),(230.20,117.48),(230.20,149.55),
               (229.85,149.90),(229.85,152.07)],
        'BJP':[(225.6,116.58),(220.1,122.08),(220.1,149.55),
               (220.45,149.90),(220.45,152.07)],
        'BJN':[(226.525,115.525),(225.815,115.525),(219.5,121.84),(219.5,149.55),
               (219.15,149.90),(219.15,152.07)]}
    for key,path in paths.items():
        exit_pin(c,'R'+key+':2',*path[0],DX,.5,.22)
        c.track(c.signal('R'+key,2),path,DX,BOT)



def adc(c):
    t=c.track
    a=c.name[-1]+'_'
    for j in '012456':
        src,cap,net=('RT','CT','.TF') if int(j)<3 else ('DRV','LP','.CF')
        x,y=c.pin(cap+j)
        mid=[(213.445,y)] if j=='5' and c.name=='SENSA' else []
        t(net+j,[src+j+':2',*mid,cap+j],.24)
        t(net+j,[cap+j,(x,y+.54),(x+.27,y+.81),'LIM'+j],.18)
        # Keep the CT0 via outside the exposed land and above AW_TEMP.
        bend=j=='0' and c.name=='SENSA'
        exit_pin(c,cap+j+':2',x+(2.325 if bend else 2.385),y-(.22 if bend else 0),.24,.48,.21)
    t('.ADC4',['LIM4:2',(218.85,97.12),(218.97,97),'ADC:3'],.18)
    t('.ADC5',['LIM5:2',(218.92,98.60),(218.92,97.78),(219.20,97.50),'ADC:4'],.18)
    t('.ADC6',['LIM6:2',(218.88,100.64),(218.88,99.47),(220.10,98.25),'ADC:5'],.18)
    exit_pin(c,'ADC:2',218.41,96.30,.18,.49,.22,[(218.93,96.5),(218.73,96.3)])
    exit_pin(c,'ADC:6',220.6,98.94,.18,.46,.2)
    t(V,['ADC:7',(221.1,99.275),'CA'],.22)
    t('.DECAP',['ADC:8',(221.6,98.975),'CDP'],.22)
    t(G,['CA:2','CDP:2'],.42)
    exit_pin(c,'CA',219.585,99.825,.3,.5,.22)
    exit_pin(c,'CA:2',219.74 if c.name=='SENSA' else 219.585,101.375,.3,.5,.22)
    t(G,['ADC:9',(221.6,97.5),'ADC:17'],.22)
    t(G,['ADC:9','CD:2'],.23)
    exit_pin(c,'CD:2',223.085,97.525,.28,.5,.22)
    t(V,['ADC:10',(223.31,97.0),(224.1,96.21),'CD'],.22)
    exit_pin(c,'CD',225.075,95.975,.3,.5,.22)
    exit_pin(c,'ADC:11',223.07,96.445,.18,.46,.2,[(223.015,96.5)])
    exit_pin(c,'CS:2',228.325,95.08,.2,.5,.22)
    t(a+'ADC_N',[(223.07,96.445),(224.435,95.08),(228.325,95.08)],.17,BOT)
    exit_pin(c,'CS',226.675,93.005)
    t('.SDO',['ADC:12',(222.69,96),(223.175,95.515),'RDO'],.18)

    t(a+'MOTOR_TEMP',['NTC_C','LIM3'],.22)
    exit_pin(c,'LIM3:2',252.35,93.83,.2,.5,.22)
    t('.ADC3',[(252.35,93.83),(250.87,95.31),(229.75,95.31),(229.31,95.75),(227.8,95.75),
                      (227.51,95.46),(222.3,95.46),
                      (221.46,96.3),(218.41,96.3)],.21,MID)
    t('.SENS5',['SENS_C','LIM7'],.22)
    exit_pin(c,'LIM7:2',224.67,91,.20,.5,.22)
    t('.ADC7',[(224.67,91),(224.67,91.46),(220.6,95.53),(220.6,98.94)],.18,BOT)


def shared(b):
    c=Cell(b,'SENS')
    t=c.track
    # Place all four sense feedback returns at the op-amp leads.
    for p in (1,7,8,14):
        t(c.signal('AMP',p),['AMP:'+str(p),'AMP:'+str(p+(1 if p in (1,8) else -1))],.23)
    t(V,['AMP:4',(215.75,105.875),'CAMP'],.28)
    exit_pin(c,'CAMP',214.975,104.08)
    exit_pin(c,'CAMP:2',216.525,104.08)
    exit_pin(c,'CB2',218.475,104.08)
    exit_pin(c,'CB2:2',220.025,104.08)
    exit_pin(c,'AMP:11',215.75,114.55,.28,.5,.22)
    # SPI clock and output series terminations at the module.
    for j,tag in enumerate(['CK','DO']):
        t(c.signal(tag,2),[tag+':2','PD'+tag],.2)
        exit_pin(c,'PD'+tag+':2',211.49,129.75+2.05*j)
    for x,v in [('A',207.59),('B',211.49)]:
        exit_pin(c,'MISO'+x+':2',v,133.85)
    t(V,['EE:7','EE:8',(213.875,137.82),'CEE'],.35)
    exit_pin(c,'CEE',214.91,136.75)
    exit_pin(c,'CEE:2',211.29,136.75)
    exit_pin(c,'EE:3',208.92,141.385)
    exit_pin(c,'EE:4',208.92,142.655)
    exit_pin(c,'EESEL',210.975,143.82)
    t('CAL_N',['EE',(209.16,138.845),(209.86,139.545),(209.86,143.49),
               (209.325,144.025),'EESEL:2'],.21)
    t('CAL_OUT',['EE:2',(206.05,140.115),(205.43,140.735),(205.43,143.115),
                 (206.825,144.51),'EEDATA'],.21)
    t('A_MON_IN',['EEDATA:2',(204.05,143.725),(204.05,134.775),'MISOA'],.19)
    buffers(b)



def buffers(b):
    a,d=cells(b)
    c=Cell(b,'SENS')
    t=c.track
    exit_pin(a,'DRV4',210.69,96.85,.21,.50,.22)
    exit_pin(c,'AMP:1',218.93,107.4,.21,.50,.22)
    t('A_LOAD_BUF',[(218.93,107.4),(214.68,107.4),(210.69,103.41),(210.69,96.85)],.21,BOT)
    t('VB_BUF',['AMP:7',(213.41,107.4),(212.98,106.97),(212.98,106.65)],.21)
    t('BR_ZERO',[(213.70,111.45),(212.,109.75),(212.,106.7),(212.29,106.41),
                  (212.29,99.465),a.pin('DRV5')],.20)
    t('IB_BUF',['AMP:8',(212.03,113.2),(211.12,112.29),(211.12,100.655),
                a.pin('DRV6')],.21)
    t('A_LOAD_DIV',['AMP:3',(216.4,108.76),(217.24,109.6),(219.0,109.6)],.21)
    c.via('A_LOAD_DIV',219,109.6,.5,.22)
    exit_pin(a,'LOAD_C',254.625,102.12,.21,.50,.22)
    t('A_LOAD_DIV',[(219,109.6),(219,108.25),(224.19,103.06),(253.685,103.06),
                    (254.625,102.12)],.21,MID)
    exit_pin(c,'AMP:12',216.48,114.55,.2,.50,.22,[(216.4,114.47)])
    t('B_LOAD_DIV',[(216.48,114.55),(216.48,140.03)],.21,BOT)
    t('B_LOAD_DIV',[(216.48,140.03),(224.735,140.03),(225.375,140.67),
                    d.coord(*d.pin('LOAD_C'))],.21)
    c.via('B_LOAD_DIV',216.48,140.03,.5,.22)

    # Cross the Ethernet bundle at right angles, behind two ground planes.
    # Preserve the continuous plane under the top inner and outer traces.
    exit_pin(c,'AMP:14',217.70,114.55,.22,.5,.22)
    c.via('VB_BUF',212.98,106.65,.50,.22)
    paths=[
        ('B_LOAD_BUF',[(217.7,114.55),(217.7,135.95)],[(242.9,135.95),(247.2,131.65),
             (264.0,131.65),(270.2,137.85),(270.2,144.94),(269.45,145.69)],4),
        ('VB_BUF',[(212.98,106.65),(212.98,112.64),(215.64,115.30),(215.64,137.35)],
             [(243.25,137.35),(247.65,132.95),(263.0,132.95),(269.38,139.33),
              (269.38,142.845)],5)]
    for net,path,tail,j in paths:
        t(net,path,.19,BOT)
        c.via(net,*path[-1],.5,.22)
        t(net,[path[-1],*tail,d.coord(*d.pin('DRV'+str(j)))],.19)
    standard(Cell(b,'SENSB'))


def standard(c):
    # Distinct output and return sense pins meet their respective
    # force pins at this lightly loaded local source.
    t=c.track
    t(G,['REF:1','REF:2'],.35)
    t(G,['REF:1',(262.5,135.4),(263.025,135.925),'CREFO:2'],.35)
    t(V,['REF:3','REF:4'],.32)
    t(V,['REF:4',(259.0,138.0),(258.475,137.475),'CREFI'],.35)
    t('.REF25',['REF:5','REF:6',(262.5,138.0),(263.025,137.475),'CREFO'],.35)
    t('.REF25',['CREFO',(264.375,137.475),(268.535,141.635),'DRV6'],.27)
    exit_pin(c,'REF:1',261.6,134.30,.35)
    exit_pin(c,'CREFI',256.80,137.475,.35)
    exit_pin(c,'CREFI:2',256.80,135.925,.35)

