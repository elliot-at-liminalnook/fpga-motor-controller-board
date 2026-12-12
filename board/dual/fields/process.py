"""Bound loss from proposed copper reductions on the *same* filled geometry.

For unchanged node currents, the original edge currents still satisfy KCL.
Evaluate those currents on the new resistances for an upper bound. Use
the original node potentials, scaled by the optimum single multiplier,
as a trial solution of the dual problem for a lower bound.
"""
import argparse
import csv
from pathlib import Path

import numpy as np
from dc import FOIL, WALL
from maps import Field


def bounds(loss,ratio):
    loss=np.asarray(loss)
    ratio=np.asarray(ratio)
    assert np.all(loss>=0) and np.all(ratio>0)
    return float(loss.sum()**2/np.sum(loss/ratio)),float(np.sum(loss*ratio))


def check():
    # Two parallel paths, 1 and 3 ohm carrying 4 A total.
    # Relieve one path and worsen the other to force redistribution.
    for a,b in [(2,.5),(1,1),(1.4,1.4),(.7,1.2)]:
        low,high=bounds([9.,3.],[a,b])
        p=16/(1/a+1/(3*b))
        assert low-1e-10<=p<=high+1e-10
        assert abs(p-low)<1e-10
        # Series instead, current 1 A.
        low,high=bounds([1.,3.],[a,b])
        assert abs(high-(a+3*b))<1e-10 and high>=low-1e-10
    print('PASS series and parallel extremes, unchanged and uniform scaling')


def study(folder,out):
    with out.open('w') as f:
        writer=None
        for path in sorted(folder.glob('*.npz')):
            field=Field(folder,path.stem)
            sheets=[field.deposit(i).sum() for i in range(4)]
            wall=field.barrel_losses().sum(axis=1) if len(field.xy) else []
            loss=np.r_[sheets,wall]
            assert abs(loss.sum()-float(field.row['W']))<1e-6
            diam=field.xy[:,2] if len(field.xy) else np.array([])
            for outer,inner,w in [(70,35,25),(70,35,18),(70,17.5,18),(35,35,18),(35,17.5,18)]:
                t=w/1000
                ratio=np.r_[1000*FOIL/[outer,inner,inner,outer],
                            (diam-WALL)*WALL/((diam-t)*t)]
                low,high=bounds(loss,ratio)
                assert low<=high+1e-9
                row=dict(sha256=field.rev,case=path.stem,amps=field.row['amps'],h_mm=field.h,
                         outer_um=outer,inner_um=inner,wall_um=w,nominal_W=loss.sum(),
                         lower_W=low,upper_W=high,lower_pct=100*(low/loss.sum()-1),
                         upper_pct=100*(high/loss.sum()-1))
                if writer is None:
                    writer=csv.DictWriter(f,fieldnames=row)
                    writer.writeheader()
                writer.writerow(row)
            print(path.stem,round(low,3),round(high,3),'W at 35/17.5/18')
        assert writer is not None


if __name__=='__main__':
    check()
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cache',type=Path)
    parser.add_argument('--out',type=Path)
    args=parser.parse_args()
    if args.cache:
        study(args.cache,args.out)
