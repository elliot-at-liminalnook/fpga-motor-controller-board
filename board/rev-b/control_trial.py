"""Exercise low-voltage routing independently of power cell replication."""
import argparse
from layout import Layout,k,track_assignments,check_track_assignments,drc,rect,G1,G4,P2,MID,MOUNTS
from design import OUT,G,F,V
import place_control
import logic_copper
from solder import check


def trial(stage):
    b=Layout(226,175)
    b.holes([p for p in MOUNTS if 65<p[0]<212 and 80<p[1]<170])
    place_control.position(b)
    b.zone(G,[G1,G4],rect(58,70,226,174))
    b.zone(V,P2,rect(55,72.5,226,169.5))
    if stage>=5:
        b.zone('SAFE12',MID,rect(59.45,89.6,86.1,136.5))
    if stage>=6:
        b.zone(F,MID,rect(165,78,226,164))
        import sockets
        sockets.apply(b)
    logic_copper.controls(b,stage)
    return b


def inspect(b):
    before=track_assignments(b.pcb)
    path=b.output(OUT/'controls')
    result=drc(path,refill=True,save=True,show=2)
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

