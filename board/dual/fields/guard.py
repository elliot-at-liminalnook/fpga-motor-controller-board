"""Search for hot starts missed by a slow NTC on the two motor tiles."""
import argparse
import csv
import gzip
import json
import math
from pathlib import Path

import numpy as np

from spatial import Assembly, FETS, Grid, RJC, TA


def probe(board):
    masks = []
    for ref in ("TH1","TH2"):
        pads = [board.grid.weights(p) for k,p in board.pads.items() if k.split(".")[0]==ref]
        assert len(pads)==2
        masks.append(sum(pads))
    masks += [board.tabs[f] for f in FETS[:12]]
    rows = np.stack([m.ravel()/m.sum() for m in masks])
    return lambda t: rows @ t[:board.grid.n]


def lag(x, dt, tau):
    """First-order response to linear interpolation of the landing temperatures."""
    if tau==0:
        return x.copy()
    a = -math.expm1(-dt/tau)
    y = x.copy()
    for i in range(1,len(x)):
        y[i] = y[i-1]+a*(x[i-1]-y[i-1])+(1-a*tau/dt)*(x[i]-x[i-1])
    return y


def sweep(board, args):
    g = board.grid
    sample = probe(board)
    dt = args.step
    durations = args.durations
    assert durations and min(durations)>0 and min(args.cutoffs)>TA
    n = round(max(durations)/dt)
    assert abs(n*dt-max(durations))<1e-9
    params = dict(bus=args.bus, sink=args.off, sector=args.sector)
    p, _ = board.load(30,"stall",**params)
    hi, parts = board.load(60,"stall",**params)
    rise = np.array([RJC*parts.get(f,0) for f in FETS[:12]])

    def step(power, cycles):
        t = np.zeros(g.size)
        yield sample(t)
        for _ in range(cycles):
            t = g.solve(power,t,dt)
            yield sample(t)

    # Linear thermal network. The preheat continues underneath the
    # *difference* between the 60 and 30 A heat sources. Only the probe
    # responses need storage. Check against a direct hot solve at t=0.
    delta = np.array(list(step(hi-p,n)))
    pre = np.array(list(step(p,round(args.preheat/dt)+n)))
    direct = np.array(list(step(hi,n)))
    error = np.max(np.abs(pre[:n+1]+delta-direct))
    assert error<1e-4,error
    print("superposition residual",error,"K")
    for tau in (0,4,8):
        base = lag(pre[:,:2],dt,tau)
        boost = lag(delta[:,:2],dt,tau)
        assert np.all(np.diff(base,axis=0)>=-1e-6)
        for threshold in args.cutoffs:
            for offset in (0,-3):
                for duration in durations:
                    length = round(duration/dt)
                    assert length*dt==duration
                    # Assume both channels continue at full current through
                    # the interval in which the *last* sensor goes warm.
                    worst = None
                    for i in range(len(pre)-n):
                        sensor = TA+offset+base[i:i+length+1]+boost[:length+1]
                        if sensor[0].min()>=threshold:
                            break  # monotone preheat, no later start can qualify
                        crossings = np.flatnonzero(sensor.min(axis=1)>=threshold)
                        j = int(crossings[0]) if len(crossings) else length
                        temp = TA+pre[i:i+j+1,2:]+delta[:j+1,2:]+rise
                        ix,device = np.unravel_index(temp.argmax(),temp.shape)
                        if worst is None or temp.max()>worst["peak_C"]:
                            worst = dict(sha256=board.digest,h_mm=g.h,dt_s=dt,sector=args.sector,
                                         interface=args.interface,sink_K_W=args.sink,bus_V=args.bus,
                                         off_A=args.off,tau_s=tau,offset_C=offset,cutoff_C=threshold,limit_s=duration,
                                         preheat_s=i*dt,exposure_s=j*dt,at_s=ix*dt,
                                         sensor_start_C=sensor[0].min(),sensor_end_C=sensor[j].min(),
                                         hot=FETS[device],peak_C=temp.max(),residual_K=error,
                                         search_ends_hot=TA+offset+base[-n-1].min()>=threshold)
                    yield worst


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("geometry",type=Path)
    parser.add_argument("fields",type=Path)
    parser.add_argument("out",type=Path)
    parser.add_argument("--bus",type=float,default=50.4)
    parser.add_argument("--off",type=float,default=.1)
    parser.add_argument("--pitch",type=float,default=1.)
    parser.add_argument("--step",type=float,default=.25)
    parser.add_argument("--durations",type=float,nargs="+",default=[.5,1.,1.5,2.])
    parser.add_argument("--preheat",type=float,default=80.)
    parser.add_argument("--interface",type=float,default=.5/3)
    parser.add_argument("--sink",type=float,default=.1)
    parser.add_argument("--cutoffs",type=float,nargs="+",default=[48.,50.,53.,57.],
                        help="ceiling rounded up in sensor degrees C, old and candidate thresholds")
    parser.add_argument("--sector",type=int,default=3)
    parser.add_argument('--relieved',type=Path,metavar='MANUFACTURING')
    args=parser.parse_args()
    np.random.seed(101)
    with gzip.open(args.geometry) as f:
        geometry=json.load(f)
        board=Assembly(Grid(args.pitch),geometry,args.fields,round(10*args.pitch))
    if args.relieved:
        from contact import patch_map
        audit=json.loads((args.relieved/'audit.json').read_text())
        assert audit['source_sha256']['dual.kicad_pcb']==board.digest
        board.patches=patch_map(board.grid,geometry['nets'],args.relieved)
    board.setup(args.sink,args.interface)
    with args.out.open("w") as f:
        writer=None
        for row in sweep(board,args):
            if args.relieved:
                row.update(contact='relieved',contact_mm2=board.patches.sum())
            if writer is None:
                writer=csv.DictWriter(f,fieldnames=row)
                writer.writeheader()
            writer.writerow(row)
            print("cutoff {cutoff_C} tau {tau_s} bias {offset_C} {limit_s}s preheat {preheat_s}s "
                  "{hot} {peak_C:.2f} C in {exposure_s}s".format(**row))
