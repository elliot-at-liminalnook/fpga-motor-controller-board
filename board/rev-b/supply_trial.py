"""Open independently testable subsections of the power bay in KiCad."""
import argparse
from layout import Layout,drc,k,track_assignments,check_track_assignments,MOUNTS
from design import OUT
import place_supply as placement
import power_copper as pcb
import copper


def trial(stage):
    b=Layout()
    placement.position(b)
    b.holes([p for p in MOUNTS if p[0]<=77])
    copper.main_planes(b,False)
    pcb.apply(b,stage)
    if stage==5:
        # Stop at a temporary face-down test pad on the real breakout.
        b.via('BR_ZERO',56.10,106.30,.50,.22)
        b.track('BR_ZERO',[(56.10,106.30),(56.85,107.05),(56.85,108.15)],.17,'B.Cu')
        for i,(net,x,y) in enumerate([('D1_PRESENT',58.05,80.05),('D2_PRESENT',63.05,163.05),
                                      ('PG12',60.05,86.05),('BR_ZERO',56.85,108.15)]):
            fp=b.land(f'X{i+1}',net,'TestPoint:TestPoint_Pad_D1.0mm',x,y,0)
            fp.SetBoardOnly(True)
            if net!='PG12':
                fp.Flip(fp.GetPosition(),k.FLIP_DIRECTION_LEFT_RIGHT)
            fp.FindPadByNumber('1').SetNet(b.net(net))
    return b


def inspect(b,stage):
    before=track_assignments(b.pcb)
    path=b.output(OUT/'supply')
    result=drc(path,refill=True,save=True,show=2)
    saved=k.LoadBoard(str(path))
    check_track_assignments(before,saved)
    if stage==5:
        from solder import check
        assert not result['violations'] and not result['unconnected_items']
        assert not check(saved)


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('stage',type=int)
    opts=cli.parse_args()
    inspect(trial(opts.stage),opts.stage)
