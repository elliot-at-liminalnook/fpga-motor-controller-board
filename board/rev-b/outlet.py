"""Selectable motor-lead patterns. All six legs use the same selected geometry."""
from layout import TOP,BOT,MID

PATTERN='fan'
ORIGINS={'first':(23.3,21.8),'middle':(26.45,24.95),'short':(26.55,25.00),'spread':(26.50,24.95),
         'fan':(26.45,24.95)}


def post(c):
    c.part('MOTOR',*ORIGINS[PATTERN])
    c.part('TEMP',*((22,29.5) if PATTERN=='first' else (21.25,30.05)))


def reference(c):
    p=(22.825,28.3) if PATTERN=='first' else (22.,28.85)
    path=[] if PATTERN=='first' else [(22.075,28.925)]
    c.track('GND',['TEMP:2',*path,p],.24)
    c.via('GND',*p)


def connect(pieces):
    if PATTERN!='first':
        edge=['AU_TEMP',TOP,.18,16.95,29.85,20.85,29.85]
        assert pieces.count(edge)==1
        pieces[pieces.index(edge)]=edge[:5]+[20.425,29.85]
    return pieces


def copper(c):
    def row(x,y,dx,dy,count):
        for i in range(count):
            c.via('.MOTOR',x+i*dx,y+i*dy,.6,.3)
    if PATTERN=='first':
        c.zone('.MOTOR',TOP,[(18.5,17.4),(27.2,17.4),(29.6,20.75),(32.8,22.45),
                             (35.04,22.45),(35.04,26.75),(19.8,26.75),(18.5,25.45)],5,.35)
        c.zone('.MOTOR',[MID,BOT],[(18.6,17.55),(29.3,17.55),(33,20.9),(35.25,21.9),
                                   (35.25,26.35),(34,27.55),(18.6,27.55)],4,.38)
        row(32.35,23.05,0,1.05,4)
        row(31.25,23.05,0,1.05,4)
        row(30.15,22,0,1.05,5)
        row(29.05,21,0,1.05,6)
        return
    # Leave the split sensing contacts free. Current approaches the
    # resistor from the side and the lower edge of the outgoing pad.
    c.zone('.MOTOR',TOP,[(22.9,20.45),(29.25,20.45),(32.35,22.55),(35.03,22.55),
                         (35.03,27.15),(33.88,28.3),(23.65,28.3),(22.9,27.55)],5,.35)
    c.zone('.MOTOR',[MID,BOT],[(22.85,20.35),(30.8,20.35),(33.2,21.95),(35.25,21.95),
                               (35.25,26.35),(33.6,28.),(22.85,28.)],4,.38)
    if PATTERN=='middle':
        row(31.25,22.95,0,1.0,5)
        row(32.35,23.,0,1.0,5)
        row(33.45,26.92,1.,0,2)
    elif PATTERN=='short':
        row(32.35,23.15,0,.92,5)
        row(33.35,26.85,1.,0,2)
    elif PATTERN=='spread':
        row(31.82,22.9,0,.81,7)
        row(32.65,23.1,0,.95,5)
        row(33.55,26.82,.85,0,2)
        row(30.85,22.15,0,.94,6)
    elif PATTERN=='fan':
        row(32.52,23.02,0,.94,5)
        row(31.61,22.78,0,1.,6)
        row(30.70,22.20,0,1.12,6)
        row(33.45,26.75,.93,0,2)
    else:
        raise ValueError(PATTERN)
