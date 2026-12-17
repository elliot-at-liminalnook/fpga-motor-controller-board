"""One bench for the ten predeclared tasks. Run under team/q."""
from __future__ import annotations
import csv, hashlib, argparse, json, time
from multiprocessing import get_context
from pathlib import Path
import numpy as np
from . import jobs as J, lab, EVIDENCE, GF
from .team.final2 import candidates as C
from .team.embed2 import bench as B
from .learn import check
from .. import finger

# Fixed before seeing any integrated runs. Use development devices to debug.
SEED=1+int(hashlib.sha256(b"joint-ten-67ffd57").hexdigest(),16)%(2**30-2)
G=dict(rx_impl=1.,rx_dec=4.,rx_grid=12.,rx_guard=3.,rx_gerr=.02,rx_gtime=.005,
       dg_on=1.,dg_hold=.30,dg_ramp=1.)
N=128
ROOT=EVIDENCE/"joint"


def build():
    lab.native()
    C.B.build("sim")
    B.build("sim")


def unit(i,seed=SEED):
    a=J.sample(seed,i)
    # Preserve the station calibration order, fixture and sensor assumptions.
    p,_,info=C.calibrated(a,"bench",want_info=True)
    return (B.wrap(lab.reference(a)),B.from_final(p).modify(law=G)),info


def one(p,k):
    if k==3:
        ys={g:B.engine(p,k,g) for g in (0,1,-1)}
        d=J.adjustments(ys)
        y=ys[0]
    else:
        y=B.engine(p,k)
        d=J.grade(k,y,p.device.gap)
    return dict(d,guard=int(y.rx_off.max()),energy_error_J=float(abs(finger.balance(y)).max()))


def bench(n):
    rows=[]
    for i in (2*n,2*n+1):
        ps,info=unit(i)
        for name,p in zip(("reference","guarded"),ps):
            for k in J.PRESS:
                rows.append(dict(pair=n,device=i,design=name,job=k,**one(p,k),
                                 **(info if name=="guarded" else {})))
    return rows


def save(path,rows,record):
    body="".join(json.dumps(r,sort_keys=True,allow_nan=False,separators=(",",":"))+"\n" for r in rows)
    if record:
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_text(body)
    else:
        check(path.read_text()==body,"changed "+str(path))


def batch(fn,start,end,workers):
    t=time.monotonic()
    out=[]
    with get_context("fork").Pool(workers) as pool:
        for n,rows in enumerate(pool.imap(fn,range(start,end)),1):
            out.extend(rows)
            if n%16==0: print(fn.__name__,n,round(time.monotonic()-t,1),flush=True)
    return out


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record",action="store_true")
    parser.add_argument("--workers",type=int,default=5)
    args=parser.parse_args()
    build()
    save(ROOT/"bench.jsonl",batch(bench,0,N,args.workers),args.record)
