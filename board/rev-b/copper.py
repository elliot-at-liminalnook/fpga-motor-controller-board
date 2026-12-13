"""Local DC link, phase switch and motor conductor geometry for RevB-H."""
from design import P,G,V,A
from layout import TOP,G1,P2,MID,G4,BOT,rect,Cell,W_LEG,BAY


def fields(c,n,x,y,dx,dy,count,size=.6,drill=.3):
    for i in range(count):
        c.via(n,x+i*dx,y+i*dy,size,drill)


def with_cable_gap(x0,y0,x1,y1):
    """Excise the CAN island on every reference plane before filling."""
    return [(x0,y0),(x1,y0),(x1,134.55),(276.45,134.55),
            (276.45,166.65),(x1,166.65),(x1,y1),(x0,y1)]


# Keep the post-fill waist clear of KiCad's 0.15 mm connection floor,
# including the fine notches left between nearly tangent via clearances.
PLANE_WEB=.28


def main_planes(b,partial):
    ground=rect(0,0,b.w,b.h) if partial else with_cable_gap(0,0,b.w,b.h)
    b.zone(G,[G1,G4],ground,priority=1,clearance=.2,minimum=PLANE_WEB)
    if partial:
        b.zone(P,P2,rect(0,0,b.w,71.85),priority=1,clearance=.42)
        b.zone(V,P2,rect(0,72.5,b.w,b.h),priority=1,clearance=.2,minimum=PLANE_WEB)
    else:
        b.zone(P,P2,[(0,0),(b.w,0),(b.w,71.85),(54,71.85),(54,b.h-71.85),
                     (b.w,b.h-71.85),(b.w,b.h),(0,b.h)],priority=1,clearance=.42)
        b.zone(V,P2,with_cable_gap(55,72.5,b.w,b.h-72.5),priority=1,clearance=.20,minimum=PLANE_WEB)
    # One unbroken polygon per row. KiCad reports an intersection where
    # separate same-priority zones share even a single boundary segment.
    repeats=1 if partial else 3
    feedpoints=[(21,74),(21,72.5),(22.8,72.5),(22.8,74),(70.5,74),
                (70.5,52.1),(71.6,51),(74,51),(74,53),(72.4,54.6),(72.4,74)]
    row=[(0,74)]+[(x+W_LEG*i,y) for i in range(repeats) for x,y in feedpoints]
    row.extend([(W_LEG*repeats,74),(W_LEG*repeats,75.6),(0,75.6)])
    Cell(b,'rowA',0 if partial else BAY).zone(A,MID,row,4,.3)
    if not partial:
        Cell(b,'rowB',BAY+3*W_LEG,b.h,180).zone(A,MID,row,4,.3)


def bridge(c):
    z=c.zone
    t=c.track
    # Link and return from DC0..3. Positive terminals of the bulk pair meet
    # in the middle. Keep the unstitched area between the ceramics short.
    z(P,TOP,[(38,35.2),(38.4,34.55),(48.8,34.55),(49.6,35.35),(49.6,41.6),
             (52.2,41.6),(52.2,44),(50,45.4),(46.6,45.4),(46.6,53.2),
             (45,58.6),(45,72),(33.55,72),(33.55,63),(37.85,61),(37.85,44),
             (38,43.85)],4,.34)
    z(G,TOP,[(29.12,40.1),(37.15,40.1),(37.15,60.5),(32.7,62.7),(32.7,72),
             (24.5,72),(24.5,63),(28.2,59.3),(28.2,46.8),(29.12,46.8)],4,.3)
    z(G,TOP,rect(46,62,54.5,72),4,.3)
    # The switch node meets the inner end of shunt 1. Retain a gap for the
    # two Kelvin traces on the north side of the shunt. No gate return via
    # in either high-current tab.
    z('.SW',TOP,[(23.15,30.1),(26,29.15),(34.3,29.15),(36.05,27.4),
                 (37.9,27.4),(37.9,22.53),(42.6,22.53),(45.88,25.81),
                 (45.88,34.26),(38.1,34.26),(37.6,34.76),(37.6,39.52),
                 (25.45,39.52),(25.45,32.6),(23.15,32.6)],5,.32)
    z('.MOTOR',TOP,[(18.5,17.4),(27.2,17.4),(29.6,20.75),(32.8,22.45),
                    (35.04,22.45),(35.04,26.75),(19.8,26.75),(18.5,25.45)],5,.35)
    # Reinforcement under the two tabs and motor exit. No signal routing
    # through these backside patches. Touching cooling metal needs insulation.
    z('.SW',[MID,BOT],[(25.15,28.45),(33.7,28.45),(36,26.15),(37.35,26.15),
                       (37.35,22.1),(43,22.1),(46.35,25.45),(46.35,34.18),
                       (38,34.18),(37.65,34.53),(37.65,39.75),(25.15,39.75)],4,.38)
    z('.MOTOR',[MID,BOT],[(18.6,17.55),(29.3,17.55),(33,20.9),(35.25,21.9),
                           (35.25,26.35),(34,27.55),(18.6,27.55)],4,.38)
    z(P,[MID,BOT],[(38.12,35.35),(38.8,34.67),(49.85,34.67),(49.85,45.8),
                   (45.75,50.3),(45.75,71.85),(33.4,71.85),(33.4,63.2),
                   (38.12,60.8)],4,.38)
    z(G,BOT,[(29.1,40.45),(37.25,40.45),(37.25,60.3),(32.55,62.7),(32.55,72),
             (24.5,72),(24.5,63),(27.8,59.7),(27.8,47),(29.1,45.7)],4,.2)
    # Bond the top to two parallel lower layers. Via rings are beside,
    # never in, the paste lands. Gaps for the respective opposite net.
    for y in [29.7,39.0]:
        fields(c,'.SW',27,y,1,0,10)
    fields(c,'.SW',25.82,30.75,0,1,7)
    fields(c,'.SW',37.22,30.75,0,1,8)
    for y in [29.6,33.8]:
        fields(c,'.SW',39.15,y,1.15,0,6)
    fields(c,'.SW',37.1,27.85,1.1,0,5)
    fields(c,'.SW',40.7,23.15,0,1.1,3)
    fields(c,'.SW',41.9,23.15,0,1.1,3)
    fields(c,'.SW',38.4,26.85,1.1,0,4)
    fields(c,'.MOTOR',32.35,23.05,0,1.05,4)
    fields(c,'.MOTOR',31.25,23.05,0,1.05,4)
    fields(c,'.MOTOR',30.15,22,0,1.05,5)
    fields(c,'.MOTOR',29.05,21,0,1.05,6)
    for y in [35.0,44.27]:
        fields(c,P,39,y,1,0,10)
    fields(c,P,49.15,35.95,0,1,8)
    for y in [40.24,44.3]:
        fields(c,G,29.7,y,1.13,0,6)
    for i in range(4):
        fields(c,P,40.27,45.35+3.5*i,0,1.7,2)
        fields(c,G,34.73,45.35+3.5*i,0,1.7,2)
    # Bulk entry from opposite surface and supply planes.
    for x,n in [(28.35,G),(36.65,P),(42.35,P),(50.65,G)]:
        for y in [64.9,71.1]:
            fields(c,n,x-1.6,y,1.6,0,3)
    # Damping components.
    t('.DAMP',['RDC:2','CDC'],.95)
    t('.SNH',['SNH:2','SCH'],1.3)
    t('.SNL',['SNL:2','SCL'],1.3)
    t(G,['SCL:2',(23.2,39.075)],.68)
    c.via(G,23.2,39.075)
    t('.SW',['SCH:2',(50.425,34.65),(49.65,34.65),(48.75,33.75),(45.4,33.75)],.66)
    # Tie the two source return pins to the source row at its inner edge.
    # The driver reference leaves the other end, away from load current.
    for n,s,x,y,d in [(G,'L',28.5,42.25,1),('.SW','H',46.5,31.75,-1)]:
        t(n,[(x,y-d*.95),(x+d*1.2,y-d*.95)],.52)
        t(n,[(x,y+d*1.0),(x,y+d*2.1)],.48)
        c.via(n,x,y+d*2.1)
        t(n,[(x,y+d*2.1),(x+.425*d,y+2.525*d),'GS'+s+':2'],.34)
        t('.G'+s,['Q'+s,(x-1.2*d,y+3.0*d),'GS'+s],.4)



def driver(c,s):
    """Keep the turn-on, turn-off and clamp paths on the component side."""
    high=s=='H'
    vs,vdd,drain=('.SW','.FLOAT',P) if high else (G,A,'.SW')
    def turn(x,y):
        return (75-x,74-y) if high else (x,y)
    def t(n,path,w=.3,layer=TOP):
        steps=[]
        for p in path:
            if isinstance(p,str):
                k,_,j=p.partition(':')
                steps.append(k+s+':'+(j or '1'))
            else:
                steps.append(turn(*p))
        c.track(n,steps,w,layer)
    def tie(n,x,y,from_pad,w=.44,size=.6,drill=.3):
        t(n,[from_pad,(x,y)],w)
        c.via(n,*turn(x,y),size,drill)
    gate='.G'+s
    # The 100 nF bypass goes immediately outside the rail pins, before
    # the two gate resistors. Only ON passes through the 0603 pad gap.
    t('.ON'+s,['DRV:4',(19.1,43.385),(19.685,42.8),(21.65,42.8),(22.5,43.65),'ON'],.32)
    t('.OFF'+s,['DRV:6',(21.6,40.845),(22.055,41.3),'OFF'],.46)
    t(gate,['DRV:7',(21.6,39.575),(22.175,40.15),(24.8125,40.15),'OFF:2'],.46)
    t(gate,['OFF:2',(25.35,41.3),(26.30,42.25),'Q'],.65)
    t(gate,['ON:2',(25.35,43.65),(26.75,42.25),'Q'],.65)
    t(vdd,['DRV:5',(19.55,42.115),(19.64,42.025),'CG'],.57)
    t(vs,['DRV:3',(19.55,44.655),(20.55,43.655),'CG:2'],.50)
    t(vs,['DRV:3',(19.86,44.655),(20.28,45.075),'BLK:2'],.38)
    tie(vs,19.8,44.53,'DRV:3',.44)
    tie(vs,16.45,38.305,'DRV:8')
    tie(vs,19.4,35.425,'CB:2',.58)
    tie(vdd,20.6,37.06,'CB',.62)
    tie(vdd,16.45,42.115,'DRV:5',.52)
    t(vdd,[(16.45,42.115),(16.45,41.21),(20.6,37.06)],1.15,MID)
    # Fault sensing, forward clamp and reverse clamp.
    des='.DES'+s
    t(des,['DRV:2',(19.7,45.925),'BLK',(22,46.625),'DES'])
    t(des,['BLK',(20.4,48),(20.95,48.55)])
    t(des,['DRV:2',(16.7,45.925),(15.1625,47.4625),'Z:3'])
    t('.DA'+s,['DES:2',(24.175,47.85),(23.35,48.675),'DS:2'])
    tie(vs,18.4,48.3,'DRV',.36)
    tie(vs,18.53,51.25,'Z',.4)
    tie(vs,22.22,51.35,'NEG:2',.46)
    tie(drain,26.15,47.82,'DS',.32)
    if not high:
        t(drain,[(26.15,47.82),(26.15,39.25),(27,39.25)],.32,MID)
    else:
        # A separate AC return to S2. The bias supply returns here too.
        c.zone(vs,G1,[(45.98,27.0),(49,27),(51,25),(51,21.1),(59.5,21.1),
                       (59.5,56.6),(51.3,56.6),(51.3,36.8),(49.5,36.8),
                       (49.5,34.1),(45.98,34.1)],5,.28)
    # Input-side bypass and return.
    t(V,['DRV:15',(7.2,45.925),'CD'],.47)
    tie(G,4.6,47.85,'CD:2')
    tie(V,4.6,45.95,'CD')
    tie(G,7.12,38.305,'DRV:9')



def bias(c):
    """UCC14141. Isolated-side return lands on the source reference, not on the logic ground."""
    t=c.track
    z=c.zone
    sw='.SW'
    hv='.FLOAT'
    # The high-frequency bypass has an uninterrupted connection to pins
    # 6/7 and 8. The bulk capacitors parallel it on the same side.
    z(G,TOP,[(65.35,42.85),(74.9,42.85),(74.9,48.8),(71.1,48.8),
             (70.24,50.88),(65.35,50.88)],6,.22)
    z(G,BOT,rect(65.25,42.8,74.95,56.6),5,.25)
    z(A,TOP,[(66.3,51.0),(70.3,51.0),(71.15,49.65),(74.95,49.65),(74.95,53.6),
             (70.8,53.6),(69.5,52.14),(66.3,52.14)],6,.18,minimum=.16)
    t(A,['BIAS:7',(68.5,51.225),(68.97,51.695),'BI0'],.36)
    t(A,['BIAS:6',(68.5,51.875),(68.68,51.695),'BI0'],.36)
    t(G,['BIAS:8',(68.6,50.575),(69.03,50.145),'BI0:2'],.36)
    fields(c,G,66,44.2,0,1.13,6)
    for x in [69.13,70.27]:
        fields(c,G,x,44.2,0,1.13,5)
    t(G,['BIAS:5',(65.9,52.525)],.36)
    c.via(G,65.9,52.525)
    t(G,['BIAS','BIAS:2',(65.9,54.475)],.36)
    c.via(G,65.9,54.475)
    t(G,['BI2:2',(72.75,56.8)],.62)
    c.via(G,72.75,56.8)
    fields(c,A,72,51.55,1.4,0,2)
    t(V,['BIAS:4',(68.8,53.175),(69.4,53.775)],.3)
    c.via(V,69.4,53.775)
    t('.BIAS_BAD',['BIAS:3',(68.55,53.825),(68.95,54.225),(68.95,57.225),'PGB:2'],.22)
    # VDD and VEE. The return land bridges the VEE pins 19..27 and
    # conducts heat to a secondary-side patch. Keep the feedback pair out.
    z(sw,TOP,rect(52.05,42.95,59.62,49.58),6,.25)
    z(sw,BOT,rect(51.45,42.95,59.72,53.05),6,.28)
    for x in (54.7,55.75,59.05):
        fields(c,sw,x,44.05,0,1.11,4)
    t(hv,['BIAS:28',(56.15,49.925),(56.,49.775),'BO0'],.36)
    t(hv,['BIAS:29',(56.14,50.575),(55.34,49.775)],.36)
    t(hv,['BO0',(54.25,49.775),(52.95,48.475),'BO1'],.57)
    t(sw,['BIAS:30',(56.25,51.225),(56.15,51.325),'BO0:2','BO1:2'],.36)
    t(sw,['BIAS:31',(56.1,51.875),(55.55,51.325)],.36)
    t(sw,['BO1:2',(52.6,50.28)],.57)
    c.via(sw,52.6,50.28)
    t(hv,['BO1',(52.6,47.2)],.55)
    c.via(hv,52.6,47.2)
    t(hv,[(52.6,47.2),(52.6,43.1),(54.4,41.3),(54.4,36.94)],.86,MID)
    # Both feedback inputs use the same divider for a single output.
    # Pin 35 has a dedicated trace from the divider, tied once at pin 36.
    t('.FB',['BIAS:33','BIAS:34'],.34)
    t('.FB',['BIAS:33',(56.3,53.175),(56.2,53.275),'CFB','FB2','FB1:2'],.29)
    t(sw,['BIAS:35',(56.16,54.475),(55.76,54.875),'CFB:2','FB2:2'],.28)
    t(sw,['BIAS:35','BIAS:36',(57.525,56.03)],.33)
    c.via(sw,57.525,56.03)
    # Sense at the driver capacitor via a separate trace. The force path
    # uses the middle layer, including a branch to the current acquisition.
    t(hv,['FB1',(50.75,54.925),(50.28,54.455),(50.28,45.35),(52,43.63),
          (52,36.52),(52.895,35.625),'CBH'],.18)
    t(hv,['LIM',(50.8,21.35)],.32)
    c.via(hv,50.8,21.35)
    t(hv,[(50.8,21.35),(50.8,32.85),(54.4,36.45),(54.4,36.94)],.38,MID)



def receiver(c):
    """Keep the two ADC input conductors separate to the shunt fingers."""
    t=c.track
    neg='.GND_SENSE'
    pos='.SENSE_I'
    supply='.V5ISO'
    c.zone(neg,G1,[(27.4,12),(49.9,12),(49.9,21.4),(39,21.4),(38.1,22.3),
                   (38.1,24.05),(36.8,24.05),(34.5,21.75),(30.6,21.75),
                   (28.6,19.75),(27.4,19.75)],5,.2)
    # Shunt pin 3 has one via to sensor common and a separate branch
    # to the input resistor. Pin 4 also feeds the analog trip comparator.
    t(neg,['SH:3',(36.95,24.5),(36.95,23.1),(35.525,21.675),'ISON'],.22)
    t(neg,['SH:3',(37.55,24.3),(37.55,23.55)],.28)
    c.via(neg,37.55,23.55)
    t(pos,['SH:4',(35.5,24.5),(35.5,23.02),(34.91,22.43),(32.505,22.43),'ISOP'],.22)
    t(pos,[(35.5,24.2),(36.05,23.65)],.23)
    c.via(pos,36.05,23.65)
    t(pos,[(36.05,23.65),(37.825,21.875),(38.78,21.875)],.22,MID)
    c.via(pos,38.78,21.875)
    t(pos,[(38.78,21.875),'OCIN'],.24)
    t('.AINP',['MOD:2',(32.115,18.21),'CIN',(31.975,19.8),'ISOP:2'],.24)
    t('.AINN',['MOD:3',(33.385,18.21),'CIN:2',(33.525,19.8),'ISON:2'],.24)
    t('.WIN',['OC:2','CWIN',(40.375,19.8),'OCIN:2'],.24)
    t('.TRIP_REF',['OC:3',(41.635,18.01),'REF','CREF'],.24)
    t(neg,['REF:2','CREF:2'],.27)
    for pin,x,y in [('MOD:4',35.65,16.30),('CMA:2',27.9,19.55),
                    ('COA:2',37.05,20.98),('CWIN:2',38.6,19.73),('OC:4',43.95,16.3),
                    ('REF:2',44.95,18.5),('CRIN:2',48.95,18.85),
                    ('CROUT:2',48.95,12.95),('REG:3',48.45,14.25)]:
        t(neg,[pin,(x,y)],.32)
        c.via(neg,x,y)
    t(supply,['REG','CROUT'],.46)
    t(supply,[(46.315,13.86),(30.845,13.86),'MOD'],.42)
    t(supply,[(39.095,13.86),'OC',(39.095,16.9),(38.395,17.6),(37.725,17.6),'COA'],.38)
    t(supply,['MOD',(30.845,17.35),(29.82,18.375),'CMA'],.38)
    t('.VAUX',['REG:2',(46.35,18.725),'CRIN'],.44)
    t('.VAUX',[(46.35,16.82),(47.09,17.56),(50.17,17.56),'LIM:2'],.32)
    # Low-voltage side. Independent return vias at the capacitor and
    # ground lead, leaving the pad gap for the SD line.
    for k,x in [('M',32.75),('O',41)]:
        tag='MOD' if k=='M' else 'OC'
        cap='C'+k+'D'
        t(V,[tag+':8',(x-1.905,4.13),cap,(x-.775,1.8)],.35)
        c.via(V,x-.775,1.8)
        t(G,[cap+':2',(x+.775,1.8)],.35)
        c.via(G,x+.775,1.8)
        t(G,[tag+':5',(x+3,5.4)],.35)
        c.via(G,x+3,5.4)
    t('.DOUT',['MOD:6',(33.385,4.4),(33.82,3.965),(34.41,3.965),'SD'],.18)
    t(G,['OC:7',(40.365,6.95)],.26)
    c.via(G,40.365,6.95)



def rails(c):
    # Two separate 3.3 V stitches into each side of the cell. The 15 V
    # connection continues from one cell to the next along y=74.8.
    c.zone(V,MID,[(.2,.3),(75.8,.3),(75.8,73.8),(60,73.8),
                  (62.5,56),(62.5,10.5),(25,10.5),(14,26),
                  (14,48),(20.5,54.5),(20.5,73.8),(.2,73.8)],2,.24)
    for x in (6,14,64,68):
        c.via(V,x,73.1)
    t=c.track
    t(A,[(16.45,42.115),(14.95,43.615),(14.95,48.75),(16.5,50.3),(16.5,52.35),
         (17.4,53.25),(20.9,53.25),(21.9,54.25),(21.9,73.5)],.86,MID)
    t(V,['PGB',(65.6,57.7)],.31)
    c.via(V,65.6,57.7)
    t(G,['TEMP:2',(22.825,28.3)],.24)
    c.via(G,22.825,28.3)
    for k,y in [('AND',53.8),('OR',62.9)]:
        cap='C'+k
        t(V,[k+':14',(13.9,y+.775),cap,(15.85,y)],.37)
        c.via(V,15.85,y)
        t(G,[cap+':2',(11.92,y)],.34)
        c.via(G,11.92,y)
        x0,y0=c.pin(k,7)
        t(G,[k+':7',(x0-1.4,y0)],.32)
        c.via(G,x0-1.4,y0)
    for n,tag,x,y in [(G,'PDH',1.92,55.6),(G,'PDL',20.08,59.6),
                      (G,'CDTH',5.85,59.4),(G,'CDTL',16.12,55.4),
                      (G,'PDA',5.98,64),(V,'PUB',1.92,67),(G,'PDE',5.98,70)]:
        t(n,[tag+':2',(x,y)],.3)
        c.via(n,x,y)
