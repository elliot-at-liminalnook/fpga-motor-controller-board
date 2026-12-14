"""Primer socket escape wiring. X,Y is the midpoint between the two receptacles."""
from layout import k,Cell,TOP,MID,BOT,rect,mm,xy
from design import F,G,V
from module import supply,sense
from place_control import X,Y
from power_copper import exit_pin


def clear_module(b):
    # From 52300 dimensions, centred on the actual pad arrays. Keep one
    # continuous unobstructed rectangle between the socket courtyards.
    # Additional independent courtyard check covers the four fastening gaps.
    area=k.ZONE(b.pcb)
    area.SetIsRuleArea(True)
    area.SetZoneName('Primer underbody')
    area.SetDoNotAllowZoneFills(False)
    area.SetDoNotAllowTracks(False)
    area.SetDoNotAllowVias(False)
    area.SetDoNotAllowPads(False)
    area.SetDoNotAllowFootprints(True)
    area.SetLayer(k.F_Cu)
    outline=area.Outline()
    outline.NewOutline()
    for x,y in rect(X-11.43,Y-4.74,X+11.43,Y+4.74):
        outline.Append(mm(x),mm(y))
    b.pcb.Add(area)


def obstructions(b):
    return sorted(key for key,(left,top,right,bottom) in b.courts.items()
                  if key not in ('SOM.J1','SOM.J2') and key not in b.mounts
                  and left<X+11.43 and top<Y+8.89 and right>X-11.43 and bottom>Y-8.89)


def north(c):
    """Top socket J2 uses a split fan for the inner row. Keep a lane between vias."""
    t=c.track
    # Outer ground fingers. The four adjacent test clock and data lines
    # leave the north side, without crossing the local supply bends.
    for n,x in [(1,-5.8),(19,-2.3),(29,-.2),(35,1.0),(41,2.04),(47,3.65),(53,4.6),(59,5.65)]:
        exit_pin(c,'J2:'+str(n),x,-9.46,.18,.5,.22,[(c.pin('J2',n)[0],-9.1)])
    t(V,['J2:2','J2:4'],.19)
    t(V,['J2:2',(-6.07,-5.445),(-6.78,-6.155),(-6.78,-10.155),'B23'],.22)
    c.via(V,-6.78,-6.155,.55,.25)
    exit_pin(c,'B23',-7.125,-11.6,.38)
    exit_pin(c,'B23:2',-5.575,-11.6,.38)
    for i in range(16):
        n=6+2*i
        p='J2:'+str(n)
        x,y=c.pin('J2',n)
        direction=-1 if i%2==0 else 1
        # Leave a continuous In4 copper web for AV_SD through this row.
        xx=round(x+.3*(i//2-3.5)-(.20 if n==10 else 0.),3)
        # Hirose DF40 guideline §1.2.1. Keep other signals off the
        # 0.20 x 0.44 mm strip inward of each land. Delay the six
        # affected diagonals until clear of the adjacent contact.
        inset={6:.675,10:.67,14:.65,26:.66,30:.67,34:.675}
        yy=round(y+direction*inset.get(n,.59),3)
        steps=[(x,yy),(xx,yy+direction*abs(xx-x))]
        exit_pin(c,p,xx,-7.17 if direction<0 else -3.71,.16,.5,.22,steps)
    # J2:46,48,50 are the module output. Avoid tying them to the board
    # I/O supply. One path to the bypass, the other to the pull-ups.
    t(supply,['J2:46','J2:48','J2:50'],.19)
    exit_pin(c,'J2:46',3,-6.58,.19)
    exit_pin(c,'B3',2.85,-9.46,.34)
    t(supply,[(3,-6.58),(3,-9.31),(2.85,-9.46)],.38,BOT)
    t(G,['B3:2',(1,-9.46)],.37)
    t(F,['J2:52','J2:54','J2:56','J2:58','J2:60'],.2)
    for i in range(52,61,2):
        x,y=c.pin('J2',i)
        t(F,[(x,y),(x,-6.13)],.2)
    # Trim the round end clear of the inner extension at pin 50.
    t(F,[(4.28,-6.13),(5.8,-6.13)],.6)
    for x in (4.5,5.5):
        t(F,[(x,-6.13),(x,-6.8)],.45)
        c.via(F,x,-6.8)
    t(F,[(5.8,-6.13),(6.65,-6.98),(6.65,-10.175),'B5'],.38)
    t(F,['B5',(6.325,-11.38),(7.45,-12.505),'B5B'],.56)
    t(G,['B5:2',(4.6,-9.46)],.42)
    t(G,['B5:2',(4.775,-11.66),(5.55,-12.435),'B5B:2'],.44)
    for n,x in [(F,8.65),(G,4.35)]:
        t(n,[('B5B' if n==F else 'B5B:2'),(x,-13.3)],.55)
        c.via(n,x,-13.3)


def south(c):
    t=c.track
    for s,i in [(-1,1),(1,59)]:
        t(G,['J1:'+str(i),(s*6.42,6.065),(s*6.42,7.905),'J1:'+str(i+1)],.19)
        c.via(G,s*6.42,6.985,.55,.25)
    for n,x,y in [(15,-3,4.38),(27,-.6,6.48),(28,-.6,9.55),
                  (45,3,6.52),(50,3.8,7.43)]:
        exit_pin(c,'J1:'+str(n),x,y,.18,.5,.22)
    t(V,['J1:24','J1:26'],.2)
    exit_pin(c,'J1:24',-1.4,9.56,.19)
    t(V,['J1:29','J1:31'],.2)
    exit_pin(c,'J1:29',-.2,4.395,.19)
    for tag in ['B01','B67','BB']:
        for j in (1,2):
            x,y=c.pin(tag,j)
            if tag=='B67' and j==1:
                t(V,['B67',(-5.825,y),'B01'],.43)
                c.via(V,-5.825,y,.55,.25)
            elif tag!='B01' or j!=1:
                exit_pin(c,tag+':'+str(j),x+(-1.15 if j==1 else 1.15)*
                         (1 if tag=='B01' else -1),y,.42,.55,.25)
    # A checkerboard of through vias joins the two lead rows to the
    # signal layers. The RMII group and the interlock bus stay on top.
    for n,x,y in [
            (3,-5.82,3.98),(7,-4.76,3.98),(11,-3.7,3.98),
            (17,-2.39,4.02),(21,-1.64,4.02),(25,-.89,4.02),
            (55,5.24,4.52),(32,.1,9.6),(36,.87,9.6),(58,5.78,9.72),
            (4,-5.96,10.05),(8,-4.98,10.05),(12,-4.0,10.05),
            (16,-3.02,10.05),(20,-2.04,10.05)]:
        xx,yy=c.pin('J1',n)
        dy=1 if y>yy else -1
        bend=yy+dy*.54
        exit_pin(c,'J1:'+str(n),x,y,.16,.5,.22,[(xx,bend),(x,bend+dy*abs(x-xx))])
    for y,ns in [(6.5,(5,9,13,19,23,53,57)),(7.5,(6,10,14,18,22,30,34,56))]:
        for n in ns:
            exit_pin(c,'J1:'+str(n),c.pin('J1',n)[0],y,.16,.5,.22)
    # Interlock indications have a dedicated, ordered bank of series
    # resistors immediately to the south of J1.
    for j,(n,key) in enumerate(zip([38,40,42,44,46,48,52,54],sense,strict=True)):
        x,y=c.pin('J1',n)
        xd=-2+1.65*j
        y0=[10.6,10.8,11.,11.,10.8,10.6,10.37,10.17][j]
        net='READ_'+key
        t(net,['J1:'+str(n),(x,y0),(xd,y0+abs(xd-x)),(xd,15.425)],.16)
        assert xy(c.l.pad('IO.'+key,2).GetPosition())==c.coord(xd,15.425)


def apply(b):
    clear_module(b)
    assert not obstructions(b),obstructions(b)
    c=Cell(b,'SOM',X,Y)
    north(c)
    south(c)
