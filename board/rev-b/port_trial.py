"""Signal-group DRC trial with actual footprint locations and the board outline."""
import argparse
from layout import Layout,Cell,k,track_assignments,check_track_assignments,drc,rect,G1,G4,P2,MID,MOUNTS
from design import OUT,G,F,V
import place_ports,place_control


def trial(stage):
    b=Layout()
    b.holes([p for p in MOUNTS if p[0]>150])
    place_ports.position(b)
    place_control.module(Cell(b,'SOM',place_control.X,place_control.Y))
    place_control.interface(Cell(b,'IO'))
    place_control.clock(Cell(b,'CLK'))
    place_control.jtag(Cell(b,'JTAG'))
    from copper import with_cable_gap,PLANE_WEB
    b.zone(G,[G1,G4],with_cable_gap(0,0,b.w,b.h),minimum=PLANE_WEB)
    b.zone(V,P2,with_cable_gap(55,72.5,b.w,b.h-72.5),minimum=PLANE_WEB)
    b.zone(F,MID,rect(165,78,268,164),clearance=.22,minimum=PLANE_WEB)
    if stage:
        import sockets
        sockets.apply(b)
    if stage>1:
        import ethernet
        ethernet.apply(b,stage-1)
    if stage>5:
        import cable
        cable.apply(b)
    if stage>6:
        import encoders
        encoders.apply(b,stage-6)
    if stage>=12:
        import logic_copper as ctrl
        ctrl.jtag(Cell(b,'JTAG'))
        if stage>=13:
            ctrl.clock(Cell(b,'CLK'))
    return b


def inspect(b):
    from solder import check
    before=track_assignments(b.pcb)
    path=b.output(OUT/'ports')
    result=drc(path,refill=True,save=True,show=3)
    saved=k.LoadBoard(str(path))
    check_track_assignments(before,saved)
    bad=check(saved)
    if bad:
        print('Holes at paste areas',len(bad),bad[:6])
    return result


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('stage',type=int)
    opts=cli.parse_args()
    inspect(trial(opts.stage))
