"""Copper for the branch leads, automatic sinks and point-of-load converters."""
from design import P,G,V,A,F,OUT
from supply import S
from layout import TOP,P2,MID,BOT,rect,Cell
from copper import fields,PLANE_WEB


def exit_pin(c,p,x,y,width=.32,through=.55,drill=.25,steps=()):
    """Break out one pin to a via outside its paste land."""
    k,_,number=p.partition(':')
    net=c.signal(k,number or 1)
    c.track(net,[p,*steps,(x,y)],width)
    c.via(net,x,y,through,drill)


def branch(c):
    z=c.zone
    t=c.track
    feed='FEED'
    # Mount both leads of each polarity. Reinforce both sides of the
    # 2512. Keep the sense exits between the current terminations.
    z(G,[TOP,MID,BOT],rect(1,-12,11.25,12),5)
    z(feed,[TOP,MID,BOT],[(12,-12),(20.8,-12),(25.7,-7.1),(25.7,6.8),
                          (20.5,12),(12,12)],6,.28)
    z(P,TOP,[(29.3,-3.5),(32,-6.2),(36,-6.2),(39,-9.2),(44.9,-9.2),
             (44.9,24.5),(38.7,24.5),(38.7,9),(34.7,5),(29.3,5)],4,.26)
    z(P,[MID,BOT],[(29.1,-32),(51.6,-32),(51.6,30),(29.1,30)],4,.38)
    # Parallel paths from the two local capacitors to the link planes.
    for i,d in enumerate((-1,1),1):
        y=d*20
        z(G,TOP,rect(30.2,y-4.5,37.25,y+4.5),5)
        z(P,TOP,rect(38.75,y-4.5,46.25,y+4.5),5,.3)
        for delta in [-3.1,3.1]:
            for x,n in [(33.85,G),(42.15,P)]:
                fields(c,n,x-1.6,y+delta,1.6,0,3)
        for x,n in [(11.25-1.2,G),(21.8,feed)]:
            fields(c,n,x,d*1,0,d*1.45,7)
        for x in [32.55,35.8,39.05,42.3,45.55,48.8]:
            fields(c,P,x,d*26.1,0,d*1.3,4)
        for x,n,dx in [(23.38,feed,-1),(31.62,P,1)]:
            if n==feed:
                fields(c,n,x,d*.6,0,d*1.0,5)
            fields(c,n,x-dx*.92,d*2.47,-dx*.92,0,2)
            fields(c,n,x-dx*.92,d*3.47,-dx*.92,0,2)
    # A second staggered column spreads the concentrated upper-foil
    # current without changing drill size or the voltage pickup.
    fields(c,P,31.65,-4.,0,1.,9)
    fields(c,P,32.70,-3.5,0,1.,8)
    # Sense pair. The amplifier looks back at the shunt rather than at
    # the interconnect. No via or filter in either input lead.
    t('SH_IN',['SH:3',(26.48,0),(27.175,-.695),'CUR:2'],.21)
    t('SH_LINK',['SH:4',(28.52,0),(27.825,-.695),'CUR:3'],.21)
    t(G,[(28.645,-5.35),(29.55,-5.35)],.18)
    c.via(G,29.55,-5.35,.55,.25)
    t(V,['CUR:7',(27.175,-9.91),(27.425,-9.66),(28.225,-9.66),
         (28.475,-9.91),'CUR:5','CI'],.28)
    t(G,['CUR:6',(27.825,-12.22),(26.725,-13.32),'CI:2'],.23)
    exit_pin(c,'CI:2',25.65,-13.35)
    # Generate the midpoint beside the actual reference pins. The only
    # remote consumer is an independent ADC input, through its own filter.
    t(V,['ZH',(29.175,-13.35),'CI'],.25)
    t(G,['ZL:2',(24.225,-14.55),(25.425,-13.35),'CI:2'],.25)
    t('BR_ZERO',['ZH:2','ZL'],.22)
    t('BR_ZERO',[(26.70,-15.6),(26.7,-16.50),(27.35,-17.15),(29.40,-17.15),
                 (32.55,-14.0),(55.40,-14.),(56.10,-14.70)],.20)
    t(V,['CI',(29.25,-13.35),(31.4,-11.2),(53.9,-11.2),(54.95,-12.25),
         (55.75,-12.25)],.34)
    c.via(V,55.75,-12.25)
    t('BR_I',['CUR:8',(26.525,-9.5),(27.115,-8.91),(31.11,-8.91),'TI'],.2)
    # Kelvin tap at link potential. The sample and cable to the threshold
    # monitor must never share load current.
    t(P,['V1',(40,-8.5),(39,-7.5)],.4)
    t('LINK_MID',['V1:2','V2'],.3)
    t('BR_V',['V2:2','V3','VFLT',(48.925,-5.625),(47,-3.7),'TV'],.22)
    t(G,['V3:2','VFLT:2'],.35)
    exit_pin(c,'VFLT:2',51.55,-6.5)
    for i in range(3):
        t('BLEED'+str(i),[f'BLEED{i}:2',f'BLEED{i+1}'],.85)
    for x,p in [(6.15,'BLEED0'),(29.85,'BLEED3:2')]:
        exit_pin(c,p,x,20.75,.55,.65,.3)



def dump(c):
    """High pulse current exits the wire pair toward the board centre."""
    z=c.zone
    t=c.track
    z('.SW',[TOP,MID,BOT],[(22.8,9),(25.5,6.3),(32.7,6.3),(35.5,9.1),(35.5,15.65),
                          (44.95,15.65),(47,17.7),(47,21.83),(37,21.83),(36.15,22.68),
                          (36.15,26.92),(22.8,26.92)],6,.28)
    z(P,[TOP,MID,BOT],[(37.4,6),(50,6),(52.5,8.5),(52.5,37.5),(45,45),(45,49.15),
                       (36.38,49.15),(36.38,35),(36.72,34.65),(36.72,23.2),(37.6,22.32),
                       (47.5,22.32),(47.5,17.32),(45.35,15.17),(37.4,15.17)],6,.34)
    z(G,[TOP,MID,BOT],[(26.6,27.85),(35.67,27.85),(35.67,49.15),(26.6,49.15)],6,.34)
    for y in [17.15,26.5]:
        fields(c,'.SW',25,y,1.1,0,10)
    for x in [24.3,35.7]:
        fields(c,'.SW',x,18.15,0,1.1,8)
    for y in [17.25,21.33]:
        fields(c,'.SW',37.85,y,1.17,0,8)
    for y in [22.72,31.78]:
        fields(c,P,37.3,y,1.05,0,10)
    for x in [47.75,49,50.25]:
        fields(c,P,x,23.4,0,1.1,8)
    for y in [27.85,31.75]:
        fields(c,G,27.15,y,1.08,0,8)
    for x,n in [(33.35,G),(38.65,P)]:
        fields(c,n,x,33.1,0,1.12,7)
    for y in [41.65,47.85]:
        fields(c,P,38.55,y,1.6,0,3)
        fields(c,G,30.25,y,1.6,0,3)
    # Series resistor and gate discharge. A local pair of supply pins
    # closes the driver return to both reference planes.
    t('.OUT',['DRV:7','RG'],.48)
    t('.GATE',['RG:2','Q','GS'],.49)
    t(G,['Q:2','GS:2'],.36)
    exit_pin(c,'DRV:8',18.95,28.495,.42,.6,.3)
    exit_pin(c,'DRV:3',10.4,31.035,.4,.6,.3)
    t(G,['DRV:3','DRV:4'],.46)
    t(S,['DRV:6',(18.51,31.035),'CDRV'],.49)
    t(S,['DRV:6',(15.53,31.035),(14.9,31.665),'CR'],.55)
    t(G,['CDRV:2',(17.775,33.625),'CR:2'],.54)
    exit_pin(c,'CDRV:2',20.6,33.625,.46,.6,.3)
    exit_pin(c,'CR:2',16.8,35.9,.46,.6,.3)
    z(S,MID,rect(3.5,27.35,20.13,53.5),4,.24)
    exit_pin(c,'DRV',10.45,28.495)
    exit_pin(c,'CR',14.9,35.9,.48,.6,.3)
    exit_pin(c,'CCMP',17.175,40.35)
    exit_pin(c,'CCMP:2',15.625,40.35)
    exit_pin(c,'ZB',4.675,51.18)
    exit_pin(c,'PU',10.825,38.85)
    c.via(S,16.5,52.75,.7,.35)
    t(S,['CCMP',(17.175,43.1),(16.68,43.595),'CMP:8'],.32)
    t('.CALL',['DRV:2',(9.5,29.765),'TEST','PU:2',(9.175,42.94),
               (9.83,43.595),'CMP'],.28)
    t('.CALL',['CMP',(11.68,43.595),(12.24,44.155),(12.24,47.84),
               (11.56,48.52),(9.655,48.52),'HY'],.18)
    # Cable voltage from the switched end. Sense stub stays away from the
    # reference used by the turn-on comparator.
    exit_pin(c,'OPEN1',21.675,35.5,.25)
    c.via('.SW',23.55,25.5,.55,.25)
    t('.SW',[(21.675,35.5),(21.675,27.375),(23.55,25.5)],.22,BOT)
    t('.OMID',['OPEN1:2',(23.325,37.0),(21.675,38.65)],.24)
    t('.CABLE',['OPEN2:2',(23.325,44.25),'OPEN','OPEN3',(17.6,46.475),
                (16.67,47.405),'CMP:5'],.24)
    t(G,['OPEN:2','OPEN3:2'],.34)
    exit_pin(c,'OPEN:2',21.05,49.18)
    t('.PRESENT',['CMP:7',(18.465,44.865),(19.075,44.255),'PULL:2'],.23)
    exit_pin(c,'PULL',21.77,43)
    exit_pin(c,'CMP:7',17.9,44.865,.23)
    # Local DC-link tap and reference. Hysteresis sums at the filtered input.
    exit_pin(c,'A',3.25,37.5,.29)
    t('.MID',['A:2','B'],.24)
    t('.DIV',['B:2','C',(4.425,42.45),(6.85,42.45),(8.45,44.05),
              (8.45,45.185),(9.4,46.135),'CMP:3'],.21)
    t('.DIV',['CMP:3',(11.74,46.135),(11.74,47.84),(11.49,48.09),
              (8.48,48.09),(8.05,48.52),(8.05,49.875),'HY:2'],.18)
    t('.DIV',['HY:2',(9.4,50.825),'FILTER'],.23)
    t('.REF',['REF','ZB:2'],.23)
    exit_pin(c,'REF',7.34,48.64,.22,.5,.22)
    t('.REF',[(7.34,48.64),(7.34,46.8),(9.275,44.865),(11.66,44.865)],.2,BOT)
    t('.REF',['CZ',(3.3,43.8),(2.95,44.15),(2.95,47.4),(3.4,47.85),'REF'],.23)
    exit_pin(c,'CMP:2',11.66,44.865,.18,.45,.2)
    exit_pin(c,'CMP:6',14.47,46.135,.21)
    t('.REF',[(11.66,44.865),(13.2,44.865),(14.47,46.135)],.21,BOT)
    exit_pin(c,'FILTER:2',12.08,50.775)
    exit_pin(c,'C:2',7.2,41.5)
    t(G,['REF:2','CZ:2'],.32)
    exit_pin(c,'CZ:2',6.1,44.95,.27,.5,.24)
    exit_pin(c,'REF:3',4.45,45.8)
    exit_pin(c,'CMP:4',9.1,47.405,.2,.45,.2)


def primary(c):
    """Two separate high-voltage bucks. VIN and return meet at adjacent pins."""
    z=c.zone
    t=c.track
    drive=c.name=='DRV'
    rail=A if drive else S
    ok='PG15' if drive else 'PG12'
    first=-21.9 if drive else -18.1
    # The 100 nF capacitor sits between the package and the larger ceramics.
    # For the asynchronous stage, turn the diode so its anode is on the
    # input capacitor ground end, without any layer change in the hot loop.
    z(P,TOP,[(first,-.73),(-6.45,-.73),(-5.96,-.83),(-4.5,-.83),(-4.3,-1.03),
             (-2.16,-1.03),(-2.16,.94),(-3.52,.94),(-4.58,2),(first,2)],5,.25)
    t(P,['REG:2','REG:3'],.51)
    z(G,TOP,[(first,-5.4),(-6.9,-5.4),(-3.55,-8.75),(-.46,-8.75),(-.46,-3.14),
             (.54,-2.14),(.54,-1.62),(-6.07,-1.62),(-6.76,-1.69),(first,-1.69)],5,.25)
    z(G,TOP,rect(-1.26,1.8,1.26,3.6),5)
    t(G,['REG:9',(0,-1.905),'REG'],.5)
    for i in range(4 if drive else 3):
        x=-8.55-3.8*i
        fields(c,G,x-.75,-3.75,1.5,0,2)
        fields(c,P,x-.75,1.58,1.5,0,2)
    fields(c,G,-4.3,-2.95,1.41,0,3)
    fields(c,G,-.93,3.05,.93,0,3)
    if drive:
        fields(c,G,-2.53,-7.4,0,1,4)
        fields(c,G,-1.5,-8.35,0,0,1)
        z('.SW',TOP,[(.08,-8.58),(5.12,-8.58),(5.12,-3.93),(4.6,-3.41),
                      (2.13,-3.41),(2.13,-4.04),(.08,-4.04)],6,.28)
    # Bootstrap hugs pins 7 and 8, ripple injection starts at switch copper.
    z('.SW',TOP,[(2.16,-1.61),(2.16,-4.72),(6.8,-4.72),(8.97,-6.89),
                 (12.45,-6.89),(12.45,-2.95),(9.35,-2.95),(7.94,-1.54),
                 (7.94,.35),(7.06,.35),(7.06,-.68),(6.13,-1.61)],5,.28)
    t('.BST',['REG:7','BST'],.35)
    t('.SW',['REG:8',(4.88,-1.905),'BST:2'],.39)
    t('.RON',['REG:4',(-2.7,2.62),(-1.625,3.695),'RON'],.24)
    exit_pin(c,'RON:2',-4.38,4)
    # Sample the output at the inductor/capacitor junction away from the
    # high dv/dt region. FB and the injection capacitor stay on top copper.
    t('.FB',['REG:5','BOT','TOP:2'],.23)
    t('.FB',['BOT',(2.575,4.475),(3.1,5),(5.125,5),'CP:2'],.21)
    exit_pin(c,'BOT:2',4.225,2.84)
    t('.RIP',['INJ:2',(7.45,3.175),'RIP',(8.275,5.4),'CP'],.24)
    z(rail,TOP,[(20,-8.26),(32.35,-8.26),(32.35,-5.75),(24.8,-5.75),
                (24.16,-5.11),(24.16,-2.68),(20,-2.68)],5,.28)
    z(G,TOP,rect(24.7,-4.76,32.35,-1.92),5,.26)
    for x in (25.75,27.25,29.45,30.95):
        c.via(rail,x,-7.82)
        c.via(G,x,-2.49)
    t(rail,['L:2',(24.2,-5.15),'TP',(10.525,3.3),'RIP:2'],.4)
    t(rail,['RIP:2',(9.825,6.01),(8.735,7.1),(4.225,7.1),'TOP'],.26)
    exit_pin(c,'REG:6',4.75,1.18,.21,.5,.22,[(4.205,.635)])
    if drive:
        t(rail,['TOP','ENH'],.31)
        t(ok,['ENH:2','ENL'],.22)
        exit_pin(c,'ENL:2',5.36,10)
        exit_pin(c,'ENH:2',1.42,8,.21)
        t(ok,[(4.75,1.18),(1.42,4.51),(1.42,8)],.23,BOT)
    else:
        exit_pin(c,'PG:2',.03,6.5,.2)
        exit_pin(c,'PG',-3.93,6.5)
        t(ok,[(4.75,1.18),(.03,5.9),(.03,6.5)],.23,BOT)


def secondary(c):
    """Short 5 V input loop and separate sense connection on each converter."""
    t=c.track
    z=c.zone
    # 5 V. Soft-start exits inside the package. RT pin remains open.
    z(A,TOP,[(-7.35,-1.88),(-3.82,-1.88),(-2.98,-1.04),(-2.98,-.65),
             (-1.89,-.65),(-1.89,.4),(-3.9,.4),(-4.55,.08),(-7.35,.08)],5,.19)
    t(A,['U5:3',(-1.66,.25),(-2.085,-.175),'HF'],.28)
    z(G,TOP,[(-7.35,.97),(-2.6,.97),(-1.92,.62),(-.6,.62),(-.6,2.18),
             (-1.45,3.03),(-7.35,3.03)],5,.17)
    t(G,['U5:4',(-1.405,.75),(-2.03,1.375),'HF:2'],.3)
    for x in (-6,-4.5):
        c.via(A,x,-2.08)
        c.via(G,x,3.22)
        t(G,[('CIN:2'),(x,2.075),(x,3.22)],.47)
    c.via(G,-1.12,1.66)
    c.via(G,-2.43,2.42)
    exit_pin(c,'U5:2',-1.74,-1.42,.2,.5,.22,[(-1.35,-.25),(-1.74,-.64)])
    t('.SS',['U5:7',(.025,-.25),(.025,-1.675),(-.625,-2.325),'SS'],.26)
    exit_pin(c,'SS:2',.925,-3.92)
    t('.FB',['U5:8',(1.265,-.75),(3.215,-2.7),'BOT','TOP:2'],.26)
    exit_pin(c,'BOT:2',6.18,-2.7)
    t('.BST',['U5:6',(1.425,.25),(2.3,-.625),'BST'],.27)
    t('.SW',['U5:5',(1.815,.75),(1.99,.925),'BST:2'],.31)
    z('.SW',TOP,[(1.81,.69),(3.85,.69),(4.16,1),(7.65,1),(7.65,4.6),
                 (4.35,4.6),(1.81,2.06)],6,.22)
    z(F,TOP,[(9.69,.62),(20.74,.62),(20.74,2.16),(13.46,2.16),
             (13.46,4.66),(9.69,4.66)],6,.25)
    z(G,TOP,rect(13.65,3.16,20.84,5.68),5)
    for x in (14.85,16.35,18.5,20):
        t(F,[(x,1.275),(x,.055)],.6)
        c.via(F,x,.055)
        c.via(G,x,5.48)
    t(F,['TOP',(9.7,-4.65),(11.35,-3),'TP5',(13,1.275)],.32)
    # VIN and ground on pins 1 and 2. Keep a short path to the
    # local ceramic. MODE is hard low, never driven by the FPGA.
    t(F,['OUT1',(20.65,1.275),(21.375,.55),'HF3'],.54)
    t(F,['CIN3',(21.45,.4),'HF3',(22.4,.55)],.42)
    t(F,['U3',(22.38,.55)],.25)
    t(G,['U3:2',(22.37,1.05),(22.37,1.55),'U3:3'],.25)
    t(G,[(22.37,1.25),(22.37,1.7),(21.97,2.1),'HF3:2'],.39)
    exit_pin(c,'HF3:2',21.6,3.19,.44,.55,.25)
    exit_pin(c,'CIN3:2',23.35,-.52,.47,.6,.3)
    c.via(G,22.40,2.1,.50,.22)
    t(G,[(22.40,2.1),(22.37,2.07),(22.37,1.55)],.37)
    # SW copper stops above PG and VOS. Sense the quiet end of the
    # inductor directly and keep the DC divider on the output side.
    t('.SW33',['U3:7',(25.85,1.05),(26.7,.2),'L3'],.25)
    z('.SW33',TOP,[(24.95,.82),(26.98,-1.21),(28.95,-1.21),
                   (28.95,1.46),(26.54,1.46),(26.23,1.15),(24.95,1.15)],6,.18)
    t('.FB33',['U3:4',(23.0875,2.64),(23.415,2.9675),'FB','FT:2'],.23)
    exit_pin(c,'FB:2',21.765,5.93)
    t(V,['U3:5',(24.59,2.05),(25.47,2.93),(30.39,2.93),(31.65,1.67),'L3:2'],.22)
    t(V,['FT',(26.525,2.93)],.27)
    t(V,['TP3',(31.65,2.9),'L3:2',(32.365,-.515),(33.325,-.515),'COUT3'],.51)
    z(V,TOP,[(30.56,-1.23),(35.96,-1.23),(35.96,.28),(33.60,.28),
             (32.8,1.08),(32.8,1.63),(30.56,1.63)],6,.21)
    for x in (31.15,32.14):
        exit_pin(c,'L3:2',x,1.99,.52,.6,.3,[(x,.2)])
    for x in (34.03,35.45):
        exit_pin(c,'COUT3:2',x,3.78,.52,.6,.3,[(x,2.435)])
    exit_pin(c,'TG',30.92,-4.8)
    exit_pin(c,'PG',20.32,-4.45)
    exit_pin(c,'PG:2',24.18,-4.45,.22)
    exit_pin(c,'U3:6',25.34,1.79,.2,.5,.22,[(25.1,1.55)])
    t('PG33',[(25.34,1.79),(25.34,-.64),(27.85,-3.15)],.21,BOT)
    c.via('PG33',27.85,-3.15,.5,.22)
    t('PG33',[(27.85,-3.15),(25.48,-3.15),(24.18,-4.45)],.21)
    # A separate TPS3808 reads a divided 5 V. Release only after
    # its timer, with the enable driven low through 10 kΩ on loss.
    t('.ARM5',['SEQ:5','UT:2','UB'],.23)
    t(F,['SEQ:6',(12.7,-6.605),'CSEQ'],.4)
    t(F,['UT',(8.825,-7.38),(9.295,-6.91),(10.20,-6.91),
        (10.67,-7.38),(11.93,-7.38),'SEQ:6'],.27)
    exit_pin(c,'CSEQ',14.27,-6.18,.45,.6,.30)
    exit_pin(c,'CSEQ:2',10.39,-6.18,.42,.6,.30)
    exit_pin(c,'UB:2',7.65,-11.1)
    t('.TWAIT',['SEQ:4',(12.025,-10.725),'WAIT'],.21)
    exit_pin(c,'WAIT:2',14.77,-12.15)
    exit_pin(c,'SEQ:2',16.39,-9.1)
    t(F,['SEQ:3',(16.35,-10.05),(16.7,-10.4),(16.7,-11.25),
         (17.07,-11.62),(19.08,-11.62),(19.675,-11.025),'PU'],.28)
    t(F,['SEQ:3',(14.855,-10.05),(14.,-9.195),(14.,-8.70),
         (13.45,-8.15),'SEQ:6'],.24)
    t('.RAMP_OK',['SEQ','ENH','PU:2'],.24)
    t('.EN33',['ENH:2','ENL'],.24)
    exit_pin(c,'ENL:2',23.175,-9.35)
    exit_pin(c,'ENL',20.65,-6.89,.23,.5,.22,[(21.525,-7.765)])
    t('.EN33',[(20.65,-6.89),(22.07,-5.47),(22.07,-3.1),(23.22,-1.95),
          (24.95,-1.95)],.22,BOT)
    exit_pin(c,'U3:8',24.95,-1.95,.2,.5,.22,[(24.47,.55),(24.95,.07)])


def distribution(b):
    """Bring each regulator to its local load before routing status outputs."""
    # REGs terminate in four-via rows. Keep the two high-side supply paths
    # apart. No digital signal can disconnect SAFE12 from either brake.
    b.zone(A,MID,[(55.85,74),(61.35,74),(61.35,75.6),(58.65,75.6),
                  (58.65,150.9),(58.45,150.9),(58.45,153.65),(58.65,153.65),
                  (58.65,166.4),(61.35,166.4),(61.35,168),(55.85,168),
                  (55.85,156.06),(47.75,156.06),(47.75,154.30),
                  (52.45,154.3),(55.85,150.9)],5,.22)
    b.zone(F,MID,[(72,145),(159,145),(168,136),(168,76.65),(267,76.65),
                  (267,165.35),(72,165.35)],5,.22,minimum=PLANE_WEB)
    # Output row to the west brake and to the lower brake. The bottom
    # routing plane is adjacent to unbroken GND along both sides of entry.
    b.zone(S,BOT,rect(47.95,67.35,55.82,69.1),5,.22)
    b.track(S,[(16.5,52.75),(22.58,58.83),(38.7,58.83),(48.05,68.18),(54.85,68.18),
               (54.85,143.55),(61.85,150.55),(61.85,170.9),(43.5,189.25)],.85,BOT)
    b.track('PG15',[(27.75,164.18),(53.25,164.18),(58.55,158.88),
                    (58.55,154.29),(60.26,152.58)],.23,BOT)
    # Pull-ups in the power bay are low current. Keep them out of the
    # bottom-side interconnect corridors as far as the logic plane.
    b.track(V,[(21.77,43),(21.77,52),(25.27,55.5),(46.45,55.5),(55.38,64.43),
               (55.38,79.67),(55.75,80.04)],.28,MID)
    b.via(V,55.75,80.04)
    b.track(V,[(19.07,82.5),(21.42,84.85),(51.7,84.85),(55.75,80.8)],.28,MID)
    b.via(V,55.75,80.8)
    b.track(V,[(38.23,199),(38.23,182.52),(55.32,165.43)],.28,MID)
    b.via(V,55.32,165.43)
    # Status traces reach the low-voltage band before the main signal search.
    b.track('D1_PRESENT',[(17.9,44.865),(17.9,49.6),(21.4,53.1),(48.5,53.1),
                          (58.05,62.65),(58.05,80.05)],.2,BOT)
    b.track('D2_PRESENT',[(42.1,197.135),(42.1,192.65),(44.65,190.1),
                          (46.9,190.1),(63.05,173.95),(63.05,163.05)],.2,BOT)
    b.track('PG12',[(23.03,82.5),(26.58,86.05),(52.95,86.05)],.23,BOT)
    b.via('PG12',52.95,86.05,.55,.25)
    b.track('PG12',[(52.95,86.05),(60.05,86.05)],.23)



def quad(c,tag,x,y,ok1,ok2):
    # Quad comparator centre at x,y with the first two outputs on the
    # left and the next two on the right. Bypass outside the VCC lead.
    t=c.track
    t(ok1,[tag,tag+':2'],.25)
    t(ok2,[tag+':13',tag+':14'],.25)
    exit_pin(c,tag+':12',x+4.32,y-.65,.28)
    xs,ys=c.pin('C'+tag)
    t(S,['C'+tag,(x-4.49,ys),(x-3.915,y-.65),tag+':3'],.27)
    exit_pin(c,'C'+tag,xs-1.07,ys,.34)
    exit_pin(c,'C'+tag+':2',xs-1.07,ys+1.55,.34)


def window(c):
    """Direct filtered threshold inputs. Local 2.5 V bus under the packages."""
    t=c.track
    rf='REF_2V5'
    for i,(tag,left,right,outs) in enumerate([
            ('LINK','LL LH','VH VL',['VOK','LOK']),
            ('AMPS','','SH SL',['IOK','BOK']),
            ('DC','DL DH','FH FL',['DCOK'])]):
        y=4+15.6*i
        ok=c.signal(tag)
        quad(c,tag,16,y,ok,c.signal(tag,14))
        for j,pt in enumerate(outs):
            x,y0=c.pin(pt)
            exit_pin(c,pt,x,y0-1.12)
            t(c.signal(pt,2),[pt+':2',tag+(':14' if j else '')],.2)
        if i==2:
            t(ok,[tag,(14.025,y-1.95),(14.775,y-1.2),
                  (17.125,y-1.2),(17.875,y-1.95),tag+':14'],.21)
        for side,group in [(-1,left),(1,right)]:
            for j,k in enumerate(group.split()):
                split=k in ['LL','LH']
                source=k+str(int(split))
                if split:
                    t('.'+k+'M',[k+'0:2',k+'1'],.24)
                x,y0=c.pin(k+'0')
                exit_pin(c,k+'0',x+side*1.05,y0,.27)
                t('.'+k,[source+':2',k+'R',k+'F'],.27)
                t(G,[k+'R:2',k+'F:2'],.32)
                exit_pin(c,k+'F:2',16+9.9*side,y0+4)
                pad=5+j if side<0 else 10-j
                if j:
                    t('.'+k,[source+':2',(16+6.55*side,y+3.4),
                             (16+4.45*side,y+1.3),f'{tag}:{pad}'],.2)
                else:
                    t('.'+k,[k+'F',(16+5.1*side,y+.7),f'{tag}:{pad}'],.2)
        for j,(lp,rp) in enumerate([(4,11),(7,8)]):
            yy=y+1.95*j
            left=f'{tag}:{lp}'
            right=f'{tag}:{rp}'
            if i==1:
                t(rf,[right,(16,yy)],.25)
            else:
                t(rf,[left,(16,yy),right],.25)
            c.via(rf,16,yy,.5,.22)
    # The signed current signal and divider have their own local filter.
    t('IHI',['UP:2',(7.925,15.97),(6.275,17.62),'MID'],.23)
    t('ILO',['MID:2','LOW',(8.75,19.7),(9.26,20.21),(11.52,20.21),(12.13,19.6),'AMPS:4'],.23)
    t('IMON',['IF','IS:2',(10.85,21.7),(11.65,20.9),'AMPS:6','AMPS:5'],.23)
    # The low-window input and pull-down follow the high-window input.
    # Any open upstream of pin 5 leaves the pull-down on the trip side.
    t('IMON',['AMPS:5',(14.67,20.25),(15.09,20.67),(15.09,22.26),
              (14.875,22.475),'FAIL'],.23)
    exit_pin(c,'FAIL:2',17.345,24.87,.26,.5,.22,steps=[(16.525,24.05)])
    exit_pin(c,'MID',6.275,16.7,.2,.5,.22)
    exit_pin(c,'AMPS:7',14.36,21.55,.2,.5,.22)
    t('IHI',[(6.275,16.7),(11.125,21.55),(14.36,21.55)],.21,BOT)
    exit_pin(c,'UP',6.275,14.59)
    exit_pin(c,'LOW:2',6.275,20.68,.26,.5,.22)
    exit_pin(c,'IF:2',6.325,24.76,.26,.5,.22)
    t(rf,['ZB:2',(13.55,26.5),(14.50,25.55),'REF',(18.575,25.55),'CZ'],.27)
    c.via(rf,16,25.55,.55,.25)
    t(rf,[(16,4),(16,37.15)],.35,BOT)
    exit_pin(c,'ZB',9.87,26.5)
    exit_pin(c,'CZ:2',22.1,26.5)
    t(G,['REF:3',(16.1,27.45),'REF:2'],.33)
    exit_pin(c,'REF:2',14.95,28.5)
    # Feedback to the supervisory comparator comes directly from the
    # amplifier, with the branch filter resistor at the comparator end.
    t('BR_I',[(-18,15.2),(-17.4,14.6),(1.6,14.6),
              (4.18,17.18),(4.18,20.28),(5.6,21.7),'IS'],.23)


def monitor(cells):
    b=cells['LIMIT'].l
    # Feed the 12 V monitor cluster from the dedicated converter, not
    # through a 15 V or 5 V distribution trace.
    b.track(S,[(54.85,90.35),(61.15,90.35)],.58,BOT)
    b.via(S,61.15,90.35)
    b.zone(S,MID,[(59.45,89.6),(86.1,89.6),(86.1,136.5),(81,136.5),
                  (81,125.6),(71.45,125.6),(71.45,136.5),(59.45,136.5)],6,.22)
    b.zone(F,MID,rect(74,126.45,80,150),6,.22)
    window(cells['LIMIT'])


    thermal(cells['T'])


def thermal(c):
    """Local comparator buses collect high, low and open-sensor faults."""
    t=c.track
    ok,hi,lo='HOT_OK','TH_HI','TH_LO'
    for i in range(3):
        u='PAIR'+str(i)
        y=6+15*i
        quad(c,u,9,y,ok,ok)
        t(ok,[u,(7.85,y-1.95),u+':14'],.23)
        c.via(ok,7.85,y-1.95,.5,.22)
        exit_pin(c,u+':4',10.46,y-.85,.21,.5,.22,[(8.15,y),(9,y-.85)])
        exit_pin(c,u+':11',9.60,y,.21,.5,.22)
        exit_pin(c,u+':7',8.6,y+1.95,.21,.5,.22)
        exit_pin(c,u+':8',10.4,y+1.95,.21,.5,.22)
        t(hi,[(8.6,y+1.95),(9.05,y+1.95)],.22,BOT)
        t(hi,[(9.6,y),(9.05,y)],.22,BOT)
        for x,dy in [(10.46,-.85),(10.4,1.95)]:
            t(lo,[(x,y+dy),(11.45,y+dy)],.21,BOT)
        for j,leg in enumerate(('AU','AV','AW','BU','BV','BW')[2*i:2*i+2]):
            f='F'+leg
            p='P'+leg
            n=leg+'_TEMP'
            a,b=(5,6) if j==0 else (10,9)
            t(n,[u+':'+str(a),u+':'+str(b)],.24)
            if j==0:
                t(n,[u+':6',(4.78,y+1.3),(4.78,y+2.1),(5.79,y+3.11),
                     (6.685,y+3.11),p+':2',f],.21)
                exit_pin(c,p,4.83,y+4)
                exit_pin(c,f+':2',4.83,y+6)
            else:
                t(n,[u+':9',(13.25,y+1.3),(13.25,y+2.825),p+':2',f],.21)
                exit_pin(c,p,10.425,y+3.0,.26,.5,.22)
                exit_pin(c,f+':2',10.475,y+5.02,.26,.5,.22)
    t(ok,[(7.85,4.05),(7.85,34.05)],.28,BOT)
    t(hi,[(9.05,6),(9.05,37.95)],.22,BOT)
    t(lo,[(11.45,5.15),(11.45,37.95)],.22,BOT)
    t(hi,['HI','BADUP:2','BADDN'],.27)
    exit_pin(c,'HI',9.05,13.06,.22,.5,.22,[(14.315,13.06)])
    t(lo,['HOTUP:2','HOTDN'],.27)
    for p,y in [('HOTDN',10),('LO',18)]:
        exit_pin(c,p,14.05,y,.22)
        t(lo,[(14.05,y),(11.45,y)],.22,BOT)
    for k in ['HOTUP','BADUP','PU']:
        x,y=c.pin(k)
        exit_pin(c,k,x+(1.12 if k!='PU' else -1.12),y,.27)
    for a,b in [('HOTDN','HI'),('BADDN','LO')]:
        t(G,[a+':2',b+':2'],.32)
        exit_pin(c,b+':2',18.11,c.pin(b)[1])
    t(ok,['PAIR1:14',(16.425,19.05),(17.025,19.65),'PU:2'],.25)



def apply(b,stage=5):
    import place_supply
    cells={c.name:c for c in place_supply.power_cells(b)}
    branch(cells['IN'])
    if stage>0:
        for label in ['D1','D2']:
            dump(cells[label])
    if stage>1:
        for label in ['SAFE','DRV']:
            primary(cells[label])
    if stage>2:
        secondary(cells['DC'])
    if stage>3:
        distribution(b)
    if stage>4:
        monitor(cells)

