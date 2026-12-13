"""Trial board with extra parallel link paths. Scratch directories only."""
import argparse
import numpy as np
from metal import Cache,OUT,FOLDER,collect,consolidate,digest,table
from loads import links,loads
from sheets import Network
from layout import (Layout,rect,BOT,MID,populate,drc,k,track_assignments,
                    check_track_assignments)
from design import P
import solder


def shape(b,mode):
    if mode=='wide':
        b.zone(P,MID,rect(25,1,53,241),2,.65,.6)
        b.zone(P,BOT,[(.6,.6),(293.4,.6),(293.4,69.5),(53.5,69.5),(53.5,172.5),
                      (293.4,172.5),(293.4,241.4),(.6,241.4),(.6,172.5),(24.5,172.5),
                      (24.5,69.5),(.6,69.5)],2,.65,.6)
        return
    import link_paths
    if mode=='full':
        link_paths.reinforce(b)
        return
    assert mode in ('trim','share','wrap')
    link_paths.plane(b)
    if mode!='trim':
        link_paths.transfer(b)
    if mode=='wrap':
        link_paths.brake(b)


def build(mode):
    b=Layout()
    populate(b,'routed',parallel_link=False)
    shape(b,mode)
    folder=OUT/('link-'+mode)
    path=b.output(folder)
    before=track_assignments(b.pcb)
    report=drc(path,refill=True,save=True,show=5)
    pcb=k.LoadBoard(str(path))
    check_track_assignments(before,pcb)
    issues=solder.check(pcb)
    assert not issues,issues[:6]
    assert not report['violations'] and not report['unconnected_items']
    return path


def current(m,h):
    mat=Network(m,links(P),h).compile()
    print('Area mm2',np.round([g.area for g in m.layers],2),len(m.barrels))
    results={}
    for tag,load in loads(P).items():
        res=mat.solve(load)
        report=res.summary()
        use=res.n.diam<1.
        idx=np.argmax(np.max(abs(res.barrel[use,:]),axis=1))
        results[tag]=[res.watts,abs(res.barrel[use,:]).max(),*res.n.xy[use][idx],
                      res.barrel_w.sum(),*report['sheet_W']]
    return results


def trial(mode,h):
    path=build(mode)
    base=Cache()
    board=k.LoadBoard(str(path))
    nets,_=collect(board,only={P})
    m=consolidate(nets[P])
    a=current(base.read(P),h)
    b=current(m,h)
    rows=[]
    for tag in a:
        print(tag,'loss W, max via and position',np.round(a[tag][:4],4),np.round(b[tag][:4],4))
        rows.append([mode,digest(path),h,tag,*b[tag]])
        rows.append(['baseline',base.header['sha256'],h,tag,*a[tag]])
    table(FOLDER/f'link-{mode}.csv',
          'Option Board Spacing Case Loss_W PeakVia_A X Y Barrel_W F_W In1_W In2_W In3_W In4_W B_W',rows)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('mode')
    p.add_argument('--h',type=float,default=.14)
    a=p.parse_args()
    trial(a.mode,a.h)
