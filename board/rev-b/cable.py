"""Two isolated CAN cable connectors on a single externally powered trunk."""
from layout import TOP,G1,P2,MID,G4,BOT,Cell,rect
from design import G,V
from power_copper import exit_pin
from ethernet import void


def apply(b):
    c=Cell(b,'CAN')
    t=c.track
    ret,plus='.GND','.5V'
    # Exclude host ground even where the board-side and cable-side
    # circuits have pads on different layers. This is functional separation.
    void(b,'CAN barrier',rect(276.35,135.2,279.7,166.1),[TOP,G1,P2,MID,G4,BOT])
    limits=rect(279.85,137.75,293.45,163.4)
    c.zone(ret,[G1,G4],limits,6,.2)
    c.zone(plus,P2,limits,6,.2)
    t(G,['CAN:2',(274.08,148.825),(274.85,148.055),(274.85,146.425),'CP:2'],.37)
    exit_pin(c,'CAN:2',274.85,148.825,.36)
    exit_pin(c,'CP:2',273.725,144.1)
    exit_pin(c,'CAN:8',274.85,156.445,.36)
    t(V,['CP',(272.175,146.78),'CAN'],.39)
    exit_pin(c,'CP',272.175,144.1,.4)
    exit_pin(c,'PULL',267.77,149.9,.31)
    t('CTX',['PULL:2',(270.575,150.095),'TX:2'],.24)
    t('CTX',['CAN:3',(270.575,150.095)],.23)
    t('CRX',['CAN:5',(271.225,152.635),(270.575,153.285),'RX'],.23)
    # Power and ground for each physical end of the cable. Wire order is
    # unchanged at the second port. Only CAN_H changes layers.
    for p,x,y in [('JA',285.425,142.5),('JA:4',289.175,142.5),
                  ('JB',289.175,159.55),('JB:4',285.425,159.55)]:
        exit_pin(c,p,x,y,.41,.65,.3)
    t('.H',['JA:2',(286.675,142.84),(285.85,143.665),(285.85,149.55),'ESD'],.16)
    t('.L',['JA:3',(287.925,142.84),(286.77,143.995),(286.77,150.53),'ESD:2'],.16)
    exit_pin(c,'ESD:3',289.27,150.65,.44,.65,.3)
    t('.H',['CAN:13',(283.35,151.365),(285.015,149.7),'ESD'],.16)
    t('.L',['CAN:12',(284.665,152.635),'ESD:2'],.16)
    c.via('.H',284.44,150.275,.5,.22)
    c.via('.H',286.75,152.45,.5,.22)
    t('.H',[(284.44,150.275),(286.615,152.45),(286.75,152.45)],.16,BOT)
    t('.H',[(286.75,152.45),'END',(287.925,154.7125),'JB:2'],.16)
    t('.L',['ESD:2',(285.24,152.06),(285.24,154.9525),'END:2','JB:3'],.16)
    t(plus,['C2','CT1','CAN:16'],.48)
    t(ret,['C2:2','CT1:2'],.48)
    exit_pin(c,'C2',283.98,142.55,.45,.6,.3)
    exit_pin(c,'C2:2',280.1,142.55,.44,.6,.3)
    exit_pin(c,'CT1:2',280.1,145.3,.45,.6,.3)
    exit_pin(c,'CAN:15',280.1,148.825,.48,.6,.3)
    exit_pin(c,'CAN:16',284.04,147.555,.47,.6,.3)
    for n,y in [(9,156.445),(10,155.175)]:
        exit_pin(c,'CAN:'+str(n),280.1,y,.48,.6,.3)
    t(ret,['CAN:10','CAN:9',(281.475,157.22),'CT2:2'],.51)
    t(plus,['CAN:11',(283.55,153.905),(284.04,154.395),(284.04,157.785),'CT2'],.46)
    exit_pin(c,'CT2:2',280.1,158.8,.46,.6,.3)
    c.via(plus,284.04,154.395,.6,.3)
    exit_pin(c,'CT2',283.025,160,.46,.6,.3)

