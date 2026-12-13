"""Read a frozen local snapshot of the control stage. Only write under out/."""
import argparse
import json
from pathlib import Path
from design import OUT,CAD,BASE
from layout import Layout,Cell,k,track_assignments,check_track_assignments,drc
from paths import replay
import backbone

SNAP=OUT/'control_base'


def prepare():
    from layout import populate
    b=Layout()
    populate(b,'controls')
    path=b.output(SNAP)
    result=drc(path,refill=True,save=True,show=0)
    check_track_assignments(track_assignments(b.pcb),k.LoadBoard(str(path)))
    assert {v['type'] for v in result['violations']}=={'via_dangling','track_dangling'}
    check_snapshot(result)


def check_snapshot(result):
    assert len(result['unconnected_items'])==409


def work():
    b=Layout()
    b.pcb=k.LoadBoard(str(SNAP/(BASE+'.kicad_pcb')))
    for fp in b.pcb.GetFootprints():
        ref=fp.GetReference()
        if ref in b.c.byref:
            b.placed[b.c.byref[ref].key]=fp
        else:
            b.mounts[ref]=fp
    assert b.placed.keys()==b.c.parts.keys()
    return b


def inspect(b,key):
    before=track_assignments(b.pcb)
    folder=OUT/key
    assert folder.resolve().parent==OUT.resolve()
    from project import save
    from lands import write
    folder.mkdir(exist_ok=True)
    write(b.c,folder)
    path=folder/(BASE+'.kicad_pcb')
    k.SaveBoard(str(path),b.pcb)
    save(folder)
    result=drc(path,refill=True,save=True,show=1)
    saved=k.LoadBoard(str(path))
    check_track_assignments(before,saved)
    from solder import check
    bad=check(saved)
    if bad:
        print('Solder proximity',len(bad),bad[:8])
    return result


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--key',default='centre')
    cli.add_argument('--prepare',action='store_true')
    cli.add_argument('--fresh',action='store_true')
    cli.add_argument('routes',type=Path,nargs='*')
    opts=cli.parse_args()
    if opts.prepare:
        prepare()
        raise SystemExit(0)
    if opts.fresh:
        from layout import populate
        b=Layout()
        populate(b,'controls')
    else:
        b=work()
    backbone.analog(b)
    backbone.corner(b)
    for file in opts.routes:
        replay(Cell(b,'CENTRE'),json.loads(file.read_text()))
    if opts.fresh:
        from solder import check
        target=OUT/opts.key
        assert target.resolve().parent==OUT.resolve()
        path=b.output(target,final=True)
        before=track_assignments(b.pcb)
        drc(path,refill=True,save=True,show=5)
        board=k.LoadBoard(str(path))
        check_track_assignments(before,board)
        bad=check(board)
        print('Solder proximity',len(bad),bad[:6])
    else:
        inspect(b,opts.key)
