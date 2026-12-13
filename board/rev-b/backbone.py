"""Keep the two buffered battery measurement inputs out of the switching zones."""
from layout import Cell,TOP,MID,BOT
from power_copper import exit_pin


def analog(b):
    c=Cell(b,'SENS')
    t=c.track
    # The third member is a slow reference channel. Route among the
    # two branch signals, on the same internal layer next to In4 ground.
    # Overpass the vertical supply strip on B.Cu. A continuous In3 trace
    # here splits both the driver and the independent monitor supply.
    c.via('BR_ZERO',56.10,106.30,.50,.22)
    t('BR_ZERO',[(56.10,106.30),(56.85,107.05),(56.85,109.04),(55.65,110.24),
                 (55.65,113.01),(61.23,118.59),(61.98,118.59),(62.8,119.41)],.17,BOT)
    path=[(62.8,119.41),(73.5,119.41),(73.90,119.81),
          (77.2,119.81),(77.95,119.06),(87.3,119.06),(87.715,119.475),
          (92.,119.475),(92.765,118.71),(97.,118.71),(97.9,119.61),
          (106.,119.61),(106.29,119.90),(167.65,119.90),(168.72,118.83),
          (175.22,118.83),(176.29,119.90),(200.5,119.90),(201.1,119.30),
          (205.85,119.30),(213.70,111.45)]
    for x,y in path[0],path[-1]:
        c.via('BR_ZERO',x,y,.50,.22)
    t('BR_ZERO',path,.17,MID)
    t('BR_V',[(46,117.3),(51.60,117.3),(55.90,121.60),(59.20,121.60),
              (60.46,120.34),(60.46,119.28)],.21)
    c.via('BR_V',60.46,119.28,.50,.22)
    t('BR_I',[(56.275,117.7),(56.275,118.325),(55.90,118.7)],.21)
    c.via('BR_I',55.90,118.7,.50,.22)
    t('BR_I',[(55.9,118.7),(58.01,118.7),(60.12,120.81),(61.62,120.81)],.21,BOT)
    c.via('BR_I',61.62,120.81,.5,.22)
    exit_pin(c,'AMP:5',215.10,108.95,.2,.5,.22)
    exit_pin(c,'AMP:10',215.10,111.76,.2,.5,.22)
    t('BR_V',[(60.46,119.28),(61.47,118.27),(101.45,118.27),(102.70,117.02),
              (109.40,117.02),(110.82,118.44),(205.61,118.44),(215.10,108.95)],.21,MID)
    t('BR_I',[(61.62,120.81),(62.25,120.18),(86.8,120.18),(87.61,120.99),
              (103.4,120.99),(104.09,120.30),(206.56,120.30),(215.10,111.76)],.21,MID)



# The cable isolation slot stops above the B phase row. Extend four of
# the original BU launches west, over their own ground. Units are mm.
CORNER={
    'BW_PWMH':(TOP,[(128.65,167.05),(128.65,164.85)]),
    'ALLOW_A':(TOP,[(284.75,167.05),(275.05,167.05),(274.05,166.05)]),
    'BLOCK_B':(TOP,[(282.95,168.35),(282.25,167.65),(274.55,167.65),(272.95,166.05)]),
    'BU_PWMH':(TOP,[(280.65,168.95),(279.95,168.25),(274.05,168.25),(271.85,166.05)]),
    'BU_SD':(BOT,[(277.55,167.05),(276.15,167.05),(274.65,165.55)])}


def corner(b):
    from layout import xy,pt,k
    for n,(layer,path) in CORNER.items():
        x0,y0=path[0]
        ends=[t for t in b.pcb.GetTracks() if t.GetNetname()==n and
              not isinstance(t,k.PCB_VIA) and xy(t.GetStart())==(x0,167.05)]
        if n=='BU_SD':
            # This connection was originally drawn from the digitizer.
            ends=[t for t in b.pcb.GetTracks() if t.GetNetname()==n and
                  not isinstance(t,k.PCB_VIA) and xy(t.GetEnd())==(x0,167.05)]
        assert len(ends)==1,(n,len(ends))
        if y0>167.05:
            x1,y1=xy(ends[0].GetEnd())
            assert x0==x1 and y0<y1
            ends[0].SetStart(pt(x0,y0))
        b.track(n,path,.17,layer)


def join(b):
    import json
    from paths import CACHE,replay
    analog(b)
    corner(b)
    pieces=json.loads((CACHE/'centre.json').read_text())
    assert len({item[0] for item in pieces})==199
    pads=json.loads((CACHE/'returns.json').read_text())
    assert all(item[:2]==['GND','via'] for item in pads)
    replay(Cell(b,'CENTRE'),pieces+pads)

# Leave the front-side permission lanes a route around the lower right
# section. The receiver line still stays over its own ground reference.
BU_LANE=[(231.15,163.45),(272.55,163.45)]


def reserve(copper):
    old=[['BU_SD',TOP,.16,233.15,165.45,221.15,153.45],
         ['BU_SD',TOP,.16,274.55,165.45,233.15,165.45]]
    pieces=list(copper)
    for item in old:
        pieces.remove(item)
    path=[(221.15,153.45),*BU_LANE,(274.55,165.45)]
    pieces.extend(['BU_SD',TOP,.16,*a,*b] for a,b in zip(path,path[1:]))
    return pieces
