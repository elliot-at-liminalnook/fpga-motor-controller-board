"""Build isolated single-leg boards to compare motor-wire geometry with identical routing."""
import argparse
import numpy as np
import shapely as s
import metal
from metal import FOLDER,OUT,table
from sheets import Network
from windows import location
from loads import links,loads
from layout import (Layout,W_LEG,H_LEG,place,track_assignments,check_track_assignments,drc,k)
import outlet,copper,leg_routes,solder


def card(option,strict=False,net='AU_MOTOR'):
    import shunt_entry
    b=Layout(W_LEG,H_LEG+6)
    outlet.PATTERN=option
    c=place(b,True)[0]
    copper.main_planes(b,True)
    leg_routes.critical(c)
    leg_routes.apply(c)
    leg_routes.temporary_test_tabs(c)
    path=b.output(OUT/('wire-'+option+'-'+shunt_entry.SHAPE))
    before=track_assignments(b.pcb)
    report=drc(path,refill=True,save=True,show=6)
    raw=k.LoadBoard(str(path))
    check_track_assignments(before,raw)
    wrong=solder.check(raw)
    if wrong:
        print('Via to land problem',wrong[:6])
    if wrong or report['violations'] or report['unconnected_items']:
        assert not strict,option
        return None
    nets,_=metal.collect(raw,only={net})
    m=metal.consolidate(nets[net])
    if net!='AU_MOTOR':
        return m,metal.digest(path)
    post,=links('AU_MOTOR')['lead']
    land=m.pads[post]
    dist=min(land.distance(s.Point(x,y))-d*.5-.025 for x,y,d,p,_ in m.barrels if not p)
    print('Via to wire mask mm',round(dist,4))
    if dist<.15:
        assert not strict,option
        return None
    return m,metal.digest(path)


def solve(m,h,rear):
    net=m.net
    terminals=links(net)
    if rear:
        i,=np.flatnonzero([bool(b[3]) for b in m.barrels])
        terminals['lead']=[f'@{i}/5']
    sol=Network(m,terminals,h).compile().solve(loads(net)['wire'])
    sol.summary()
    via=np.max(abs(sol.barrel[sol.n.diam<1,:]))
    best=location(sol)
    return [len(m.barrels)-1,sol.drop,sol.watts,via,*best[:5]]


def experiment(options,hs,strict):
    rows=[]
    for option in options:
        print('Wiring',option,flush=True)
        result=card(option,strict)
        if result is None:
            continue
        m,rev=result
        for h in hs:
            for rear in (False,True):
                data=solve(m,h,rear)
                side='B' if rear else 'F'
                print(option,h,side,'holes',data[0],'mV W A',np.round(data[1:4],3),
                      'spot mW',round(data[-2],3),flush=True)
                rows.append([option,h,side,*data,rev])
    if strict and {'first','fan'}<=set(options):
        for h in hs:
            for side in 'FB':
                base,fan=([a for a in rows if a[:3]==[typ,h,side]][0] for typ in ['first','fan'])
                # Same via count. Save at least 30% total and local loss
                # and reduce the highest via current by at least 25%.
                assert base[3]==fan[3]==19
                assert fan[5]<.70*base[5] and fan[10]<.70*base[10] and fan[6]<.75*base[6]
    table(FOLDER/'exit-trial.csv','Pattern Spacing_mm Contact Vias mV W WorstVia_A Layer X_mm Y_mm Spot_mW Effective_Amm2 FixtureSHA256',rows)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('choices',nargs='*',default=list(outlet.ORIGINS))
    p.add_argument('--h',nargs='+',type=float,default=[.14])
    p.add_argument('--strict',action='store_true')
    a=p.parse_args()
    experiment(a.choices,a.h,a.strict)
