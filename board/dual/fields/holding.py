"""Steady TH1/TH2 sensitivity to independent locked positions. No operating rating."""
import argparse
import csv
import gzip
import json
from pathlib import Path

import numpy as np
from scipy.optimize import brentq
from spatial import Assembly,Grid,TA
from contact import patch_map


def responses(board):
    # A symmetric K lets us solve the reverse problem once per sensor.
    # Project watts anywhere onto pad-average temperature in two dot products.
    g=board.grid
    masks=[]
    for ref in ('TH1','TH2'):
        pads=[g.weights(p) for k,p in board.pads.items() if k.split('.')[0]==ref]
        assert len(pads)==2
        load=g.empty()
        load[0]=sum(pads)
        masks.append(load.ravel()/load.sum())
    probes=np.array(masks)
    return probes,np.array([g.solve(v) for v in probes])


def estimate(board,pars,inverse):
    def heat(a,n,s):
        p,_=board.load(a,'stall',active=n,sector=s,**pars)
        return p.ravel()
    samples=[]
    for a in (0.,10.,20.,30.):
        first=np.array([inverse@heat(a,1,s) for s in range(6)])
        both=np.array([inverse@heat(a,2,s) for s in range(6)])
        # Subtraction removes shared background and the first motor.
        samples.append(TA+first[:,None,:]+(both-first)[None,:,:])
    # Stall losses are at most cubic in amplitude. Use 10 A units.
    values=np.array(samples)
    coeff=np.linalg.solve(np.vander(np.arange(4.),increasing=True),values.reshape(4,-1))
    def predict(a):
        return (np.array([(a/10)**k for k in range(4)])@coeff).reshape(6,6,2)
    scan=np.array([predict(a) for a in range(31)])
    assert np.diff(scan,axis=0).min()>=-1e-6
    return heat,predict


def analyze(board,interface,sink,emit):
    g=board.grid
    board.setup(sink,interface)
    probes,inverse=responses(board)
    for bus,off in [(50.4,.1),(60.3,.08)]:
        heat,predict=estimate(board,dict(bus=bus,sink=off),inverse)
        # Withhold 25 A, combine two positions before the forward solve.
        test=heat(25,1,3)+heat(25,2,1)-heat(25,1,1)
        assert test.min()>-1.e-12
        direct=TA+probes@g.solve(test)
        error=np.max(abs(direct-predict(25)[3,1]))
        assert error<1.e-5,error
        temps=predict(30)
        for goal in (81.,78.,75.):
            limits=[]
            for i,j in np.ndindex(6,6):
                def excess(a):
                    return predict(a)[i,j].max()-goal
                cap=30. if excess(30)<=0 else 0. if excess(0)>=0 else brentq(excess,0,30)
                limits.append(cap)
                emit(dict(sha256=board.digest,pitch_mm=g.h,ambient_C=TA,interface=interface,
                          sink_K_W=sink,bus_V=bus,off_A=off,sector1=i,sector2=j,
                          TH1_at30_C=temps[i,j,0],TH2_at30_C=temps[i,j,1],
                          target_C=goal,amps_to_target=cap,capped_at_30=cap==30,
                          validation_error_C=error))
            print(f'{g.h} mm {sink} K/W interface {interface:g} bus {bus} V '
                  f'target {goal:g} C peak30 {temps.max():.2f} C '
                  f'limit {min(limits):.2f} to {max(limits):.2f} A '
                  f'hit at or below 30 A {sum(x<30 for x in limits)}/36, error {error:.3g}',flush=True)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('geometry',type=Path)
    p.add_argument('fields',type=Path)
    p.add_argument('cam',type=Path)
    p.add_argument('out',type=Path)
    p.add_argument('--pitch',type=float,choices=[.5,1.,2.],default=1.)
    p.add_argument('--sink',type=float,nargs='+',default=[.1,.25])
    args=p.parse_args()
    np.random.seed(101)
    geometry=json.load(gzip.open(args.geometry))
    board=Assembly(Grid(args.pitch),geometry,args.fields,round(10*args.pitch))
    assert json.loads((args.cam/'audit.json').read_text())['source_sha256']['dual.kicad_pcb']==board.digest
    board.patches=patch_map(board.grid,geometry['nets'],args.cam)
    with args.out.open('w') as f:
        writer=None
        def emit(row):
            nonlocal writer
            if writer is None:
                writer=csv.DictWriter(f,fieldnames=list(row))
                writer.writeheader()
            writer.writerow(row)
        for interface in (.5/3,.0968):
            for sink in args.sink:
                analyze(board,interface,sink,emit)
                f.flush()


if __name__=='__main__':
    main()
