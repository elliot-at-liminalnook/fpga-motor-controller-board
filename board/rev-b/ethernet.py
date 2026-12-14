"""Ethernet port on RevB-H. Keep high speed paths on the front over In1 ground."""
import math
from design import G,F,V
from layout import Cell,TOP,G1,P2,MID,G4,BOT,rect,mm,k
from power_copper import exit_pin

DIFF=.15
SIGNAL=.16


def void(b,name,poly,layers):
    """A copper-free interior region. Signal and power vias remain subject to checks."""
    area=k.ZONE(b.pcb)
    area.SetIsRuleArea(True)
    area.SetZoneName(name)
    area.SetDoNotAllowZoneFills(True)
    area.SetDoNotAllowTracks(True)
    area.SetDoNotAllowVias(True)
    area.SetDoNotAllowPads(False)
    area.SetDoNotAllowFootprints(False)
    ls=k.LSET()
    for layer in layers:
        ls.AddLayer(b.pcb.GetLayerID(layer))
    area.SetLayerSet(ls)
    p=area.Outline()
    p.NewOutline()
    for x,y in poly:
        p.Append(mm(x),mm(y))
    b.pcb.Add(area)


def measure(c,pts):
    coords=list(map(c.point,pts))
    return sum(math.dist(a,b) for a,b in zip(coords,coords[1:]))


def wire(c,net,path,width=SIGNAL):
    c.track(net,path,width)
    return measure(c,path)


def pair(c):
    # From the PHY through the two opposite pads of each ESD channel to
    # the magnetics. Centre spacing along the parallel run is 0.60 mm.
    # Four extra millimeters of matched straight pair let the jack
    # project through a panel. Keep protection, taps and shield together.
    paths={
      'MDI_TP':['PHY:11',(252.03,120.1),(252.73,119.4),(267.45,119.4),
                (267.55,119.5),'ES','ES:10',(269.95,119.5),(270,119.45),
                (274.14,119.45),(276.89,116.7),'J'],
      'MDI_TN':['PHY:10',(252.28,120.5),(252.78,120),(263.4,120),
                (263.96,120.56),(264.59,120.56),(265.15,120),'ES:2','ES:9',
                (269.95,120),(270,120.05),(271.28,120.05),
                (271.84,120.61),(272.47,120.61),(273.03,120.05),
                (274.7,120.05),(275.51,119.24),'J:3'],
      'MDI_RP':['PHY:8',(253.06,121.5),(253.31,121.25),(267.27,121.25),
                (267.52,121),'ES:4','ES:7',(269.98,121),(270.18,121.2),
                (274.60,121.2),(275.57,120.23),(276,120.23),(276.28,120.51),'J:4'],
      'MDI_RN':['PHY:7',(253.10,121.9),(253.15,121.85),(267.35,121.85),
                (267.7,121.5),'ES:5','ES:6',(269.95,121.5),(270.25,121.8),
                (274.95,121.8),(276.2,123.05),'J:6']}
    lengths={n:wire(c,n,p,DIFF) for n,p in paths.items()}
    assert all(abs(lengths['MDI_'+s+'P']-lengths['MDI_'+s+'N'])<.01 for s in 'TR')
    print('Ethernet to magnetics',lengths)
    # Energy from the protective array returns on either side of the part.
    c.track(G,['ES:3','ES:8'],.26)
    exit_pin(c,'ES:3',267.22,120.5,.25,.46,.2)
    exit_pin(c,'ES:8',269.82,120.5,.25,.46,.2)
    # Centre taps have separate returns. J:5 is already a through hole.
    c.track('CT_T',['J:2',(280.44,111.515),'CT'],.36)
    c.track('CT_R',['J:5',(276.42,123.26),(276.42,129.4),(277.15,130.13)],.35,BOT)
    exit_pin(c,'CR',277.15,130.13,.38,.6,.3)
    exit_pin(c,'CR:2',275.99,132.775)
    exit_pin(c,'CT:2',281.125,109.55)
    exit_pin(c,'SH:2',280.8,132.5,.4)
    # The grounded LED-side return stops at the magnetics. The housing
    # and the internal termination return use a separate chassis island.
    c.zone('CHASSIS',[TOP,BOT],[(282.25,110.4),(292.7,110.4),(292.7,134.4),
                               (283.3,134.4),(282.45,133.55),(282.45,127.1),
                               (279.31,127.1),(279.31,124.46),(282.25,124.46)],6,.42)
    void(c.l,'Ethernet magnetics',[(281.65,108.4),(293.95,108.4),(293.95,135.1),
                                  (281.65,135.1),(281.65,127.55),(278.78,127.55),
                                  (278.78,124.05),(281.65,124.05)],[G1,P2,MID,G4])
    # Short top necks give the centre pad two escapes without a solder
    # absorbing hole in the exposed pad.
    c.track(G,['PHY:21','PHY:25','PHY:9'],.36)
    exit_pin(c,'PHY:21',247.56,121,.23,.46,.2)
    exit_pin(c,'PHY:9',252.52,121,.23,.46,.2)


def apply(b,stage=4):
    c=Cell(b,'ETH')
    pair(c)
    if stage>1:
        rmii(c)
    if stage>2:
        clock(c)
    if stage>3:
        power(c)



def rmii(c):
    # Match physical socket order to the PHY. Keep all synchronous signals
    # on top. The three output resistors are in series, the straps are not.
    from place_control import X,Y
    p=Cell(c.l,'SOM',X,Y)
    routes=[
        ('MDC',33,117.50,[(231.85,117.5),(237.55,111.8),'MC',
                          (243.3,111.8),(249.5,118),'PHY:16']),
        ('RX_D1',35,118.7,[(233.45,118.7),(237.6,114.55),'STR0',
                            (245.325,114.55),(249.1,118.325),'PHY:17']),
        ('RX_D0',37,119.4,[(234.68,119.4),(236.78,117.3),'STR1',
                            (247.1,117.3),(248.675,118.875),'PHY:18']),
        ('CRS_DV',39,120.15,[(236.25,120.15),(237.25,121.15),'STR2',
                             (246.1,121.15),(246.55,120.7),(247.1,120.7),
                             (247.3,120.5),'PHY:20']),
        ('RX_ER',41,120.85,[(235.35,120.85),(238.25,123.75),'STR3',
                             (244.3,123.75),(246.55,121.5),'PHY:22']),
        ('TX_D0',43,121.65,[(234.85,122.4),(238.75,126.3),
                             (243.02,126.3),(247.42,121.9),'PHY:23']),
        ('TX_D1',47,122.46,[(234.45,124.25),(237.2,127),
                             (243.9,127),(248.575,122.325),'PHY:24']),
        ('TX_EN',49,123.27,[(234.05,126.1),(236,128.05),'IDLE',
                             (243.9,128.05),(249.1,122.85),'PHY']),
        ('CLK50',51,124.08,[(200.24,124.08),(203.81,127.65),
                              (233.65,127.65),(236.75,130.75),'STR4',
                              (242.6,130.75),(249.5,123.85),'PHY:2'])]
    lengths={}
    for j,(name,n,lane,tail) in enumerate(routes):
        start=p.coord(*p.pin('J1',n))
        sy=123.05+.17*j
        assert sy>lane
        line=[start,(start[0],sy),(start[0]+sy-lane,lane)]
        source=p.signal('J1',n)
        # Measure to the real resistor and PHY contacts. Moving a pad
        # changes the target and/or the free length of its route.
        if source!=name:
            assert source==name+'_SRC'
            anchor=c.pin(name)
            if name!='MDC':
                x=203.14-(j-5)*1.04
                line.extend([(x,lane),(x+anchor[1]-lane,anchor[1])])
        # Add two shallow parallel jogs to the short receive lines. Two
        # diagonals per jog replace the same straight horizontal distance.
        unit=2*(math.sqrt(2)-1)
        if name in ('RX_D0','CRS_DV','RX_ER'):
            y={'RX_D0':119.4,'CRS_DV':121.15,'RX_ER':123.75}[name]
            x={'RX_D0':211.75,'CRS_DV':210.65,'RX_ER':209.70}[name]
            line.extend([(x,lane),(x+y-lane,y)])
            if name!='RX_D0':
                tail=tail[2:]
            h=(lengths['RX_D1']-measure(c,line+tail))/(2*unit)
            assert h>0.
            for centre in (217.2,226.8):
                line.extend([(centre-.55-h,y),(centre-.55,y+h),
                             (centre+.55,y+h),(centre+.55+h,y)])
        if name in ('TX_D0','TX_D1','TX_EN','CLK50'):
            x={'TX_D0':209.25,'TX_D1':210.3,'TX_EN':211.50,'CLK50':212.26}[name]
            y1,y2=tail[0][1],tail[1][1]
            stop={'TX_D0':233.45,'TX_D1':235.1,'TX_EN':236,'CLK50':237.4}[name]
            if name=='CLK50':
                line+=tail[:2]
                tail=tail[2:]
                y1,y2=tail[0][1],tail[1][1]
            target=lengths['RX_D1'] if name=='CLK50' else 63.45
            ends=[name,name+':2'] if source!=name else []
            base=[(x,y1),(x+y2-y1,y2),(stop,y2),*tail[2:]]
            plain=measure(c,line+ends+base)
            y=y2+(target-plain)/unit
            assert y>=y2>=y1 and stop-y+y2>x+y-y1
            tail=[(x,y1),(x+y-y1,y),(stop-y+y2,y),(stop,y2),*tail[2:]]
        if source!=name:
            l1=wire(c,source,line+[name])
            lengths[name]=l1+math.dist(anchor,c.pin(name,2))+wire(c,name,[name+':2',*tail])
        else:
            lengths[name]=wire(c,name,line+tail)
    print('FPGA to PHY mm including series parts', {k:round(v,3) for k,v in lengths.items()})
    for tag in ['MC','STR0','STR1','STR2','STR3','STR4','IDLE']:
        x,y=c.pin(tag,2)
        exit_pin(c,tag+':2',x+1.13,y)



def clock(c):
    t=c.track
    # 25 MHz input and its source resistor, clear of the MDIO pull-up.
    t('XT_OUT',['XO:3','XT'],SIGNAL)
    t('XT25',['PHY:13',(250.9,119.24),(251.65,118.49),(252.54,118.49),
              (253.975,117.055),'XT:2'],SIGNAL)
    t('XT_EN',['XO',(257.85,110.08),(258.53,109.4),(261.355,109.4),
               (261.825,109.87),'XEN:2'],.21)
    t(V,['XEN','CXT','XO:4'],.36)
    exit_pin(c,'XO:4',257.85,114.03,.4)
    exit_pin(c,'XO:2',254.34,110.85,.4)
    exit_pin(c,'CXT:2',262.62,112.65,.39)
    t('PHY_BIAS',['PHY:14',(250.5,118.5),(251.825,117.175),'BIAS'],.16)
    exit_pin(c,'BIAS:2',250.175,115.73)
    exit_pin(c,'MGT',247.45,112.3)
    exit_pin(c,'MGT:2',250.225,113.42,.21)
    exit_pin(c,'PHY:15',250.125,117.82,.18,.48,.22,[(250,118.24),(250.125,118.115)])
    t('MDIO',[(197.4,127.5),(197.95,126.95),(197.95,125.35),(198.9,124.4),
              (243.2,124.4),(246,121.6),(248.7,121.6),(250.125,120.175),(250.125,117.82)],SIGNAL,MID)
    t('MDIO',[(250.125,117.82),(250.125,117.225),(249.5,116.6),(249.5,114.145),(250.225,113.42)],SIGNAL,BOT)
    # Strap LED and reset/power-down paths must remain off the clock line.
    exit_pin(c,'PD',248.05,128.8)
    t('NPD',['PHY:3',(250,124.1),(249.53,124.57),(249.53,127.455),'PD:2'],.17)
    t('LINK_LED',['PHY:4',(250.5,124.53),(250.275,124.755),'STR5',
                  (250.275,126.625),'LED'],.17)
    exit_pin(c,'STR5:2',252.03,126.73,.27)
    exit_pin(c,'PHY:5',251.49,124.1,.16,.48,.22,[(250.9,123.51)])


def power(c):
    t=c.track
    # Digital and analog local supply networks with separate ground vias.
    t(V,['PHY:19',(247.57,120.1),(247.345,119.875),'IO0'],.2)
    t(V,['IO0','IO1','IO2','IO3'],.4)
    t(G,['IO0:2','IO1:2','IO2:2','IO3:2'],.4)
    for x in (245.75,243.95):
        for net,y in [(V,119.875),(G,118.325)]:
            c.via(net,x,y,.50,.22)
    exit_pin(c,'IO3',239.8,120.07,.4)
    exit_pin(c,'IO3:2',239.8,118.17,.4)
    av='PHY_3V3'
    t(av,['PHY:6',(251.70,122.7)],.21)
    t(av,[(251.70,122.7),(253.65,124.65),'ANA0','ANA1','ANA2','ANA3'],.39)
    t(av,['ANA3',(260.20,124.75),(261.375,125.925),(261.375,127.725),'BEAD:2'],.53)
    exit_pin(c,'BEAD',257.16,128.35,.47,.6,.3,[(257.46,128.65)])
    t(G,['ANA0:2','ANA1:2','ANA2:2','ANA3:2'],.45)
    for j in range(3):
        exit_pin(c,'ANA'+str(j)+':2',253.65+j*1.85,127.55,.39)

