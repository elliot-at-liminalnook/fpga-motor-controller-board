"""Route a power cell once. Reuse it six times with local net names and rotations."""
import argparse
import json
import pcbnew as k
import numpy as np
from design import OUT,G,V,A,P,BASE
from layout import Cell,Layout,TOP,MID,BOT,W_LEG,H_LEG,drc,place,track_assignments,check_track_assignments
import copper
from paths import engine,anchor,solve,replay,store,CACHE

END=74.95
FRONT={'ALLOW_A':3.25,'BLOCK_B':5.05,'AU_PWMH':7.35,'AU_PWML':16.85,'AU_TEMP':19.35,
       'DRIVER_EN':21.25,'A_DRV_OK':60.45,'A_READY':62.25,'A_PH_OK':66.25,'AU_BIAS_BAD':69.95}
BACK={'AU_SD':10.45,'AU_MCLK':13.15}
LOCAL=['AU_'+sig+side for sig in ['RAW','RC','HOLD','CMD','DIS'] for side in 'HL']


def renamed(c,name):
    if name.startswith('AU_'):
        return c.name+name[2:]
    if name.startswith('A_'):
        return c.name[0]+name[1:]
    return name


def clocks(c):
    # Two independent point-to-point lines over In4 ground. One transition
    # each at the digitizer. Bypass the switch-node copper on its west side.
    t=c.track
    t('.MCLK',['MOD:7',(32.115,7.35)],.17)
    c.via('.MCLK',32.115,7.35)
    t('.MCLK',[(32.115,7.35),(24.85,7.35),(13.15,19.05),(13.15,END)],.17,BOT)
    t('.SD',['SD:2',(37.025,4.35)],.17)
    c.via('.SD',37.025,4.35)
    # Short return between the two ground planes at each signal transition.
    c.via(G,33.015,7.35,.5,.22)
    c.via(G,37.925,4.35,.5,.22)
    t('.SD',[(37.025,4.35),(24.05,4.35),(10.45,17.95),(10.45,END)],.17,BOT)


def critical(c):
    copper.bridge(c)
    for s in 'HL':
        copper.driver(c,s)
    copper.bias(c)
    copper.receiver(c)
    copper.rails(c)
    clocks(c)


def candidate(c,partial=False):
    b=c.l
    neg=engine(b.pcb,'leg',layers=(TOP,BOT),
               blocks=[(23.8,8.4,62.55,52),(14.8,32,23.8,52),
                       (51,52,62.55,57.3),(24,52,46,72)],
               via_cost=10,track=.18,pitch=.1,slack=.026)
    neg.protect=set(FRONT)|set(LOCAL)
    # A via crossing the heat spreader or gate circuits is never a shortcut.
    todo={}
    for n in sorted([*LOCAL,*FRONT]):
        items=neg.islands(n)
        if n in FRONT:
            items.append(anchor(neg,FRONT[n],END))
        assert len(items)>=2,(n,items)
        todo[n]=items
    pieces=solve(neg,todo,partial=partial)
    store(OUT/'leg-candidate.json',pieces)


def apply(c):
    import outlet
    replay(c,outlet.connect(json.loads((CACHE/'leg.json').read_text())),lambda n:renamed(c,n))


def temporary_test_tabs(c):
    """Test terminals in the standalone fixture only. No residue on the board."""
    b=c.l
    for i,(n,x) in enumerate((FRONT|BACK).items(),1):
        ref=f'X{i}'
        y=78+2.6*(i%2)
        fp=b.land(ref,n,'TestPoint:TestPoint_Pad_D1.0mm',x,y,0)
        fp.SetBoardOnly(True)
        if n in BACK:
            fp.Flip(fp.GetPosition(),k.FLIP_DIRECTION_LEFT_RIGHT)
        name=renamed(c,n)
        fp.FindPadByNumber('1').SetNet(b.net(name))
        c.track(n,[(x,END),(x,y)],.17,BOT if n in BACK else TOP)


if __name__=='__main__':
    arg=argparse.ArgumentParser()
    arg.add_argument('--search',action='store_true')
    arg.add_argument('--partial',action='store_true')
    arg.add_argument('--fixed',action='store_true')
    args=arg.parse_args()
    b=Layout(W_LEG,H_LEG if args.search or args.fixed else H_LEG+6)
    cell=place(b,True)[0]
    copper.main_planes(b,True)
    critical(cell)
    if args.search:
        candidate(cell,args.partial)
    elif not args.fixed:
        apply(cell)
        temporary_test_tabs(cell)
    path=b.output(OUT/('leg' if not args.search else 'leg-search'))
    before=track_assignments(b.pcb)
    report=drc(path,refill=True,save=True,show=6)
    check_track_assignments(before,k.LoadBoard(str(path)))
    if not (args.fixed or args.search):
        assert not (report['violations'] or report['unconnected_items'])
